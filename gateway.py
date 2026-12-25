"""Stateless single-worker service. Model processes never overlap."""
import asyncio
import json
import subprocess
import sys
from collections import deque
from time import monotonic

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from pydantic import Field
from starlette.concurrency import run_in_threadpool

import harness
from local_study import CPU, CLI, MODEL, ROOT, terms
from typing import Literal

DETECTOR = ROOT / "deepfake-ai"
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
slot = asyncio.Lock()
calls = deque()
PAGES = "https://devcode-x.github.io"

# Docker supplies only pinned, verified modules and model assets.
from extensions.app import disaster_api
from extensions.risk_detector import vasuli_api
app.include_router(disaster_api.router)
app.include_router(vasuli_api.router)


class Study(harness.Strict):
    task: Literal["questions", "flashcards", "answer", "topics", "plan", "results"]
    text: str = Field(min_length=8, max_length=8000)
    question: str = Field(default="", max_length=300)
    response: str = Field(default="", max_length=1000)
    count: int = Field(default=4, ge=1, le=6)


def error(code, message):
    return JSONResponse({"detail": message}, status_code=code)


@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    return error(422, "Check the task, text and field lengths.")


@app.middleware("http")
async def protect(request, call_next):
    if request.method == "POST":
        origin = request.headers.get("origin")
        host = request.headers.get("host")
        if origin and origin not in {PAGES, f"https://{host}", f"http://{host}"}:
            return error(403, "Origin not allowed.")
        limit = 5300000 if request.url.path == "/predict" else 50000
        size = request.headers.get("content-length", "")
        if "transfer-encoding" in request.headers or not size.isdecimal() or len(size) > 9:
            return error(411, "Content length required.")
        if int(size) > limit:
            return error(413, "Request too large.")
        now = monotonic()
        while calls and now - calls[0] >= 60:
            calls.popleft()
        if slot.locked() or len(calls) >= 30:
            return error(429, "Busy. Retry in a minute.")
        calls.append(now)
        async with slot:
            try:
                response = await asyncio.wait_for(call_next(request), timeout=75)
            except TimeoutError:
                return error(504, "Request timed out.")
    else:
        response = await call_next(request)
    response.headers.update({"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff",
                             "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'; base-uri 'none'"})
    return response


# Wrap admission checks so allowed clients can read 4xx responses too.
app.add_middleware(CORSMiddleware, allow_origins=[PAGES],
                   allow_methods=["GET", "POST"], allow_headers=["Content-Type"])


@app.get("/")
def home():
    return FileResponse(ROOT / "AI-STUDY-ASSISTANT/server_ui/index.html")


@app.get("/ui/{asset}")
def assets(asset: Literal["app.js", "style.css"]):
    return FileResponse(ROOT / "AI-STUDY-ASSISTANT/server_ui" / asset)


@app.get("/health")
def health():
    if not all(path.is_file() for path in (CLI, MODEL, DETECTOR / "docs/model.onnx")):
        return error(503, "Missing model assets.")
    return {"status": "ok", "models": ["SmolLM2-135M-Instruct", "ONNX Runtime CPU",
                                      "Disaster TF-IDF", "Vasuli gradient boosting"],
            "classes": ["Real", "Fake"]}


@app.post("/api/study")
def study(body: Study):
    if body.task in ("answer", "results") and not body.question:
        raise HTTPException(422, "Add a question.")
    if body.task == "results" and not body.response:
        raise HTTPException(422, "Add your answer.")
    material = body.model_dump_json()
    fields = (body.text, body.question, body.response)
    if ("<|" in material or not terms(body.text) or any(len(s) > 1200 for s in body.text.splitlines())
            or any(harness._override.search(s) or harness._sensitive.search(s) for s in fields)):
        raise HTTPException(422, "Use plain text with short lines and meaningful words.")
    result = harness.run(CPU(), body.task, "", material, source=body.text)
    abstain = result.get("reference") == "" or (
        "results" in result and result["results"][0]["feedback"].startswith("Insufficient"))
    return {"result": result, "provider": "No matching evidence" if abstain else "SmolLM2-135M-Instruct Q4_K_M",
            "steps": ["screen", "retrieve", "abstain" if abstain else "rank", "validate"]}


def infer(data):
    try:
        proc = subprocess.run([sys.executable, "-m", "backend.cpu"], cwd=DETECTOR,
                              input=data, capture_output=True, timeout=55)
        if proc.returncode == 2:
            return error(400, json.loads(proc.stdout)["error"])
        proc.check_returncode()
        return json.loads(proc.stdout)
    except (OSError, subprocess.SubprocessError, ValueError, KeyError):
        return error(503, "Image analysis unavailable.")


@app.post("/predict")
async def predict(request: Request):
    async with request.form(max_files=1, max_fields=0) as form:
        if "file" not in form:
            return error(422, "Choose a portrait.")
        data = await form["file"].read(5242881)
    if len(data) > 5242880:
        return error(413, "Maximum file size is 5 MiB.")
    return await run_in_threadpool(infer, data)
