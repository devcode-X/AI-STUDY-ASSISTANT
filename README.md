# AI Study Assistant

Turn a PDF, DOCX or EML file into practice questions, flashcards and a revision schedule. A React interface talks to a FastAPI service that extracts document text, stores it in SQLite and calls OpenAI for study tasks.

## Browser edition

[Study privately in your browser](https://devcode-x.github.io/AI-STUDY-ASSISTANT/). Import text, PDF or DOCX. A bounded, extractive workflow creates up to 12 cards, scores recall answers, schedules revision and retrieves matching passages. No account, API keys or cloud inference. Use the activity panel to inspect tool selections. Run `node tests/browser.mjs` for local checks. Vendored PDF.js 5.4.624 and fflate 0.8.2 licenses are in docs.

## Run locally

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

Use only trusted files and a private, single-user environment. The document list and study history have no account isolation. Add authentication, authorization, request limits and retention controls before public hosting. Historical deployment notes may describe earlier configurations. This guide covers the current entry points.

