# 🎓 AI Study Assistant — 5-Agent LangGraph System for Personalized Learning

> Upload study material → 5 specialized AI agents collaborate to generate flashcards, quizzes, adaptive revision plans, and answer your conceptual doubts — all from your own documents.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-Multi--Agent-1C3C3C?style=flat-square)
![LangChain](https://img.shields.io/badge/LangChain-RAG-1C3C3C?style=flat-square)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white)

---

## 🎯 Overview

AI Study Assistant is a **production-grade multi-agent AI system** built with **LangGraph** that orchestrates 5 specialized agents with persistent state, context-aware RAG pipelines, and structured tool calling. Upload a PDF or slide deck — the system does the rest.

---

## 🤖 Agent Architecture

```
                    ┌─────────────────────────────┐
                    │     Orchestrator Agent       │
                    │  (LangGraph State Machine)   │
                    └──┬──────┬──────┬──────┬──────┘
                       │      │      │      │
              ┌────────┘  ┌───┘  ┌───┘  ┌──┘
              ▼           ▼      ▼      ▼
        ┌──────────┐ ┌──────┐ ┌──────┐ ┌──────────┐ ┌──────────┐
        │  Reader  │ │Flash │ │Quiz  │ │ Revision │ │   Q&A    │
        │  Agent   │ │card  │ │Agent │ │  Planner │ │  Agent   │
        └──────────┘ │Agent │ └──────┘ └──────────┘ └──────────┘
                     └──────┘
```

---

## ✨ Features

- 📖 **Reader Agent** — extracts and chunks PDFs, slides, handwritten notes
- 🃏 **Flashcard Agent** — auto-generates concise Q/A pairs for spaced repetition
- 📝 **Quiz Agent** — adaptive MCQs with difficulty scaling
- 📅 **Revision Planner** — builds personalized study schedule based on weak areas
- 💬 **Q&A Agent** — answers conceptual questions directly from your material (RAG)
- 🔄 **Persistent State** — LangGraph checkpointing keeps context across sessions
- 📊 **LLM Evaluation** — built-in evals measuring task completion and response quality

---

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| Agent Orchestration | LangGraph |
| RAG Pipeline | LangChain + FAISS |
| LLM Backend | OpenAI GPT-4 |
| Backend API | FastAPI + Pydantic |
| Frontend | Streamlit |
| Containerization | Docker |
| Observability | LangSmith |

---

## 🚀 Quick Start

```bash
git clone https://github.com/devcode-X/AI-STUDY-ASSISTANT
cd AI-STUDY-ASSISTANT
pip install -r requirements.txt

# Set environment variables
cp .env.example .env
# Edit .env with your OPENAI_API_KEY and LANGSMITH_API_KEY

# Run with Docker
docker-compose up

# Or run locally
uvicorn backend.main:app --reload &
streamlit run frontend/app.py
```

---

## 📁 Structure

```
AI-STUDY-ASSISTANT/
├── agents/
│   ├── reader.py          # Document ingestion agent
│   ├── flashcard.py       # Flashcard generation agent
│   ├── quiz.py            # Quiz generation agent
│   ├── planner.py         # Revision scheduling agent
│   └── qa.py              # RAG Q&A agent
├── orchestrator/
│   └── graph.py           # LangGraph state machine
├── backend/
│   └── main.py            # FastAPI routes
├── frontend/
│   └── app.py             # Streamlit UI
├── docker-compose.yml
└── requirements.txt
```
