import numpy as np
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import embedding_service, matching_service
from app import matching_routes

client = TestClient(app)
URL = "/api/v1/matching/analyze"


@pytest.mark.parametrize("texts", [[], [" "], ["valid", ""]])
def test_empty_embeddings(texts):
    with pytest.raises(ValueError):
        embedding_service.generate_embeddings(texts)


@pytest.mark.parametrize("vector,expected", [
    ([1, 0], 100.0), ([0, 1], 0.0), ([-1, 0], 0.0), ([1, 1], 70.71),
])
def test_matching_score(monkeypatch, vector, expected):
    monkeypatch.setattr(matching_service, "generate_embeddings",
                        lambda texts: np.array([[1, 0], vector], dtype=float))
    assert matching_service.calculate_match("resume", "job")["match_score"] == expected


def test_embedding_service(monkeypatch):
    class FakeModel:
        def encode(self, texts, **kwargs):
            assert kwargs["normalize_embeddings"] is True
            assert kwargs["convert_to_numpy"] is True
            return np.ones((len(texts), 384))
    monkeypatch.setattr(embedding_service, "get_model", lambda: FakeModel())
    assert embedding_service.generate_embeddings(["a", "b"]).shape == (2, 384)


def test_matching_api(monkeypatch):
    monkeypatch.setattr(matching_routes, "calculate_match",
                        lambda a, b: {"cosine_similarity": 0.8, "match_score": 80.0})
    response = client.post(URL, json={"resume_text": "Python", "job_description": "Python developer"})
    assert response.status_code == 200
    assert response.json() == {"cosine_similarity": 0.8, "match_score": 80.0}


@pytest.mark.parametrize("payload", [
    {}, {"resume_text": " ", "job_description": "job"},
    {"resume_text": "resume", "job_description": ""},
    {"resume_text": "x" * 20001, "job_description": "job"},
])
def test_invalid_request(payload):
    assert client.post(URL, json=payload).status_code == 422
