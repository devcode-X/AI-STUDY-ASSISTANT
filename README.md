# AI Study Assistant

Turn a PDF, DOCX or EML file into practice questions, flashcards and a revision schedule. A React interface talks to a FastAPI service that extracts document text, stores it in SQLite and calls OpenAI for study tasks.

## Browser edition

[Study privately in your browser](https://devcode-x.github.io/AI-STUDY-ASSISTANT/). Import text, PDF or DOCX. A bounded, extractive workflow creates up to 12 cards, scores recall answers, schedules revision and retrieves matching passages. No account, API keys or cloud inference. Use the activity panel to inspect tool selections. Run `node tests/browser.mjs` for local checks. Vendored PDF.js 5.4.624 and fflate 0.8.2 licenses are in docs.

## CPU server edition

[Linux integration tests](https://github.com/devcode-X/AI-STUDY-ASSISTANT/actions/workflows/cpu.yml) run both models with a 512 MiB memory limit. The Render blueprint selects one free Docker web service. It needs no database, API token or paid model endpoint. Free instances may sleep between visits.

On Linux x86-64, build and start from the repository root.

```sh
docker build -f Dockerfile.cpu -t study-cpu .
docker run --rm --memory=512m -p 127.0.0.1:8000:8000 study-cpu
```

Open [Study desk](http://127.0.0.1:8000/). Paste plain text or use the separate portrait form. The server processes submitted data in temporary files and memory. Use public test material only. The browser edition above supports local document import.

- `POST /api/study` takes JSON such as `{"task":"answer","text":"Plants absorb sunlight.","question":"What do plants absorb?"}`. Tasks are `questions`, `flashcards`, `topics`, `plan`, `answer` and `results`. For exact recall, include a question and a `response` containing the supporting sentence.
- The shared harness screens material, enforces a global 20-study-request budget per minute and validates output. Lexical retrieval shortlists up to six sentences. [SmolLM2](https://huggingface.co/bartowski/SmolLM2-135M-Instruct-GGUF) selects a passage and, for exercises, a first keyword via constrained digits with [llama.cpp](https://github.com/ggml-org/llama.cpp). Templates build the exercises. No tools or free-form commands are available to the model. Word overlap can still retrieve irrelevant evidence. Review the excerpt before relying on it.
- `POST /predict` accepts a multipart `file`. It runs the [Deepfake AI CPU detector](https://github.com/devcode-X/deepfake-ai/blob/78acb81d9017fca694f6f9cb0847952e46cfaafc/backend/cpu.py) using [dima806's model and the ONNX Community conversion](https://github.com/devcode-X/deepfake-ai/blob/main/docs/NOTICE.txt). Scores are uncalibrated. Use only portraits you have permission to process.
- `GET /health` checks asset presence. To exercise both models, run `python tests/smoke_cpu.py http://127.0.0.1:8000 portrait.jpg blank.jpg` with a clear test portrait and a blank image. Both files go to the specified server.

The build verifies SHA-256 digests before use. One worker admits a single inference request at a time. Concurrent users may receive 429. This shared budget does not provide per-user isolation or abuse protection at scale.

## Run the original React and OpenAI edition locally

Use Python 3.12 and Node 22. Create and activate a virtual environment in the repository root.

```sh
python -m pip install -r requirements-dev.txt
python -m pytest tests -q
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

In a second terminal run `cd frontend`, `npm ci` and `npm run dev`. Visit [localhost:3000](http://localhost:3000). Run `npm run build` inside frontend to check the production build.

The API starts without credentials. To enable generation and grading, set `OPENAI_API_KEY` in the backend environment and restart. Missing credentials return 503. Grading failures return 502 without recording a zero. The browser uses `VITE_API_URL` for a custom backend and the API accepts a comma-separated `CORS_ORIGINS` list.

## Data handling

Uploads are limited to 10 MiB. The app stores extracted text in `study_assistant.db` by default. If upgrading an existing checkout, back up your database outside the repository before pulling. Use `DATABASE_URL` to change storage. The AI features send document excerpts to OpenAI and may incur charges.

## Python agent safety boundaries

Six study tasks use a shared harness. Each request permits one model call, no model-selected tools, a 30-second SDK timeout and a 3,500-token completion limit. The per-process budget is 20 calls per minute. Structured output validation rejects malformed grades before database writes. Answers without an exact source excerpt are withheld. A matching excerpt cannot prove the interpretation is correct.

The API associates each new document with an anonymous, HTTP-only session cookie. Use localhost for both servers. API clients must retain their cookie. Losing the cookie ends access to prior uploads. Existing database rows without ownership metadata remain hidden. Re-import trusted source files if needed.

Keep the Python server private. Session separation and heuristic screening cannot replace user authentication, a production rate limiter, malware scanning or retention controls. Do not submit confidential material. The public Pages edition has no connection to this database or provider key.
