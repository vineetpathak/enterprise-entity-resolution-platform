from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base


class SourceRecord(Base):
    __tablename__ = "source_records"
    __table_args__ = (UniqueConstraint("source_system", "source_id", name="uq_source_record_source"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    entity_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    source_id: Mapped[str] = mapped_column(String(64), nullable=False)
    source_system: Mapped[str] = mapped_column(String(64), nullable=False)
    legal_name: Mapped[str] = mapped_column(String(255), nullable=False)
    normalized_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    country: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    state: Mapped[str] = mapped_column(String(64), nullable=True)
    city: Mapped[str] = mapped_column(String(64), nullable=True)
    registered_address: Mapped[str] = mapped_column(String(255), nullable=True)
    website: Mapped[str] = mapped_column(String(255), nullable=True)
    registration_number: Mapped[str] = mapped_column(String(64), nullable=True)
    tax_identifier: Mapped[str] = mapped_column(String(64), nullable=True)
    lei: Mapped[str] = mapped_column(String(32), nullable=True)
    parent_entity_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    entity_status: Mapped[str] = mapped_column(String(32), default="active")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )


class EntitySource(Base):
    __tablename__ = "entity_sources"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    entity_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    source_record_id: Mapped[int] = mapped_column(ForeignKey("source_records.id"), nullable=False, index=True)
    source_system: Mapped[str] = mapped_column(String(64), nullable=False)
    external_identifier: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class GoldenRecord(Base):
    __tablename__ = "golden_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    entity_id: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    legal_name: Mapped[str] = mapped_column(String(255), nullable=False)
    normalized_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    country: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    state: Mapped[str] = mapped_column(String(64), nullable=True)
    city: Mapped[str] = mapped_column(String(64), nullable=True)
    registered_address: Mapped[str] = mapped_column(String(255), nullable=True)
    website: Mapped[str] = mapped_column(String(255), nullable=True)
    registration_number: Mapped[str] = mapped_column(String(64), nullable=True)
    tax_identifier: Mapped[str] = mapped_column(String(64), nullable=True)
    lei: Mapped[str] = mapped_column(String(32), nullable=True)
    parent_entity_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    entity_status: Mapped[str] = mapped_column(String(32), default="active")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )


class GoldenRecordSource(Base):
    __tablename__ = "golden_record_sources"
    __table_args__ = (UniqueConstraint("golden_record_id", "source_record_id", name="uq_golden_record_source"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    golden_record_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    source_record_id: Mapped[int] = mapped_column(ForeignKey("source_records.id"), nullable=False, index=True)
    source_system: Mapped[str] = mapped_column(String(64), nullable=False)
    source_key: Mapped[str] = mapped_column(String(64), nullable=False)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class GoldenRecordAttributeSelection(Base):
    __tablename__ = "golden_record_attribute_selections"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    golden_record_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    field_name: Mapped[str] = mapped_column(String(64), nullable=False)
    value: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    source_record_id: Mapped[Optional[int]] = mapped_column(ForeignKey("source_records.id"), nullable=True, index=True)
    source_system: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    reason: Mapped[str] = mapped_column(String(128), default="survivorship")
    selected_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class MatchReview(Base):
    __tablename__ = "match_reviews"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    left_entity_id: Mapped[str] = mapped_column(String(64), nullable=False)
    right_entity_id: Mapped[str] = mapped_column(String(64), nullable=False)
    confidence_score: Mapped[float] = mapped_column(Float, default=0.0)
    decision: Mapped[str] = mapped_column(String(32), nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="")
    reviewed_by: Mapped[str] = mapped_column(String(64), default="system")
    reviewed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    is_accepted: Mapped[bool] = mapped_column(Boolean, default=False)


class MergeAuditEntry(Base):
    __tablename__ = "merge_audit_entries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    merged_entity_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    source_record_ids: Mapped[str] = mapped_column(Text, nullable=False)
    decision: Mapped[str] = mapped_column(String(32), nullable=False, default="merge")
    details: Mapped[str] = mapped_column(Text, default="")
    reviewed_by: Mapped[str] = mapped_column(String(64), default="system")
    reversible: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
