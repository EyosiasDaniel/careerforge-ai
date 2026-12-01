from fastapi import APIRouter
from pydantic import BaseModel, Field, field_validator

from app.services.matching_service import calculate_match
from app.services.skill_gap_service import analyze_skill_gap
from app.services.career_analysis_service import analyze_career_match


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


class SkillGapResponse(BaseModel):
    resume_skills: list[str]
    job_skills: list[str]
    matching_skills: list[str]
    missing_skills: list[str]
    additional_skills: list[str]
    skill_coverage: float | None = Field(ge=0, le=100)
    total_job_skills: int
    total_matching_skills: int


class CareerAnalysisResponse(BaseModel):
    semantic_match: MatchResponse
    skill_gap: SkillGapResponse


@router.post("/skill-gap", response_model=SkillGapResponse)
def skill_gap(request: MatchRequest):
    return analyze_skill_gap(request.resume_text, request.job_description)


@router.post("/career-analysis", response_model=CareerAnalysisResponse)
def career_analysis(request: MatchRequest):
    return analyze_career_match(request.resume_text, request.job_description)
