import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.recommendation_service import generate_roadmap
from app.core.skill_knowledge_base import SKILL_KNOWLEDGE_BASE
from app.services.skill_extractor import SKILLS

client = TestClient(app)
URL = "/api/v1/recommendations/roadmap"
RESUME = "Python, Java, SQL, FastAPI, Git and Machine Learning"
JOB = "Python, SQL, FastAPI, Git, Machine Learning, Docker, AWS and PyTorch"


def test_example_roadmap():
    result = generate_roadmap(RESUME, JOB)
    assert [s["skill"] for s in result["steps"]] == ["Docker", "PyTorch", "AWS"]
    assert [s["priority_score"] for s in result["steps"]] == [26, 22, 18]
    assert result["total_estimated_hours"] == 80
    assert result["estimated_study_days"] == 20
    assert result["estimated_weeks"] == 4
    assert result["skill_coverage"] == 62.5
    assert result["status"] == "ready"


def test_transitive_prerequisites():
    result = generate_roadmap("Java", "PyTorch")
    assert [s["skill"] for s in result["steps"]] == ["Python", "Machine Learning", "PyTorch"]
    assert [s["reason"] for s in result["steps"]] == ["prerequisite", "prerequisite", "job_skill"]
    assert result["total_estimated_hours"] == 105


def test_shared_prerequisite():
    result = generate_roadmap("Java", "AWS Kubernetes")
    skills = [s["skill"] for s in result["steps"]]
    assert skills == ["Docker", "AWS", "Kubernetes"]


def test_known_prerequisite():
    result = generate_roadmap("Docker", "AWS")
    assert [s["skill"] for s in result["steps"]] == ["AWS"]


@pytest.mark.parametrize("resume,job,status,unsupported", [
    ("Python", "Python", "no_gaps_detected", []),
    ("Python", "Friendly team player", "no_job_skills_detected", []),
    ("Python", "Java", "partial", ["Java"]),
    ("Python", "Java Docker", "partial", ["Java"]),
])
def test_statuses(resume, job, status, unsupported):
    result = generate_roadmap(resume, job)
    assert result["status"] == status
    assert result["unsupported_skills"] == unsupported


def test_fractional_schedule():
    result = generate_roadmap("Python", "Docker", 2.5, 3)
    assert result["estimated_study_days"] == 6
    assert result["estimated_weeks"] == 2


def test_cycle_detection(monkeypatch):
    monkeypatch.setitem(SKILL_KNOWLEDGE_BASE["Python"], "prerequisites", ["PyTorch"])
    with pytest.raises(ValueError, match="Cyclic"):
        generate_roadmap("Java", "PyTorch")


def test_catalog_integrity():
    for skill, entry in SKILL_KNOWLEDGE_BASE.items():
        assert skill in SKILLS
        assert set(entry["prerequisites"]) <= SKILL_KNOWLEDGE_BASE.keys()
        assert entry["estimated_hours"] > 0
        generate_roadmap("Unrelated experience", skill)


def test_api():
    response = client.post(URL, json={"resume_text": RESUME, "job_description": JOB,
                                     "hours_per_day": 4, "days_per_week": 5})
    assert response.status_code == 200
    assert response.json() == generate_roadmap(RESUME, JOB)


def test_api_defaults():
    response = client.post(URL, json={"resume_text": "Python", "job_description": "Docker"})
    assert response.status_code == 200
    assert response.json()["hours_per_day"] == 4
    assert response.json()["days_per_week"] == 5


@pytest.mark.parametrize("overrides", [
    {"hours_per_day": 0}, {"hours_per_day": 9},
    {"days_per_week": 0}, {"days_per_week": 8},
    {"days_per_week": 2.5}, {"resume_text": " "},
    {"job_description": "x" * 20001},
])
def test_invalid_api(overrides):
    payload = {"resume_text": RESUME, "job_description": JOB, **overrides}
    assert client.post(URL, json=payload).status_code == 422
