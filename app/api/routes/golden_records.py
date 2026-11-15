from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.database.models import GoldenRecord, MergeAuditEntry
from app.database.repositories import list_golden_record_attributes
from app.entities.schemas import (
    GoldenRecordAddSourceRequest,
    GoldenRecordCreateRequest,
    GoldenRecordMergeRequest,
    GoldenRecordRevertRequest,
    GoldenRecordResponse,
    SourceRecordSummary,
)
from app.services.golden_record_service import GoldenRecordService

router = APIRouter(prefix="/golden-records", tags=["golden-records"])


def _serialize_golden_record(db: Session, golden_record: GoldenRecord) -> GoldenRecordResponse:
    service = GoldenRecordService(db)
    source_records = service.get_contributing_sources(golden_record.entity_id)
    selected_attributes = [
        {
            "field_name": item.field_name,
            "value": item.value,
            "source_record_id": item.source_record_id,
            "source_system": item.source_system,
            "reason": item.reason,
        }
        for item in list_golden_record_attributes(db, golden_record.entity_id)
    ]
    audit_events = [
        {
            "id": item.id,
            "merged_entity_id": item.merged_entity_id,
            "decision": item.decision,
            "source_record_ids": item.source_record_ids,
            "details": item.details,
            "reviewed_by": item.reviewed_by,
            "reversible": item.reversible,
            "created_at": item.created_at,
        }
        for item in db.query(MergeAuditEntry)
        .filter(MergeAuditEntry.merged_entity_id == golden_record.entity_id)
        .order_by(MergeAuditEntry.created_at.desc())
        .all()
    ]
    return GoldenRecordResponse(
        entity_id=golden_record.entity_id,
        legal_name=golden_record.legal_name,
        normalized_name=golden_record.normalized_name,
        country=golden_record.country,
        state=golden_record.state,
        city=golden_record.city,
        registered_address=golden_record.registered_address,
        website=golden_record.website,
        registration_number=golden_record.registration_number,
        tax_identifier=golden_record.tax_identifier,
        lei=golden_record.lei,
        parent_entity_id=golden_record.parent_entity_id,
        entity_status=golden_record.entity_status,
        created_at=golden_record.created_at,
        updated_at=golden_record.updated_at,
        source_record_ids=[record.id for record in source_records],
        selected_attributes=selected_attributes,
        audit_events=audit_events,
    )


@router.post("", status_code=status.HTTP_201_CREATED, response_model=GoldenRecordResponse)
def create_golden_record(payload: GoldenRecordCreateRequest, db: Session = Depends(get_db)) -> GoldenRecordResponse:
    service = GoldenRecordService(db)
    try:
        golden_record = service.create_from_source_records(
            payload.source_record_ids,
            preferred_source=payload.preferred_source,
            reason=payload.reason,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return _serialize_golden_record(db, golden_record)


@router.get("/{golden_record_id}", response_model=GoldenRecordResponse)
def get_golden_record(golden_record_id: str, db: Session = Depends(get_db)) -> GoldenRecordResponse:
    golden_record = GoldenRecordService(db).get(golden_record_id)
    if golden_record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="golden record not found")
    return _serialize_golden_record(db, golden_record)


@router.get("/{golden_record_id}/sources", response_model=list[SourceRecordSummary])
def get_golden_record_sources(golden_record_id: str, db: Session = Depends(get_db)) -> list[SourceRecordSummary]:
    service = GoldenRecordService(db)
    if service.get(golden_record_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="golden record not found")
    source_records = service.get_contributing_sources(golden_record_id)
    return [
        SourceRecordSummary(
            source_record_id=record.id,
            source_system=record.source_system,
            source_id=record.source_id,
            legal_name=record.legal_name,
            country=record.country,
        )
        for record in source_records
    ]


@router.post("/{golden_record_id}/sources", status_code=status.HTTP_201_CREATED, response_model=GoldenRecordResponse)
def add_golden_record_source(
    golden_record_id: str,
    payload: GoldenRecordAddSourceRequest,
    db: Session = Depends(get_db),
) -> GoldenRecordResponse:
    service = GoldenRecordService(db)
    try:
        golden_record = service.add_source_record(golden_record_id, payload.source_record_id, reason=payload.reason)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return _serialize_golden_record(db, golden_record)


@router.post("/merge", response_model=GoldenRecordResponse)
def merge_golden_records(payload: GoldenRecordMergeRequest, db: Session = Depends(get_db)) -> GoldenRecordResponse:
    service = GoldenRecordService(db)
    try:
        merged = service.merge_two_golden_records(
            payload.left_golden_record_id,
            payload.right_golden_record_id,
            preferred_source=payload.preferred_source,
            reason=payload.reason,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return _serialize_golden_record(db, merged)


@router.post("/{golden_record_id}/revert", response_model=GoldenRecordResponse)
def revert_golden_record_merge(
    golden_record_id: str,
    payload: GoldenRecordRevertRequest,
    db: Session = Depends(get_db),
) -> GoldenRecordResponse:
    service = GoldenRecordService(db)
    try:
        reverted = service.revert_merge(golden_record_id, reason=payload.reason)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return _serialize_golden_record(db, reverted)
