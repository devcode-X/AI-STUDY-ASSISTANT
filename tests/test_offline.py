import os
import tempfile
from pathlib import Path
from unittest.mock import MagicMock

from fastapi.testclient import TestClient

temp = tempfile.TemporaryDirectory()
os.environ["DATABASE_URL"] = "sqlite:///" + (Path(temp.name)/"test.db").as_posix()
os.environ["OPENAI_API_KEY"] = ""
import main

client = TestClient(main.app)


def test_input():
    assert client.get("/").status_code == 200
    assert client.post("/flashcards", json={"context_id":"a"}).status_code == 503
    for name, data, status in [("a.txt", b"a", 415), ("x.pdf", b"", 400),
                               ("x.eml", b"0"*(10485760+1), 413)]:
        assert client.post("/upload", files={"file":(name,data)}).status_code == status


def test_grading_outage(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "offline-test")
    fake = MagicMock()
    fake.chat.completions.create.side_effect = RuntimeError("offline")
    monkeypatch.setattr(main.quiz_agent, "client", fake)
    with main.SessionLocal() as db:
        db.add(main.Document(id="doc", text_content="test"))
        db.commit()
    data = {"context_id":"doc", "quiz_data":[{"q":"a","a":"b"}], "user_answers":["c"]}
    assert client.post("/quiz/grade", json=data).status_code == 502
    with main.SessionLocal() as db:
        assert db.query(main.QuizResult).count() == 0


def test_planner(monkeypatch):
    fake = MagicMock()
    fake.chat.completions.create.return_value.choices[0].message.content = '{"schedule":[]}'
    monkeypatch.setattr(main.planner_agent, "client", fake)
    assert main.TopicAnalysisResponse(topics=[{"topic":"abc","weight":8}]).topics[0]["weight"] == 8
    plan = main.planner_agent.create_revision_plan("abc", exam_date="2030-01-01T00:00:00Z")
    assert plan["exam_date"].endswith("+00:00")


def teardown_module():
    main.engine.dispose()
    temp.cleanup()
