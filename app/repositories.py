from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models


class MeetingRecordRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, record: models.MeetingRecord) -> models.MeetingRecord:
        self.db.add(record)
        return record

    def get_by_id(self, record_id: str) -> models.MeetingRecord | None:
        statement = select(models.MeetingRecord).where(models.MeetingRecord.id == record_id)
        return self.db.scalar(statement)


class MeetingAnalysisRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def save(self, record: models.MeetingAnalysis) -> models.MeetingAnalysis:
        self.db.add(record)
        return record

    def get_by_meeting_record_id(self, record_id: str) -> models.MeetingAnalysis | None:
        statement = select(models.MeetingAnalysis).where(
            models.MeetingAnalysis.meeting_record_id == record_id,
        )
        return self.db.scalar(statement)
