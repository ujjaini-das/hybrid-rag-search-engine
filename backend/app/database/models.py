
from datetime import datetime, timezone

from sqlalchemy import (
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


def current_timestamp():
    return datetime.now(timezone.utc)


class RawRecord(Base):
    __tablename__ = "raw_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    batch_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True,
    )

    source_file: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    row_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    payload: Mapped[dict] = mapped_column(
        JSON,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=current_timestamp,
        nullable=False,
    )

    cleaned_record: Mapped["CleanedRecord"] = relationship(
        back_populates="raw_record",
        uselist=False,
        cascade="all, delete-orphan",
    )

    processing_logs: Mapped[list["ProcessingLog"]] = relationship(
        back_populates="raw_record",
    )


class CleanedRecord(Base):
    __tablename__ = "cleaned_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    raw_record_id: Mapped[int] = mapped_column(
        ForeignKey("raw_records.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )

    name: Mapped[str | None] = mapped_column(String(255))

    address: Mapped[str | None] = mapped_column(Text)

    phone: Mapped[str | None] = mapped_column(String(50))

    description: Mapped[str | None] = mapped_column(Text)

    normalized_name: Mapped[str | None] = mapped_column(String(255))

    normalized_address: Mapped[str | None] = mapped_column(Text)

    normalized_phone: Mapped[str | None] = mapped_column(String(50))

    validation_status: Mapped[str] = mapped_column(
        String(50),
        default="pending",
        nullable=False,
    )

    quality_report: Mapped[dict | None] = mapped_column(JSON)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=current_timestamp,
        nullable=False,
    )

    raw_record: Mapped["RawRecord"] = relationship(
        back_populates="cleaned_record",
    )

    classifications: Mapped[list["ClassificationResult"]] = relationship(
        back_populates="cleaned_record",
        cascade="all, delete-orphan",
    )


class EntityMatch(Base):
    __tablename__ = "entity_matches"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    source_record_id: Mapped[int] = mapped_column(
        ForeignKey("cleaned_records.id", ondelete="CASCADE"),
        nullable=False,
    )

    target_record_id: Mapped[int] = mapped_column(
        ForeignKey("cleaned_records.id", ondelete="CASCADE"),
        nullable=False,
    )

    confidence: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    decision: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    method: Mapped[str] = mapped_column(
        String(50),
        default="rapidfuzz",
        nullable=False,
    )

    conflicts: Mapped[list] = mapped_column(
        JSON,
        default=list,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=current_timestamp,
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint(
            "source_record_id",
            "target_record_id",
            name="uq_entity_match_pair",
        ),
        Index(
            "ix_entity_match_decision",
            "decision",
        ),
    )


class ClassificationResult(Base):
    __tablename__ = "classification_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    cleaned_record_id: Mapped[int] = mapped_column(
        ForeignKey("cleaned_records.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    category: Mapped[str | None] = mapped_column(String(100))

    confidence: Mapped[float] = mapped_column(
        Float,
        default=0.0,
        nullable=False,
    )

    method: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    matched_keywords: Mapped[list] = mapped_column(
        JSON,
        default=list,
        nullable=False,
    )

    reason: Mapped[str | None] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=current_timestamp,
        nullable=False,
    )

    cleaned_record: Mapped["CleanedRecord"] = relationship(
        back_populates="classifications",
    )


class ProcessingLog(Base):
    __tablename__ = "processing_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    batch_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True,
    )

    raw_record_id: Mapped[int | None] = mapped_column(
        ForeignKey("raw_records.id", ondelete="SET NULL"),
    )

    stage: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    message: Mapped[str | None] = mapped_column(Text)

    details: Mapped[dict | None] = mapped_column(JSON)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=current_timestamp,
        nullable=False,
    )

    raw_record: Mapped["RawRecord | None"] = relationship(
        back_populates="processing_logs",
    )
