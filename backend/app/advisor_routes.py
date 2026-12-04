from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.matching_routes import CareerAnalysisResponse
from app.recommendation_routes import RoadmapRequest, RoadmapResponse
from app.schemas.career_advice import CareerAdvice
from app.services.career_advisor_service import advise_career
from app.services.llm_service import AdvisorError

router = APIRouter(prefix="/api/v1/advisor", tags=["Career Advisor"])


class AdvisorResponse(BaseModel):
    analysis: CareerAnalysisResponse
    roadmap: RoadmapResponse
    advice: CareerAdvice


@router.post("/analyze", response_model=AdvisorResponse)
def analyze_advice(request: RoadmapRequest):
    try:
        return advise_career(**request.model_dump())
    except AdvisorError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from None
