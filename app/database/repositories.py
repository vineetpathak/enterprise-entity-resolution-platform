from __future__ import annotations

from typing import Any, Generic, Optional, Type, TypeVar

from sqlalchemy import exc
from sqlalchemy.orm import Session

from app.database.models import EntitySource, GoldenRecord, GoldenRecordAttributeSelection, GoldenRecordSource, MatchReview, MergeAuditEntry, SourceRecord

T = TypeVar("T")


class BaseRepository(Generic[T]):
    model: Type[T]

    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, payload: dict[str, Any]) -> T:
        instance = self.model(**payload)
        self.session.add(instance)
        self.session.commit()
        self.session.refresh(instance)
        return instance

    def get_by_id(self, record_id: int) -> Optional[T]:
        return self.session.query(self.model).filter(self.model.id == record_id).first()

    def list(self, limit: int = 100) -> list[T]:
        return self.session.query(self.model).limit(limit).all()

    def update(self, record_id: int, payload: dict[str, Any]) -> Optional[T]:
        instance = self.get_by_id(record_id)
        if instance is None:
            return None
        for key, value in payload.items():
            setattr(instance, key, value)
        self.session.commit()
        self.session.refresh(instance)
        return instance

    def delete(self, record_id: int) -> bool:
        instance = self.get_by_id(record_id)
        if instance is None:
            return False
        self.session.delete(instance)
        self.session.commit()
        return True


class SourceRecordRepository(BaseRepository[SourceRecord]):
    model = SourceRecord

    def get_by_entity_id(self, entity_id: str) -> list[SourceRecord]:
        return self.session.query(SourceRecord).filter(SourceRecord.entity_id == entity_id).all()

    def get_by_source_key(self, source_system: str, source_id: str) -> Optional[SourceRecord]:
        return self.session.query(SourceRecord).filter(SourceRecord.source_system == source_system, SourceRecord.source_id == source_id).first()

    def save(self, payload: dict[str, Any]) -> SourceRecord:
        try:
            return self.create(payload)
        except exc.IntegrityError as exc_info:
            self.session.rollback()
            raise ValueError(f"duplicate source record: {exc_info}") from exc_info


class EntitySourceRepository(BaseRepository[EntitySource]):
    model = EntitySource

    def get_for_entity(self, entity_id: str) -> list[EntitySource]:
        return self.session.query(EntitySource).filter(EntitySource.entity_id == entity_id).all()


class GoldenRecordRepository(BaseRepository[GoldenRecord]):
    model = GoldenRecord

    def get_by_entity_id(self, entity_id: str) -> Optional[GoldenRecord]:
        return self.session.query(GoldenRecord).filter(GoldenRecord.entity_id == entity_id).first()

    def save(self, payload: dict[str, Any]) -> GoldenRecord:
        try:
            return self.create(payload)
        except exc.IntegrityError as exc_info:
            self.session.rollback()
            raise ValueError(f"duplicate golden record: {exc_info}") from exc_info


class GoldenRecordSourceRepository(BaseRepository[GoldenRecordSource]):
    model = GoldenRecordSource

    def get_for_golden_record(self, golden_record_id: str) -> list[GoldenRecordSource]:
        return self.session.query(GoldenRecordSource).filter(GoldenRecordSource.golden_record_id == golden_record_id).all()

    def get_source_ids(self, golden_record_id: str) -> list[int]:
        return [row.source_record_id for row in self.get_for_golden_record(golden_record_id)]


class GoldenRecordAttributeRepository(BaseRepository[GoldenRecordAttributeSelection]):
    model = GoldenRecordAttributeSelection

    def get_for_golden_record(self, golden_record_id: str) -> list[GoldenRecordAttributeSelection]:
        return self.session.query(GoldenRecordAttributeSelection).filter(GoldenRecordAttributeSelection.golden_record_id == golden_record_id).all()


class MatchReviewRepository(BaseRepository[MatchReview]):
    model = MatchReview

    def save(self, payload: dict[str, Any]) -> MatchReview:
        return self.create(payload)


class MergeAuditRepository(BaseRepository[MergeAuditEntry]):
    model = MergeAuditEntry

    def save(self, payload: dict[str, Any]) -> MergeAuditEntry:
        return self.create(payload)

    def get_for_entity(self, entity_id: str) -> list[MergeAuditEntry]:
        return self.session.query(MergeAuditEntry).filter(MergeAuditEntry.merged_entity_id == entity_id).all()


def list_source_records(db: Session, limit: int = 100) -> list[SourceRecord]:
    return SourceRecordRepository(db).list(limit=limit)


def save_source_record(db: Session, payload: dict[str, Any]) -> SourceRecord:
    return SourceRecordRepository(db).save(payload)


def get_golden_record_by_entity_id(db: Session, entity_id: str) -> Optional[GoldenRecord]:
    return GoldenRecordRepository(db).get_by_entity_id(entity_id)


def save_match_review(db: Session, payload: dict[str, Any]) -> MatchReview:
    return MatchReviewRepository(db).save(payload)


def save_merge_audit(db: Session, payload: dict[str, Any]) -> MergeAuditEntry:
    return MergeAuditRepository(db).save(payload)


def create_golden_record_source(db: Session, payload: dict[str, Any]) -> GoldenRecordSource:
    return GoldenRecordSourceRepository(db).create(payload)


def list_golden_record_attributes(db: Session, golden_record_id: str) -> list[GoldenRecordAttributeSelection]:
    return GoldenRecordAttributeRepository(db).get_for_golden_record(golden_record_id)
