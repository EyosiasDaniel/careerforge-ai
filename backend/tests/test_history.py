import sqlite3
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app import history_routes
from app.services.skill_gap_service import analyze_skill_gap

client = TestClient(app)
URL = "/api/v1/history/analyses"
PAYLOAD = {"resume_text": "Python private@example.com",
           "job_description": "Python Docker confidential text",
           "consent_to_storage": True}


@pytest.fixture(autouse=True)
def isolated_database(tmp_path, monkeypatch):
    path = tmp_path / "test.db"
    monkeypatch.setenv("CAREERFORGE_DB_PATH", str(path))
    monkeypatch.setattr(history_routes, "analyze_career_match",
        lambda resume_text, job_description: {
            "semantic_match": {"cosine_similarity": 0.8, "match_score": 80},
            "skill_gap": analyze_skill_gap(resume_text, job_description)})
    return path


def create():
    response = client.post(URL, json=PAYLOAD)
    assert response.status_code == 201
    return response.json()


def test_persistence_and_privacy(isolated_database):
    record = create()
    assert client.get(URL + "/" + record["id"]).json() == record
    with sqlite3.connect(isolated_database) as db:
        payload = db.execute("SELECT payload FROM analyses").fetchone()[0]
    assert "private@example.com" not in payload
    assert "confidential text" not in payload
    assert record["analysis"]["skill_gap"]["skill_coverage"] == 50


def test_pagination():
    first, second = create(), create()
    assert first["id"] != second["id"]
    assert client.get(URL, params={"limit": 1}).json() == [second]
    assert client.get(URL, params={"limit": 1, "offset": 1}).json() == [first]


def test_delete():
    record = create()
    url = URL + "/" + record["id"]
    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404
    assert client.delete(url).status_code == 404
    assert client.get(URL).json() == []


def test_empty_history():
    assert client.get(URL).json() == []


@pytest.mark.parametrize("consent", [False, None])
def test_consent(consent):
    assert client.post(URL, json={**PAYLOAD, "consent_to_storage": consent}).status_code == 422


def test_missing_consent():
    assert client.post(URL, json={k:v for k,v in PAYLOAD.items()
                                if k != "consent_to_storage"}).status_code == 422


@pytest.mark.parametrize("params", [{"limit": 0}, {"limit": 101}, {"offset": -1}])
def test_invalid_pagination(params):
    assert client.get(URL, params=params).status_code == 422


def test_invalid_id():
    assert client.get(URL + "/invalid").status_code == 422


def test_storage_error(monkeypatch):
    def fail(*args):
        raise sqlite3.OperationalError("private path")
    monkeypatch.setattr(history_routes.history_service, "list_analyses", fail)
    response = client.get(URL)
    assert response.status_code == 503
    assert "private path" not in response.text
