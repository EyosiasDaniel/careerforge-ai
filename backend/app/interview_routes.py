from fastapi import APIRouter, HTTPException
from app.schemas.interview import (
    InterviewRequest, InterviewQuestions, EvaluationRequest, EvaluationResponse,
)
from app.services.interview_service import generate_questions, evaluate_answer
from app.services.llm_service import AdvisorError

router = APIRouter(prefix="/api/v1/interviews", tags=["Interview Preparation"])


@router.post("/questions", response_model=InterviewQuestions)
def questions(request: InterviewRequest):
    try:
        return generate_questions(request)
    except AdvisorError as exc:
        raise HTTPException(exc.status_code, str(exc)) from None


@router.post("/evaluate", response_model=EvaluationResponse)
def evaluate(request: EvaluationRequest):
    try:
        return evaluate_answer(request)
    except AdvisorError as exc:
        raise HTTPException(exc.status_code, str(exc)) from None
