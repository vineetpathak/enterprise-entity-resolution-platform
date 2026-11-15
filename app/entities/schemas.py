from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class CompanyRecord(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    entity_id: str
    source_id: str
    source_system: str
    legal_name: str
    normalized_name: Optional[str] = None
    country: str
    state: Optional[str] = None
    city: Optional[str] = None
    registered_address: Optional[str] = None
    website: Optional[str] = None
    registration_number: Optional[str] = None
    tax_identifier: Optional[str] = None
    lei: Optional[str] = None
    parent_entity_id: Optional[str] = None
    entity_status: str = "active"
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class MatchingDecision(BaseModel):
    status: Literal["same_entity", "potential_match", "different_entity"]
    confidence: float = Field(ge=0.0, le=1.0)
    reasons: list[str] = Field(default_factory=list)
    matched_entity_id: Optional[str] = None


class MatchRequest(BaseModel):
    left: CompanyRecord
    right: CompanyRecord


class MatchResult(BaseModel):
    left_entity_id: str
    right_entity_id: str
    status: Literal["same_entity", "potential_match", "different_entity"]
    confidence: float
    reasons: list[str]


class ReviewInput(BaseModel):
    left_entity_id: str
    right_entity_id: str
    decision: Literal["accept", "reject", "manual_review"]
    notes: str = ""
    reviewed_by: str = "analyst"


class SourceRecordSummary(BaseModel):
    source_record_id: int
    source_system: str
    source_id: str
    legal_name: str
    country: str


class GoldenRecordAttributeSelection(BaseModel):
    field_name: str
    value: Optional[str] = None
    source_record_id: Optional[int] = None
    source_system: Optional[str] = None
    reason: str = "selected_by_survivorship"


class GoldenRecordCreateRequest(BaseModel):
    source_record_ids: list[int]
    preferred_source: str = "left"
    reason: str = "initial_creation"


class GoldenRecordAddSourceRequest(BaseModel):
    source_record_id: int
    reason: str = "additional_source"


class GoldenRecordMergeRequest(BaseModel):
    left_golden_record_id: str
    right_golden_record_id: str
    preferred_source: str = "left"
    reason: str = "merge_golden_records"


class GoldenRecordRevertRequest(BaseModel):
    reason: str = "manual_revert"


class GoldenRecordResponse(BaseModel):
    entity_id: str
    legal_name: str
    normalized_name: Optional[str] = None
    country: str
    state: Optional[str] = None
    city: Optional[str] = None
    registered_address: Optional[str] = None
    website: Optional[str] = None
    registration_number: Optional[str] = None
    tax_identifier: Optional[str] = None
    lei: Optional[str] = None
    parent_entity_id: Optional[str] = None
    entity_status: str = "active"
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    source_record_ids: list[int] = Field(default_factory=list)
    selected_attributes: list[GoldenRecordAttributeSelection] = Field(default_factory=list)
    audit_events: list[dict[str, object]] = Field(default_factory=list)
