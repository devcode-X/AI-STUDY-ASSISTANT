import os
import json
import logging
import openai
import harness
import io
import zipfile
from typing import Literal
from openai import OpenAI
import tempfile
from pathlib import Path
from typing import Optional, List, Dict, Tuple
from urllib.parse import urlparse
import requests
import pdfplumber
import docx
import eml_parser
import uuid
from dotenv import load_dotenv
from datetime import datetime, timedelta

# --- FastAPI Imports ---
from fastapi import Depends, FastAPI, UploadFile, File, HTTPException, Body
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, String, Integer, Float, DateTime, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.sql import func

# --- Load the .env file ---
load_dotenv()

# --- Setup Logging ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ######################################################################
# # 1. AGENT CLASS DEFINITIONS (All your code, unchanged)
# ######################################################################

# (All 4 of your classes: DocumentTextExtractor, FlashcardGenerator, QuizAgent, DoubtAgent go here...)
# (I'm omitting them for brevity, but they are *required* in this file)
class DocumentTextExtractor:
    """
    Handles downloading and text extraction from PDF, DOCX, and EML files.
    """
    SUPPORTED_FORMATS = {'pdf', 'docx', 'eml'}
    MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB
    REQUEST_TIMEOUT = 30  # seconds

    def __init__(
        self,
        max_file_size: int = MAX_FILE_SIZE,
        request_timeout: int = REQUEST_TIMEOUT
    ):
        self.max_file_size = max_file_size
        self.request_timeout = request_timeout

    def _table_to_markdown(self, table_data: list) -> str:
        """Converts extracted table data into markdown format."""
        if not table_data or not any(table_data):
            return ""
        try:
            num_cols = max(len(row) for row in table_data if row)
            markdown_lines = []

            header = [(cell if cell is not None else "") for cell in table_data[0]]
            header += [""] * (num_cols - len(header))
            markdown_lines.append(
                "| " + " | ".join(str(cell).replace("|", "\\|") for cell in header) + " |"
            )
            markdown_lines.append("|" + "|".join(["---"] * num_cols) + "|")

            for row in table_data[1:]:
                if not row: continue
                row = [(cell if cell is not None else "") for cell in row]
                row += [""] * (num_cols - len(row))
                markdown_lines.append(
                    "| " + " | ".join(str(cell).replace("|", "\\|") for cell in row) + " |"
                )
            return "\n".join(markdown_lines)
        except Exception as e:
            logger.warning(f"Failed to convert table to markdown: {e}")
            return ""

    def _is_url(self, path: str) -> bool:
        """Check if a string is a URL."""
        try:
            result = urlparse(path)
            return all([result.scheme, result.netloc])
        except Exception:
            return False

    def _download_file(self, url: str) -> Path:
        """Download file from URL to temporary location with safety checks."""
        try:
            parsed = urlparse(url)
            if parsed.scheme not in ('http', 'https'):
                raise ValueError(f"Unsupported URL scheme: {parsed.scheme}")

            response = requests.get(
                url,
                timeout=self.request_timeout,
                stream=True,
                allow_redirects=True
            )
            response.raise_for_status()

            content_length = response.headers.get('content-length')
            if content_length and int(content_length) > self.max_file_size:
                raise ValueError(f"File too large: {content_length} bytes")

            file_extension = Path(parsed.path).suffix.lower().lstrip('.')
            if not file_extension:
                content_type = response.headers.get('content-type', '')
                ext_map = {
                    'application/pdf': 'pdf',
                    'application/vnd.openxmlformats-officedocument.wordprocessingml.document': 'docx',
                    'message/rfc822': 'eml'
                }
                file_extension = ext_map.get(content_type.split(';')[0], 'bin')

            temp_file = tempfile.NamedTemporaryFile(
                delete=False,
                suffix=f".{file_extension}"
            )

            downloaded_size = 0
            for chunk in response.iter_content(chunk_size=8192):
                downloaded_size += len(chunk)
                if downloaded_size > self.max_file_size:
                    temp_file.close()
                    os.unlink(temp_file.name)
                    raise ValueError(f"File exceeds maximum size: {self.max_file_size}")
                temp_file.write(chunk)

            temp_file.close()
            logger.info(f"Downloaded {downloaded_size} bytes to {temp_file.name}")
            return Path(temp_file.name)

        except requests.RequestException as e:
            logger.error(f"Failed to download {url}: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error downloading {url}: {e}")
            raise

    def _extract_pdf(self, file_path: Path) -> str:
        """Extract text from PDF file."""
        full_text = []
        try:
            with pdfplumber.open(file_path) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    try:
                        text = page.extract_text()
                        if text:
                            full_text.append(text)
                        for table in page.extract_tables():
                            if table:
                                markdown = self._table_to_markdown(table)
                                if markdown:
                                    full_text.append(f"\n{markdown}\n")
                    except Exception as e:
                        logger.warning(f"Error extracting page {page_num}: {e}")
                        continue
        except Exception as e:
            logger.error(f"Failed to open PDF {file_path}: {e}")
            raise
        return "\n".join(full_text)

    def _extract_docx(self, file_path: Path) -> str:
        """Extract text from DOCX file."""
        full_text = []
        try:
            doc = docx.Document(file_path)
            for para in doc.paragraphs:
                if para.text.strip():
                    full_text.append(para.text)
            for table in doc.tables:
                table_data = [[cell.text for cell in row.cells] for row in table.rows]
                markdown = self._table_to_markdown(table_data)
                if markdown:
                    full_text.append(f"\n{markdown}\n")
        except Exception as e:
            logger.error(f"Failed to extract DOCX {file_path}: {e}")
            raise
        return "\n".join(full_text)

    def _extract_eml(self, file_path: Path) -> str:
        """Extract text from EML file."""
        try:
            with open(file_path, 'rb') as f:
                raw_email = f.read()
            ep = eml_parser.EmlParser()
            parsed_eml = ep.decode_email_bytes(raw_email)
            text_parts = []
            for body_part in parsed_eml.get('body', []):
                if body_part.get('content_type') == 'text/plain':
                    text_parts.append(body_part.get('content', ''))
            if not text_parts and parsed_eml.get('body'):
                 for body_part in parsed_eml.get('body', []):
                    content = body_part.get('content', '')
                    if content:
                        text_parts.append(content)
            return "\n\n".join(text_parts)
        except Exception as e:
            logger.error(f"Failed to extract EML {file_path}: {e}")
            raise

    def extract_text(self, source: str) -> str:
        """Main public method to extract text from a URL or local file."""
        temp_file = None
        try:
            if self._is_url(source):
                logger.info(f"Downloading document from {source}")
                local_path = self._download_file(source)
                temp_file = local_path
            else:
                local_path = Path(source)
                if not local_path.exists():
                    raise FileNotFoundError(f"File not found: {source}")

            file_extension = local_path.suffix.lower().lstrip('.')
            if file_extension not in self.SUPPORTED_FORMATS:
                raise ValueError(
                    f"Unsupported file type: {file_extension}. "
                    f"Supported: {', '.join(self.SUPPORTED_FORMATS)}"
                )

            logger.info(f"Extracting text from {file_extension.upper()} file")
            if file_extension == 'pdf':
                full_text = self._extract_pdf(local_path)
            elif file_extension == 'docx':
                full_text = self._extract_docx(local_path)
            elif file_extension == 'eml':
                full_text = self._extract_eml(local_path)
            else:
                raise ValueError(f"Unsupported file type: {file_extension}")

            return full_text.strip()

        finally:
            if temp_file and temp_file.exists():
                try:
                    temp_file.unlink()
                    logger.debug(f"Cleaned up temporary file: {temp_file}")
                except Exception as e:
                    logger.warning(f"Failed to delete temporary file {temp_file}: {e}")

class FlashcardGenerator:
    """
    Uses the OpenAI API to generate flashcards from a given text.
    """
    def __init__(self):
        try:
            self.client = OpenAI(max_retries=0, timeout=30) if os.getenv("OPENAI_API_KEY") else None
        except openai.OpenAIError as e:
            logger.error(f"Failed to initialize OpenAI client. Is OPENAI_API_KEY set? Error: {e}")
            raise

    def _create_prompt(self, text: str) -> (str, str):
        """Creates the system and user prompt for the API call."""
        system_prompt = """
You are an expert study assistant. Your task is to generate flashcards
from the provided text. Analyze the text and identify key concepts,
definitions, and important facts.
Return your answer as a single, valid JSON object. This object should
contain one key: "flashcards". The value of "flashcards" should be a
list of JSON objects, where each object has two keys: "q" (for the question)
and "a" (for the answer).
Do not provide any preamble, explanation, or any text outside of the
single JSON object.
"""
        user_prompt = f"""
Here is the text to analyze:
--- TEXT START ---
{text}
--- TEXT END ---
Please generate at least 5-10 high-quality flashcards based on this text,
following the JSON format described in your instructions.
"""
        return system_prompt, user_prompt

    def generate(self, text: str) -> List[Dict[str, str]]:
        """
        Generates flashcards from the text.
        """
        if not text or not text.strip():
            logger.warning("No text provided to generate flashcards.")
            return []

        system_prompt, user_prompt = self._create_prompt(text)

        return harness.run(self.client, "flashcards", system_prompt, user_prompt)["flashcards"]

class QuizAgent:
    """
    Generates quizzes and grades them in a single batch.

    """
    def __init__(self):
        try:
            self.client = OpenAI(max_retries=0, timeout=30) if os.getenv("OPENAI_API_KEY") else None

        except openai.OpenAIError as e:
            logger.error(f"Failed to initialize OpenAI client. Is OPENAI_API_KEY set? Error: {e}")
            raise

    def generate_quiz(self, context: str, difficulty: str = "Easy", num_questions: int = 5) -> List[Dict[str, str]]:
        """Generates a new quiz from the context text. (1 API Call)"""
        logger.info(f"Generating a {difficulty} quiz with {num_questions} questions...")

        system_prompt = f"""
You are an expert quiz designer. Your task is to create a {num_questions}-question
quiz based on the provided text. The difficulty must be {difficulty}.
- **Easy** questions should be simple definitions or "what is" questions.
- **Medium** questions should ask to explain a concept or a "how to" process.
- **Hard** questions should ask for analysis, comparison, or "why" something works.
Return your answer as a single, valid JSON object. This object should
contain one key: "questions". The value of "questions" should be a
list of JSON objects, where each object has two keys: "q" (for the question)
and "a" (for the correct answer).
Do not provide any preamble or text outside of the single JSON object.
"""
        user_prompt = f"""
Here is the text to analyze:
--- TEXT START ---
{context}
--- TEXT END ---
"""
        return harness.run(self.client, "questions", system_prompt, user_prompt,
                           count=num_questions)["questions"]

    def grade_quiz(self, quiz_data: List[Dict[str, str]], user_answers: List[str]) -> List[Dict[str, any]]:
        """Grades an entire quiz in a single batch. (1 API Call)"""
        logger.info("Grading quiz in a single batch...")

        grading_data = []
        for i, item in enumerate(quiz_data):
            grading_data.append({
                "question": item['q'],
                "correct_answer": item['a'],
                "user_answer": user_answers[i] if i < len(user_answers) else ""
            })

        system_prompt = """
You are a strict but fair teaching assistant. Your job is to evaluate a
student's quiz answers. You will be given a JSON list of quiz items.
Evaluate each [Student's Answer] for correctness. The student does not
need to be word-for-word perfect, but they must capture the main idea.
Respond *only* with a valid JSON object. This object must have one
key: "results". The value should be a list of JSON objects, one for
each question, in the *same order*. Each object must have two keys:
1. "is_correct": a boolean (true or false).
2. "feedback": a short string (1-2 sentences) explaining why the answer
   is correct or incorrect.
"""
        user_prompt = f"""
Here is the quiz to grade:
{json.dumps(grading_data, indent=2)}
"""
        return harness.run(self.client, "results", system_prompt, user_prompt,
                           count=len(quiz_data))["results"]

class DoubtAgent:
    """
    Answers contextual questions based *only* on the provided text.
    """
    def __init__(self):
        try:
            self.client = OpenAI(max_retries=0, timeout=30) if os.getenv("OPENAI_API_KEY") else None
        except openai.OpenAIError as e:
            logger.error(f"Failed to initialize OpenAI client. Is OPENAI_API_KEY set? Error: {e}")
            raise

    def ask_question(self, question: str, context: str) -> Dict[str, str]:
        """Asks a question and gets a contextual answer."""
        if not context or not context.strip():
            logger.warning("No context provided.")
            return {"answer": "Error: No document context was provided.", "reference": ""}
        if not question:
            return {"answer": "Error: No question was asked.", "reference": ""}



        system_prompt = """
You are an expert tutor and study assistant. Your job is to answer the
student's question based *only* on the provided [Context].

**Your Rules:**
1.  Read the [Question] and find the answer within the [Context].
2.  Provide a clear, helpful explanation. If the context provides an
    example, use it.
3.  **Crucially:** You MUST NOT use any outside knowledge.
4.  If the answer is not in the [Context], you must state: "I'm sorry,
    that information is not available in the provided document."
5.  After your answer, provide the exact quote(s) from the context you
    used as a reference.

**Respond *only* with a valid JSON object** with two keys:
1.  "answer": (Your clear explanation)
2.  "reference": (The exact quote(s) from the context, or an empty
    string if the answer wasn't found)
"""
        user_prompt = f"""
[Context]:
{context}

---
[Question]:
{question}
"""
        return harness.run(self.client, "answer", system_prompt, user_prompt, source=context)

class PlannerAgent:
    """
    Builds a smart revision schedule based on topic weightage and user progress.
    """
    def __init__(self):
        try:
            self.client = OpenAI(max_retries=0, timeout=30) if os.getenv("OPENAI_API_KEY") else None
        except openai.OpenAIError as e:
            logger.error(f"Failed to initialize OpenAI client. Is OPENAI_API_KEY set? Error: {e}")
            raise

    def create_revision_plan(
        self, 
        context: str, 
        exam_date: Optional[str] = None,
        topics: Optional[List[str]] = None,
        current_performance: Optional[Dict[str, float]] = None
    ) -> Dict:
        """Creates a revision schedule based on topics and performance."""
        logger.info("Creating revision plan...")

        # Default exam date is 30 days from now
        if exam_date:
            try:
                exam_dt = datetime.fromisoformat(exam_date.replace('Z', '+00:00'))
            except:
                exam_dt = datetime.now() + timedelta(days=30)
        else:
            exam_dt = datetime.now() + timedelta(days=30)

        days_until_exam = (exam_dt - datetime.now(exam_dt.tzinfo)).days
        days_until_exam = min(30, max(1, days_until_exam))

        system_prompt = """
You are an expert study planner. Your task is to create a revision schedule
based on the provided study material and student performance data.

Analyze the topics in the material and create a daily revision plan that:
1. Allocates more time to difficult topics (low performance scores)
2. Balances revision across all topics
3. Includes spaced repetition (revisit topics at increasing intervals)
4. Allows for breaks and review days

Return a JSON object with:
- "plan": A list of daily plans, where each day has:
  - "day": Day number (1, 2, 3...)
  - "date": ISO format date string
  - "topics": List of topics to review
  - "duration_minutes": Estimated study time
  - "focus": "high" | "medium" | "low" priority
- "summary": A brief explanation of the plan strategy
"""
        user_prompt = f"""
Study Material Context:
{context[:5000]}

Days until exam: {days_until_exam}
Topics to cover: {topics if topics else "All topics from the material"}
Performance data: {json.dumps(current_performance) if current_performance else "No performance data available"}

Create a revision plan that optimizes learning and retention.
"""
        data = harness.run(self.client, "plan", system_prompt, user_prompt)
        start = datetime.now(exam_dt.tzinfo)
        data["plan"] = data["plan"][:days_until_exam]
        for i, day in enumerate(data["plan"]):
            day["date"] = (start + timedelta(days=i)).isoformat()
            day["day"] = i + 1
        return dict(data, exam_date=exam_dt.isoformat(), days_until_exam=days_until_exam)

    def get_topic_analysis(self, context: str) -> List[Dict[str, str]]:
        """Analyzes the document and extracts topics with their importance."""
        logger.info("Analyzing topics from document...")

        system_prompt = """
You are a study material analyzer. Extract all major topics and subtopics
from the provided text, and assign each a weight (importance) from 1-10.

Return a JSON object with:
- "topics": A list of objects, each with:
  - "name": Topic name
  - "weight": Importance score (1-10)
  - "description": Brief description of the topic
"""
        user_prompt = f"""
Analyze this study material and extract topics:
{context[:5000]}
"""
        return harness.run(self.client, "topics", system_prompt, user_prompt)["topics"]

# ######################################################################
# # 2. DATABASE SETUP
# ######################################################################

Base = declarative_base()

class Document(Base):
    __tablename__ = "documents"
    id = Column(String, primary_key=True)
    filename = Column(String)
    text_content = Column(Text)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    text_length = Column(Integer)

class Flashcard(Base):
    __tablename__ = "flashcards"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    document_id = Column(String)
    question = Column(Text)
    answer = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_reviewed = Column(DateTime)
    review_count = Column(Integer, default=0)
    mastery_level = Column(Float, default=0.0)  # 0.0 to 1.0

class QuizResult(Base):
    __tablename__ = "quiz_results"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    document_id = Column(String)
    difficulty = Column(String)
    score = Column(Float)  # 0.0 to 1.0
    total_questions = Column(Integer)
    completed_at = Column(DateTime, default=datetime.utcnow)

class PerformanceMetric(Base):
    __tablename__ = "performance_metrics"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    document_id = Column(String)
    topic = Column(String)
    score = Column(Float)  # 0.0 to 1.0
    metric_type = Column(String)  # 'quiz', 'flashcard', etc.
    recorded_at = Column(DateTime, default=datetime.utcnow)

class RevisionPlan(Base):
    __tablename__ = "revision_plans"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    document_id = Column(String)
    plan_data = Column(Text)  # JSON string
    exam_date = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)

# Initialize database
# Use DATABASE_URL from environment if provided (for production/PostgreSQL)
# Otherwise use SQLite for local development
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./study_assistant.db")

# SQLite requires check_same_thread=False, PostgreSQL doesn't
if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    # PostgreSQL connection (for production)
    engine = create_engine(DATABASE_URL)

class DocumentOwner(Base):
    __tablename__ = "document_owners"
    document_id = Column(String, primary_key=True)
    session_hash = Column(String, nullable=False, index=True)


Base.metadata.create_all(bind=engine)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# ######################################################################
# # 3. FASTAPI SETUP
# ######################################################################

app = FastAPI(title="Study Agent API")

origins = [origin.strip() for origin in os.getenv(
    "CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000"
).split(",") if origin.strip() and origin.strip() != "*"]
harness.install_sessions(app, origins)

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods (GET, POST, etc.)
    allow_headers=["*"],
)
# --- END OF CORS SECTION ---


def require_ai():
    if not os.getenv("OPENAI_API_KEY"):
        raise HTTPException(503, "Set OPENAI_API_KEY and restart to enable AI features.")


# --- Global Agent Instances ---
extractor = DocumentTextExtractor()
flashcard_gen = FlashcardGenerator()
quiz_agent = QuizAgent()
doubt_agent = DoubtAgent()
planner_agent = PlannerAgent()

# --- Database Session Dependency ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

MAX_TEXT_FOR_AI = 8000


# ######################################################################
# # 4. PYDANTIC DATA MODELS
# ######################################################################

# --- Base Models ---
class QAPair(BaseModel):
    q: str = Field(min_length=1, max_length=3000)
    a: str = Field(min_length=1, max_length=3000)

class GradeResult(BaseModel):
    is_correct: bool
    feedback: str

# --- Request Bodies ---
class ContextIDRequest(BaseModel):
    context_id: str = Field(..., description="The unique ID of the uploaded document context.")

class GenerateQuizRequest(BaseModel):
    context_id: str
    difficulty: Literal["Easy", "Medium", "Hard"] = "Easy"
    num_questions: int = Field(5, ge=1, le=20)

class GradeQuizRequest(BaseModel):
    quiz_data: List[QAPair] = Field(min_length=1, max_length=20)
    user_answers: List[str] = Field(min_length=1, max_length=20)
    context_id: str
    difficulty: Literal["Easy", "Medium", "Hard"] = "Easy"

class AskDoubtRequest(BaseModel):
    context_id: str
    question: str = Field(min_length=1, max_length=1000)

# --- Response Bodies ---
class UploadResponse(BaseModel):
    context_id: str
    filename: str
    text_length: int
    text_snippet: str

class FlashcardResponse(BaseModel):
    flashcards: List[QAPair]

class QuizResponse(BaseModel):
    questions: List[QAPair]

class GradeResponse(BaseModel):
    results: List[GradeResult]

class DoubtResponse(BaseModel):
    answer: str
    reference: str

class CreatePlanRequest(BaseModel):
    context_id: str
    exam_date: Optional[str] = None
    topics: Optional[List[str]] = None

class PlanResponse(BaseModel):
    plan: List[Dict]
    summary: str
    exam_date: str
    days_until_exam: int

class TopicAnalysisResponse(BaseModel):
    topics: List[Dict[str, str | int | float]]

class PerformanceStatsResponse(BaseModel):
    document_id: str
    total_quizzes: int
    average_score: float
    total_flashcards: int
    mastered_flashcards: int
    topic_performance: Dict[str, float]


# ######################################################################
# # 5. API ENDPOINTS
# ######################################################################

def owned_documents(db):
    return db.query(Document).join(DocumentOwner, Document.id == DocumentOwner.document_id).filter(
        DocumentOwner.session_hash == harness.owner.get()
    )


def get_context_text(context_id: str, db: Session) -> str:
    """Helper function to retrieve and validate context text from database."""
    doc = owned_documents(db).filter(Document.id == context_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Context ID not found. Please upload the document first.")
    return doc.text_content

@app.get("/", summary="Health Check")
def read_root():
    """A simple 'hello world' endpoint to check if the server is running."""
    return {"message": "Study Agent API is running."}

@app.post("/upload", response_model=UploadResponse, summary="Upload a Document")
def upload_document(file: UploadFile = File(...)):
    """
    Upload a .pdf, .docx, or .eml file.
    Extracts the text and returns a `context_id` for use with other endpoints.
    """
    db_session = SessionLocal()
    temp_file_path = None
    try:


        # Read file content
        suffix = Path(file.filename or "").suffix.lower()
        if suffix not in {".pdf", ".docx", ".eml"}:
            raise HTTPException(415, "Choose a PDF, DOCX or EML file.")
        limit = 10 * 1024 * 1024
        file_content = file.file.read(limit + 1)
        if len(file_content) > limit:
            raise HTTPException(413, "Maximum upload size is 10 MiB.")
        if not file_content:
            raise HTTPException(400, "Empty file.")
        logger.info(f"File read successfully, size: {len(file_content)} bytes")

        if suffix == ".docx":
            try:
                with zipfile.ZipFile(io.BytesIO(file_content)) as docx_archive:
                    entries = docx_archive.infolist()
                    if len(entries) > 2000 or sum(e.file_size for e in entries) > 40 * 1024**2:
                        raise HTTPException(413, "Document expands beyond permitted size.")
            except zipfile.BadZipFile:
                raise HTTPException(400, "Invalid DOCX archive.") from None
        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_f:
            temp_f.write(file_content)
            temp_file_path = temp_f.name

        logger.info(f"Temporary file created: {temp_file_path}")

        # Extract text
        logger.info("Starting text extraction...")
        text = extractor.extract_text(temp_file_path)
        if text and len(text) > 250000:
            raise HTTPException(413, "Extracted document is too long.")
        logger.info(f"Text extraction completed, length: {len(text) if text else 0}")

        # Clean up temp file
        if temp_file_path and os.path.exists(temp_file_path):
            os.unlink(temp_file_path)
            temp_file_path = None

        if not text or not text.strip():
            logger.warning("No text extracted from document")
            raise HTTPException(status_code=400, detail="Could not extract any text from the document. The file might be empty, corrupted, or in an unsupported format.")

        context_id = str(uuid.uuid4())


        # Save to database
        doc = Document(
            id=context_id,
            filename=file.filename,
            text_content=text,
            text_length=len(text)
        )
        db_session.add(doc)
        db_session.add(DocumentOwner(document_id=context_id, session_hash=harness.owner.get()))
        db_session.commit()
        logger.info(f"Document saved to database successfully")

        return UploadResponse(
            context_id=context_id,
            filename=file.filename,
            text_length=len(text),
            text_snippet=text[:200] + "..." if len(text) > 200 else text
        )

    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        logger.error(f"Error during file upload: {e}", exc_info=True)
        db_session.rollback()
        # Clean up temp file if it exists
        if temp_file_path and os.path.exists(temp_file_path):
            try:
                os.unlink(temp_file_path)
            except:
                pass
        raise HTTPException(status_code=500, detail="Document processing failed.")
    finally:
        db_session.close()

@app.post("/flashcards", dependencies=[Depends(require_ai)], response_model=FlashcardResponse, summary="Generate Flashcards")
def get_flashcards(request: ContextIDRequest):
    """
    Generates flashcards from an uploaded document's text.
    """
    db = SessionLocal()
    try:
        text = get_context_text(request.context_id, db)
        flashcards = flashcard_gen.generate(text[:MAX_TEXT_FOR_AI])

        # Save flashcards to database
        for fc in flashcards:
            flashcard = Flashcard(
                document_id=request.context_id,
                question=fc["q"],
                answer=fc["a"]
            )
            db.add(flashcard)
        db.commit()

        return FlashcardResponse(flashcards=flashcards)
    finally:
        db.close()

@app.post("/quiz/generate", dependencies=[Depends(require_ai)], response_model=QuizResponse, summary="Generate a Quiz")
def generate_quiz(request: GenerateQuizRequest):
    """
    Generates a quiz with a specific difficulty from the document's text.
    """
    db = SessionLocal()
    try:
        text = get_context_text(request.context_id, db)
        quiz = quiz_agent.generate_quiz(
            context=text[:MAX_TEXT_FOR_AI],
            difficulty=request.difficulty,
            num_questions=request.num_questions
        )
        return QuizResponse(questions=quiz)
    finally:
        db.close()

@app.post("/quiz/grade", dependencies=[Depends(require_ai)], response_model=GradeResponse, summary="Grade a Quiz")
def grade_quiz(request: GradeQuizRequest):
    """
    Grades a completed quiz and saves results to database.
    """
    db = SessionLocal()
    try:
        if not request.quiz_data or len(request.quiz_data) != len(request.user_answers):
            raise HTTPException(422, "Provide one answer for each question.")
        get_context_text(request.context_id, db)
        results = quiz_agent.grade_quiz(
            quiz_data=[item.model_dump() for item in request.quiz_data],
            user_answers=request.user_answers
        )

        # Calculate score
        correct_count = sum(1 for r in results if r.get("is_correct", False))
        score = correct_count / len(results) if results else 0.0

        # Save quiz result
        quiz_result = QuizResult(
            document_id=request.context_id,
            difficulty=request.difficulty,
            score=score,
            total_questions=len(results)
        )
        db.add(quiz_result)
        db.commit()

        return GradeResponse(results=results)
    finally:
        db.close()

@app.post("/doubt", dependencies=[Depends(require_ai)], response_model=DoubtResponse, summary="Ask a Contextual Question")
def ask_doubt(request: AskDoubtRequest):
    """
    Asks a "doubt" question about the document's content.
    """
    db = SessionLocal()
    try:
        text = get_context_text(request.context_id, db)
        answer = doubt_agent.ask_question(
            question=request.question,
            context=text[:MAX_TEXT_FOR_AI]
        )
        return DoubtResponse(answer=answer.get("answer", ""), reference=answer.get("reference", ""))
    finally:
        db.close()

@app.post("/planner/create", dependencies=[Depends(require_ai)], response_model=PlanResponse, summary="Create Revision Plan")
def create_revision_plan(request: CreatePlanRequest):
    """
    Creates a revision plan based on the document and optional exam date.
    """
    db = SessionLocal()
    try:
        text = get_context_text(request.context_id, db)

        # Get performance data
        performance_metrics = db.query(PerformanceMetric).filter(
            PerformanceMetric.document_id == request.context_id
        ).all()
        performance_dict = {}
        for metric in performance_metrics:
            if metric.topic not in performance_dict:
                performance_dict[metric.topic] = []
            performance_dict[metric.topic].append(metric.score)
        # Average performance per topic
        performance_dict = {k: sum(v)/len(v) if v else 0.5 for k, v in performance_dict.items()}

        plan_data = planner_agent.create_revision_plan(
            context=text[:MAX_TEXT_FOR_AI],
            exam_date=request.exam_date,
            topics=request.topics,
            current_performance=performance_dict if performance_dict else None
        )

        # Save plan to database
        revision_plan = RevisionPlan(
            document_id=request.context_id,
            plan_data=json.dumps(plan_data),
            exam_date=datetime.fromisoformat(plan_data["exam_date"].replace('Z', '+00:00'))
        )
        db.add(revision_plan)
        db.commit()

        return PlanResponse(**plan_data)
    finally:
        db.close()

@app.post("/planner/topics", dependencies=[Depends(require_ai)], response_model=TopicAnalysisResponse, summary="Analyze Topics")
def analyze_topics(request: ContextIDRequest):
    """
    Analyzes the document and extracts topics with their importance.
    """
    db = SessionLocal()
    try:
        text = get_context_text(request.context_id, db)
        topics = planner_agent.get_topic_analysis(text[:MAX_TEXT_FOR_AI])
        return TopicAnalysisResponse(topics=topics)
    finally:
        db.close()

@app.get("/performance/{context_id}", response_model=PerformanceStatsResponse, summary="Get Performance Stats")
def get_performance_stats(context_id: str):
    """
    Gets performance statistics for a document.
    """
    db = SessionLocal()
    try:
        get_context_text(context_id, db)
        # Quiz results
        quiz_results = db.query(QuizResult).filter(QuizResult.document_id == context_id).all()
        total_quizzes = len(quiz_results)
        avg_score = sum(q.score for q in quiz_results) / total_quizzes if total_quizzes > 0 else 0.0

        # Flashcard stats
        flashcards = db.query(Flashcard).filter(Flashcard.document_id == context_id).all()
        total_flashcards = len(flashcards)
        mastered_flashcards = len([f for f in flashcards if f.mastery_level >= 0.8])

        # Topic performance
        performance_metrics = db.query(PerformanceMetric).filter(
            PerformanceMetric.document_id == context_id
        ).all()
        topic_performance = {}
        for metric in performance_metrics:
            if metric.topic not in topic_performance:
                topic_performance[metric.topic] = []
            topic_performance[metric.topic].append(metric.score)
        topic_performance = {k: sum(v)/len(v) if v else 0.0 for k, v in topic_performance.items()}

        return PerformanceStatsResponse(
            document_id=context_id,
            total_quizzes=total_quizzes,
            average_score=avg_score,
            total_flashcards=total_flashcards,
            mastered_flashcards=mastered_flashcards,
            topic_performance=topic_performance
        )
    finally:
        db.close()

@app.get("/documents", summary="List All Documents")
def list_documents():
    """
    Lists all uploaded documents.
    """
    db = SessionLocal()
    try:
        documents = owned_documents(db).all()
        return [{
            "id": doc.id,
            "filename": doc.filename,
            "uploaded_at": doc.uploaded_at.isoformat() if doc.uploaded_at else None,
            "text_length": doc.text_length
        } for doc in documents]
    finally:
        db.close()
