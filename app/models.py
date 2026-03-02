from __future__ import annotations

from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import JSON, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


def generate_id() -> str:
    return str(uuid4())


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
    )


class MeetingRecord(Base, TimestampMixin):
    __tablename__ = "meeting_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_id)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    organizer_email: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    transcript: Mapped[str] = mapped_column(Text, nullable=False)


class MeetingAnalysis(Base, TimestampMixin):
    __tablename__ = "meeting_analyses"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_id)
    meeting_record_id: Mapped[str] = mapped_column(
        ForeignKey("meeting_records.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    meeting_summary: Mapped[str] = mapped_column(Text, nullable=False)
    action_items: Mapped[list[dict[str, str]]] = mapped_column(JSON, nullable=False)
    follow_up_owner: Mapped[str] = mapped_column(String(255), nullable=False)
    urgency: Mapped[str] = mapped_column(String(255), nullable=False)
