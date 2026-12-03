from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.matching_routes import MatchRequest
from app.services.recommendation_service import generate_roadmap

router = APIRouter(prefix="/api/v1/recommendations", tags=["Recommendations"])


class RoadmapRequest(MatchRequest):
    hours_per_day: float = Field(default=4, ge=1, le=8)
    days_per_week: int = Field(default=5, ge=1, le=7)


class LearningStep(BaseModel):
    order: int
    skill: str
    reason: str
    priority_score: int
    category: str
    difficulty: str
    estimated_hours: int
    importance: int
    prerequisites: list[str]
    topics: list[str]
    project: str
    resource: str


class RoadmapResponse(BaseModel):
    skill_coverage: float | None
    missing_skills: list[str]
    unsupported_skills: list[str]
    steps: list[LearningStep]
    total_estimated_hours: int
    estimated_study_days: int
    estimated_weeks: float
    hours_per_day: float
    days_per_week: int
    status: str


@router.post("/roadmap", response_model=RoadmapResponse)
def roadmap(request: RoadmapRequest):
    return generate_roadmap(**request.model_dump())
