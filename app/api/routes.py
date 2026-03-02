from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app import schemas
from app.core.security import verify_internal_api_key
from app.db import get_db
from app.services.ai import MeetingAiService
from app.services.domain import MeetingService

router = APIRouter()


def get_service(db: Session = Depends(get_db)) -> MeetingService:
    return MeetingService(db=db, ai_service=MeetingAiService())


@router.get("/healthz", response_model=schemas.HealthResponse)
def healthz() -> schemas.HealthResponse:
    return schemas.HealthResponse()


@router.post(
    "/meetings",
    response_model=schemas.MeetingResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_internal_api_key)],
)
def create_record(
    payload: schemas.MeetingCreate,
    service: MeetingService = Depends(get_service),
) -> schemas.MeetingResponse:
    return service.create_meeting(payload)


@router.get(
    "/meetings/{record_id}",
    response_model=schemas.MeetingResponse,
    dependencies=[Depends(verify_internal_api_key)],
)
def get_record(
    record_id: str,
    service: MeetingService = Depends(get_service),
) -> schemas.MeetingResponse:
    return service.get_meeting(record_id)


@router.post(
    "/meetings/{record_id}/extract-actions",
    response_model=schemas.MeetingAnalysisResponse,
    dependencies=[Depends(verify_internal_api_key)],
)
def analyze_record(
    record_id: str,
    service: MeetingService = Depends(get_service),
) -> schemas.MeetingAnalysisResponse:
    return service.extract_actions(record_id)


@router.get(
    "/meetings/{record_id}/analysis",
    response_model=schemas.MeetingAnalysisResponse,
    dependencies=[Depends(verify_internal_api_key)],
)
def get_analysis(
    record_id: str,
    service: MeetingService = Depends(get_service),
) -> schemas.MeetingAnalysisResponse:
    return service.get_analysis(record_id)
