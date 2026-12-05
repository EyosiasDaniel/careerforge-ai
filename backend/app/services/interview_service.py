"""Generate practice questions and formative feedback."""
from app.core.interview_prompts import QUESTION_PROMPT, EVALUATION_PROMPT
from app.schemas.interview import (
    InterviewRequest, InterviewQuestions, EvaluationRequest,
    InterviewFeedback, EvaluationResponse,
)
from app.services.skill_gap_service import analyze_skill_gap
from app.services.llm_service import AdvisorError, generate_structured


def generate_questions(request: InterviewRequest) -> InterviewQuestions:
    gap = analyze_skill_gap(request.resume_text, request.job_description)
    context = {"skills": gap, "difficulty": request.difficulty,
               "question_type": request.question_type, "count": request.count}
    result = generate_structured(context, QUESTION_PROMPT, InterviewQuestions, 2200)
    categories = {q.category for q in result.questions}
    if (len(result.questions) != request.count
            or len({q.question.strip().casefold() for q in result.questions}) != request.count
            or any(not q.question.strip() or not q.rubric or
                   any(not item.strip() for item in q.rubric) for q in result.questions)
            or (request.question_type != "mixed" and categories != {request.question_type})
            or (request.question_type == "mixed" and request.count >= 2 and len(categories) != 2)):
        raise AdvisorError(502, "Invalid interview questions returned.")
    return result


def evaluate_answer(request: EvaluationRequest) -> EvaluationResponse:
    context = request.model_dump(exclude={"consent_to_external_processing"})
    feedback = generate_structured(context, EVALUATION_PROMPT, InterviewFeedback, 1500)
    scores = [feedback.accuracy, feedback.relevance, feedback.clarity, feedback.completeness]
    if any(not 0 <= score <= 5 for score in scores):
        raise AdvisorError(502, "Invalid interview scores returned.")
    return EvaluationResponse(feedback=feedback, score=sum(scores) * 5.0)
