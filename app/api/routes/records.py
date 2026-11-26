from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.merge.validation import MergeValidationError
from app.api.dependencies import get_db
from app.database.repositories import SourceRecordRepository, list_source_records, save_source_record
from app.entities.schemas import CompanyRecord
from app.merge.merge_engine import MergeEngine

router = APIRouter(prefix="/records", tags=["records"])


class MergeRequest(BaseModel):
    left_entity_id: str
    right_entity_id: str
    preferred_source: str = "left"
    reason: str = "manual_review"


@router.get("")
def list_records(limit: int = 100, db: Session = Depends(get_db)) -> list[dict]:
    records = list_source_records(db, limit=limit)
    return [CompanyRecord.model_validate(record).model_dump(mode="json") for record in records]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_record(payload: CompanyRecord, db: Session = Depends(get_db)) -> dict:
    record = save_source_record(db, payload.model_dump())
    return CompanyRecord.model_validate(record).model_dump(mode="json")


@router.post("/merge")
def merge_records(payload: MergeRequest, db: Session = Depends(get_db)) -> dict:
    repository = SourceRecordRepository(db)
    left_records = repository.get_by_entity_id(payload.left_entity_id)
    right_records = repository.get_by_entity_id(payload.right_entity_id)

    if not left_records or not right_records:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="one or both records were not found")

    left = CompanyRecord.model_validate(left_records[0]).model_dump(mode="json")
    right = CompanyRecord.model_validate(right_records[0]).model_dump(mode="json")
    try:
        merged = MergeEngine().merge(
            left, right, preferred_source=payload.preferred_source
        )
    except MergeValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
    return {
        "merged_record": merged,
        "reason": payload.reason,
        "reversible": True,
    }
