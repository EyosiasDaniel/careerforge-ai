import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.skill_gap_service import analyze_skill_gap
from app.services import career_analysis_service

client = TestClient(app)
PREFIX = "/api/v1/matching"
RESUME = "Python, Java, SQL, FastAPI, Git and Machine Learning"
JOB = "Python, SQL, FastAPI, Git, Machine Learning, Docker, AWS and PyTorch"
PAYLOAD = {"resume_text": RESUME, "job_description": JOB}


def test_partial_coverage():
    result = analyze_skill_gap(RESUME, JOB)
    assert result["matching_skills"] == ["FastAPI", "Git", "Machine Learning", "Python", "SQL"]
    assert result["missing_skills"] == ["AWS", "Docker", "PyTorch"]
    assert result["additional_skills"] == ["Java"]
    assert result["skill_coverage"] == 62.5
    assert result["total_job_skills"] == 8
    assert result["total_matching_skills"] == 5


@pytest.mark.parametrize("resume,job,coverage", [
    ("Python SQL", "Python SQL", 100.0),
    ("Java", "Python", 0.0),
    ("Python", "Friendly team player", None),
    ("Friendly team player", "Python", 0.0),
    ("AWS aws Amazon Web Services", "amazon web services AWS", 100.0),
    ("JavaScript GitHub", "Java Git", 0.0),
])
def test_coverage_cases(resume, job, coverage):
    assert analyze_skill_gap(resume, job)["skill_coverage"] == coverage


@pytest.mark.parametrize("resume,job", [("", "Python"), ("Python", " ")])
def test_blank_service_input(resume, job):
    with pytest.raises(ValueError):
        analyze_skill_gap(resume, job)


def test_skill_gap_api():
    response = client.post(PREFIX + "/skill-gap", json=PAYLOAD)
    assert response.status_code == 200
    assert response.json() == analyze_skill_gap(RESUME, JOB)


def test_unknown_coverage_api():
    response = client.post(PREFIX + "/skill-gap", json={
        "resume_text": "Python", "job_description": "Friendly team player"
    })
    assert response.status_code == 200
    assert response.json()["skill_coverage"] is None


def test_hybrid_api(monkeypatch):
    def fake_match(resume, job):
        assert (resume, job) == (RESUME, JOB)
        return {"cosine_similarity": 0.8, "match_score": 80.0}
    monkeypatch.setattr(career_analysis_service, "calculate_match", fake_match)
    response = client.post(PREFIX + "/career-analysis", json=PAYLOAD)
    assert response.status_code == 200
    assert response.json() == {
        "semantic_match": {"cosine_similarity": 0.8, "match_score": 80.0},
        "skill_gap": analyze_skill_gap(RESUME, JOB),
    }


@pytest.mark.parametrize("endpoint", ["/skill-gap", "/career-analysis"])
@pytest.mark.parametrize("payload", [
    {}, {"resume_text": " ", "job_description": "Python"},
    {"resume_text": "Python", "job_description": "x" * 20001},
])
def test_invalid_requests(endpoint, payload):
    assert client.post(PREFIX + endpoint, json=payload).status_code == 422
