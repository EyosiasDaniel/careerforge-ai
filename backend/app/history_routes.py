import sqlite3
from typing import Literal
from uuid import UUID
from fastapi import APIRouter, HTTPException, Query, Response
from pydantic import BaseModel
from app.matching_routes import MatchRequest, CareerAnalysisResponse
from app.services.career_analysis_service import analyze_career_match
from app.services import history_service

router = APIRouter(prefix="/api/v1/history", tags=["Analysis History"])


class SaveRequest(MatchRequest):
    consent_to_storage: Literal[True]


class SavedAnalysis(BaseModel):
    id: UUID
    created_at: str
    analysis: CareerAnalysisResponse


def storage_call(operation, *args):
    try:
        return operation(*args)
    except sqlite3.Error:
        raise HTTPException(503, "Analysis storage unavailable.") from None


@router.post("/analyses", response_model=SavedAnalysis, status_code=201)
def create(request: SaveRequest):
    result = CareerAnalysisResponse.model_validate(
        analyze_career_match(request.resume_text, request.job_description))
    return storage_call(history_service.save_analysis, result.model_dump())


@router.get("/analyses", response_model=list[SavedAnalysis])
def list_records(limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0, le=100000)):
    return storage_call(history_service.list_analyses, limit, offset)


@router.get("/analyses/{record_id}", response_model=SavedAnalysis)
def retrieve(record_id: UUID):
    result = storage_call(history_service.get_analysis, str(record_id))
    if result is None:
        raise HTTPException(404, "Analysis not found.")
    return result


@router.delete("/analyses/{record_id}", status_code=204)
def remove(record_id: UUID):
    if not storage_call(history_service.delete_analysis, str(record_id)):
        raise HTTPException(404, "Analysis not found.")
    return Response(status_code=204)
