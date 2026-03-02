from __future__ import annotations

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app import models, schemas
from app.core.errors import NotFoundError, PersistenceError
from app.repositories import MeetingAnalysisRepository, MeetingRecordRepository
from app.services.ai import MeetingAiService


class MeetingService:
    def __init__(self, db: Session, ai_service: MeetingAiService) -> None:
        self.db = db
        self.ai_service = ai_service
        self.entities = MeetingRecordRepository(db)
        self.analyses = MeetingAnalysisRepository(db)

    def create_meeting(self, payload: schemas.MeetingCreate) -> schemas.MeetingResponse:
        record = models.MeetingRecord(
            title=payload.title,
            organizer_email=payload.organizer_email,
            transcript=payload.transcript,
        )
        try:
            self.entities.create(record)
            self.db.commit()
            self.db.refresh(record)
        except SQLAlchemyError as exc:
            self.db.rollback()
            raise PersistenceError("Failed to save 会議記録.") from exc
        return schemas.MeetingResponse.model_validate(record)

    def get_meeting(self, record_id: str) -> schemas.MeetingResponse:
        record = self.entities.get_by_id(record_id)
        if record is None:
            raise NotFoundError("会議記録 not found.")
        return schemas.MeetingResponse.model_validate(record)

    def extract_actions(self, record_id: str) -> schemas.MeetingAnalysisResponse:
        record = self.entities.get_by_id(record_id)
        if record is None:
            raise NotFoundError("会議記録 not found.")

        draft = self.ai_service.generate(record)
        existing = self.analyses.get_by_meeting_record_id(record_id)
        if existing is None:
            existing = models.MeetingAnalysis(
                meeting_record_id=record_id,
                **draft.model_dump(),
            )
            self.analyses.save(existing)
        else:
            existing.meeting_summary = draft.meeting_summary
            existing.action_items = draft.action_items
            existing.follow_up_owner = draft.follow_up_owner
            existing.urgency = draft.urgency

        try:
            self.db.commit()
            self.db.refresh(existing)
        except SQLAlchemyError as exc:
            self.db.rollback()
            raise PersistenceError("Failed to save 抽出結果.") from exc

        return schemas.MeetingAnalysisResponse.model_validate(existing)

    def get_analysis(self, record_id: str) -> schemas.MeetingAnalysisResponse:
        record = self.entities.get_by_id(record_id)
        if record is None:
            raise NotFoundError("会議記録 not found.")

        analysis = self.analyses.get_by_meeting_record_id(record_id)
        if analysis is None:
            raise NotFoundError("抽出結果 not found.")
        return schemas.MeetingAnalysisResponse.model_validate(analysis)
