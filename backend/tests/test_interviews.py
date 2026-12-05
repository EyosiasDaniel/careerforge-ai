import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.schemas.interview import InterviewQuestions, InterviewQuestion, InterviewFeedback
from app.services import interview_service
from app.services.llm_service import AdvisorError

client = TestClient(app)
Q = "/api/v1/interviews/questions"
E = "/api/v1/interviews/evaluate"
BASE = {"resume_text": "Python private@example.com", "job_description": "Python Docker",
        "count": 2, "question_type": "mixed"}
ANSWER = {"question": "What is Docker?", "answer": "A container platform.",
          "consent_to_external_processing": True}


def question(category, text):
    return InterviewQuestion(question=text, category=category, skill="Docker",
                             rubric=["Explain the concept"])


@pytest.fixture
def mock_questions(monkeypatch):
    result = InterviewQuestions(questions=[question("technical", "Explain Docker."),
                                          question("behavioral", "Describe a learning challenge.")])
    def fake(context, prompt, schema, max_tokens):
        assert "private@example.com" not in str(context)
        assert "resume_text" not in context
        assert context["count"] == 2
        assert context["difficulty"] == "intermediate"
        return result
    monkeypatch.setattr(interview_service, "generate_structured", fake)
    return result


def test_questions(mock_questions):
    response = client.post(Q, json=BASE)
    assert response.status_code == 200
    assert len(response.json()["questions"]) == 2


@pytest.mark.parametrize("changes", [{"count": 0}, {"count": 6}, {"difficulty": "expert"},
                                     {"question_type": "other"}, {"resume_text": " "}])
def test_question_validation(changes):
    assert client.post(Q, json={**BASE, **changes}).status_code == 422


@pytest.mark.parametrize("questions", [
    [],
    [question("technical", "Same"), question("behavioral", "Same")],
    [question("technical", "One"), question("technical", "Two")],
])
def test_invalid_questions(monkeypatch, questions):
    monkeypatch.setattr(interview_service, "generate_structured",
                        lambda *args: InterviewQuestions(questions=questions))
    assert client.post(Q, json=BASE).status_code == 502


@pytest.mark.parametrize("scores,expected", [([4,5,3,4],80), ([0,0,0,0],0),
                                             ([5,5,5,5],100), ([6,5,5,5],None)])
def test_evaluation(monkeypatch, scores, expected):
    def fake(context, prompt, schema, max_tokens):
        assert context["answer"] == ANSWER["answer"]
        assert "consent_to_external_processing" not in context
        return InterviewFeedback(accuracy=scores[0], relevance=scores[1],
                                 clarity=scores[2], completeness=scores[3],
                                 strengths=["Clear"], improvements=["Add detail"],
                                 sample_answer="Docker runs containers.")
    monkeypatch.setattr(interview_service, "generate_structured", fake)
    response = client.post(E, json=ANSWER)
    if expected is None:
        assert response.status_code == 502
    else:
        assert response.status_code == 200
        assert response.json()["score"] == expected


@pytest.mark.parametrize("changes", [{"consent_to_external_processing": False},
                                     {"answer": " "}, {"answer": "x"*6001},
                                     {"category": "other"}])
def test_evaluation_validation(changes):
    assert client.post(E, json={**ANSWER, **changes}).status_code == 422


def test_missing_consent():
    assert client.post(E, json={"question": "Q", "answer": "A"}).status_code == 422


@pytest.mark.parametrize("url,payload", [(Q, BASE), (E, ANSWER)])
def test_provider_failure(monkeypatch, url, payload):
    def fail(*args):
        raise AdvisorError(503, "Unavailable")
    monkeypatch.setattr(interview_service, "generate_structured", fail)
    assert client.post(url, json=payload).status_code == 503
