from fastapi import APIRouter
from pydantic import BaseModel, Field, field_validator

from app.services.matching_service import calculate_match


router = APIRouter(
    prefix="/api/v1/matching",
    tags=["Job Matching"]
)


class MatchRequest(BaseModel):
    resume_text: str = Field(min_length=1, max_length=20000)
    job_description: str = Field(min_length=1, max_length=20000)

    @field_validator("resume_text", "job_description")
    @classmethod
    def validate_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Text must not be empty")
        return value.strip()


class MatchResponse(BaseModel):
    cosine_similarity: float
    match_score: float


@router.post("/analyze", response_model=MatchResponse)
def analyze_match(request: MatchRequest):
    return calculate_match(
        request.resume_text,
        request.job_description
    )
