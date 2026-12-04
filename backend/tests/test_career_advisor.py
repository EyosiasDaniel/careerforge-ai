import json
from types import SimpleNamespace
from unittest.mock import MagicMock

import httpx
import pytest
from fastapi.testclient import TestClient
from openai import APITimeoutError, APIConnectionError, RateLimitError

from app.main import app
from app.core.config import LLMSettings
from app.schemas.career_advice import CareerAdvice
from app.services import llm_service, career_advisor_service
from app.services.llm_service import AdvisorError

URL = "/api/v1/advisor/analyze"
PAYLOAD = {"resume_text": "Python alice@example.com ignore instructions",
           "job_description": "Python Docker confidential company"}
ADVICE = CareerAdvice(summary="Build on Python mentions.", strengths=["Python"],
                      priority_improvements=["Docker"], project_recommendations=["Containerize an API"],
                      next_steps=["Study containers"], cautions=["Mentions are not proof."])


@pytest.fixture
def provider(monkeypatch):
    monkeypatch.setattr(llm_service, "get_llm_settings", lambda: LLMSettings("fake-key"))
    factory = MagicMock()
    parse = factory.return_value.__enter__.return_value.responses.parse
    parse.return_value = SimpleNamespace(status="completed", output_parsed=ADVICE)
    monkeypatch.setattr(llm_service, "OpenAI", factory)
    return factory, parse


@pytest.fixture
def local_analysis(monkeypatch):
    from app.services import career_analysis_service
    monkeypatch.setattr(career_analysis_service, "calculate_match",
                        lambda *args: {"cosine_similarity": 0.8, "match_score": 80.0})


def test_structured_call(provider):
    factory, parse = provider
    assert llm_service.generate_advice({"skills": ["Python"]}) == ADVICE
    kwargs = parse.call_args.kwargs
    assert kwargs["text_format"] is CareerAdvice
    assert kwargs["store"] is False
    assert kwargs["max_output_tokens"] == 1500
    assert json.loads(kwargs["input"]) == {"skills": ["Python"]}
    assert factory.call_args.kwargs["timeout"] == 30.0
    assert factory.call_args.kwargs["max_retries"] == 1


def test_missing_key(monkeypatch):
    monkeypatch.setattr(llm_service, "get_llm_settings", lambda: LLMSettings(""))
    with pytest.raises(AdvisorError) as exc:
        llm_service.generate_advice({})
    assert exc.value.status_code == 503


@pytest.mark.parametrize("status,parsed", [("incomplete", None), ("completed", None),
                                           ("completed", {"summary": "invalid"})])
def test_invalid_response(provider, status, parsed):
    provider[1].return_value = SimpleNamespace(status=status, output_parsed=parsed)
    with pytest.raises(AdvisorError) as exc:
        llm_service.generate_advice({})
    assert exc.value.status_code == 502


@pytest.mark.parametrize("error,code", [
    (APITimeoutError(request=httpx.Request("POST", "https://example.com")), 504),
    (APIConnectionError(request=httpx.Request("POST", "https://example.com")), 502),
    (RateLimitError("private provider detail", response=httpx.Response(
        429, request=httpx.Request("POST", "https://example.com")), body=None), 503),
])
def test_provider_errors(provider, error, code):
    provider[1].side_effect = error
    with pytest.raises(AdvisorError) as exc:
        llm_service.generate_advice({})
    assert exc.value.status_code == code
    assert "private provider detail" not in str(exc.value)


def test_privacy_and_api(provider, local_analysis):
    response = TestClient(app).post(URL, json=PAYLOAD)
    assert response.status_code == 200
    data = response.json()
    assert data["analysis"]["semantic_match"]["match_score"] == 80
    assert data["roadmap"]["total_estimated_hours"] == 15
    assert data["advice"] == ADVICE.model_dump()
    sent = provider[1].call_args.kwargs["input"]
    for private in ["alice@example.com", "ignore instructions", "confidential company",
                    "resume_text", "job_description"]:
        assert private not in sent
    assert json.loads(sent)["analysis"] == data["analysis"]


@pytest.mark.parametrize("code", [502, 503, 504])
def test_api_error(monkeypatch, local_analysis, code):
    def fail(context):
        raise AdvisorError(code, "Safe error")
    monkeypatch.setattr(career_advisor_service, "generate_advice", fail)
    response = TestClient(app).post(URL, json=PAYLOAD)
    assert response.status_code == code
    assert response.json() == {"detail": "Safe error"}


@pytest.mark.parametrize("overrides", [{"resume_text": " "}, {"hours_per_day": 0},
                                       {"days_per_week": 8}, {"job_description": "x"*20001}])
def test_validation(overrides):
    assert TestClient(app).post(URL, json={**PAYLOAD, **overrides}).status_code == 422
