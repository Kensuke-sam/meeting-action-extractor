from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class HealthResponse(BaseModel):
    status: str = "ok"


class MeetingCreate(BaseModel):
    title: str = Field(min_length=5, max_length=120, description="Meeting title")
    organizer_email: str = Field(min_length=5, max_length=255, description="Organizer email")
    transcript: str = Field(min_length=30, max_length=6000, description="Transcript text")


class MeetingResponse(MeetingCreate):
    model_config = ConfigDict(from_attributes=True)

    id: str
    created_at: datetime


class MeetingAnalysisDraft(BaseModel):
    meeting_summary: str = Field(min_length=10, max_length=400, description="Meeting summary")
    action_items: list[dict[str, str]] = Field(min_length=1, description="Extracted action items")
    follow_up_owner: str = Field(min_length=2, max_length=80, description="Follow-up owner")
    urgency: str = Field(min_length=2, max_length=16, description="Urgency level")


class MeetingAnalysisResponse(MeetingAnalysisDraft):
    model_config = ConfigDict(from_attributes=True)

    id: str
    meeting_record_id: str
    created_at: datetime
