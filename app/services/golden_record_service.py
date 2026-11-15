from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional

from sqlalchemy.orm import Session

from app.database.models import GoldenRecord, GoldenRecordAttributeSelection, GoldenRecordSource, MergeAuditEntry, SourceRecord
from app.database.repositories import GoldenRecordAttributeRepository, GoldenRecordRepository, GoldenRecordSourceRepository
from app.merge.survivorship import SurvivorshipPolicy


class GoldenRecordService:
    FIELD_NAMES = [
        "legal_name",
        "normalized_name",
        "country",
        "state",
        "city",
        "registered_address",
        "website",
        "registration_number",
        "tax_identifier",
        "lei",
        "parent_entity_id",
        "entity_status",
    ]

    def __init__(self, session: Session) -> None:
        self.session = session
        self.golden_repository = GoldenRecordRepository(session)
        self.golden_source_repository = GoldenRecordSourceRepository(session)
        self.golden_attribute_repository = GoldenRecordAttributeRepository(session)

    def create_from_source_records(
        self,
        source_record_ids: list[int],
        *,
        preferred_source: str = "left",
        reason: str = "initial_creation",
    ) -> GoldenRecord:
        if not source_record_ids:
            raise ValueError("at least one source record is required")
        if len(source_record_ids) != len(set(source_record_ids)):
            raise ValueError("duplicate source record IDs are not allowed")

        source_records = self.session.query(SourceRecord).filter(SourceRecord.id.in_(source_record_ids)).all()
        if len(source_records) != len(set(source_record_ids)):
            missing = sorted(set(source_record_ids) - {record.id for record in source_records})
            raise ValueError(f"unknown source record IDs: {missing}")

        primary = source_records[0]
        golden_entity_id = f"golden-{primary.entity_id}-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S%f')}"

        golden_record = self.golden_repository.save({
            "entity_id": golden_entity_id,
            "legal_name": primary.legal_name,
            "normalized_name": primary.normalized_name,
            "country": primary.country,
            "state": primary.state,
            "city": primary.city,
            "registered_address": primary.registered_address,
            "website": primary.website,
            "registration_number": primary.registration_number,
            "tax_identifier": primary.tax_identifier,
            "lei": primary.lei,
            "parent_entity_id": primary.parent_entity_id,
            "entity_status": primary.entity_status,
        })

        for source_record in source_records:
            self.golden_source_repository.create({
                "golden_record_id": golden_record.entity_id,
                "source_record_id": source_record.id,
                "source_system": source_record.source_system,
                "source_key": source_record.source_id,
                "is_primary": source_record.id == primary.id,
            })

        self.recalculate_survivorship(golden_record.entity_id, source_record_ids=source_record_ids, preferred_source=preferred_source, reason=reason)
        self._record_audit(
            golden_record.entity_id,
            source_record_ids,
            previous_values={},
            new_values={field: getattr(golden_record, field) for field in self.FIELD_NAMES if getattr(golden_record, field) is not None},
            reason=reason,
            operation="create",
        )
        return golden_record

    def get(self, golden_record_id: str) -> Optional[GoldenRecord]:
        return self.golden_repository.get_by_entity_id(golden_record_id)

    def get_contributing_sources(self, golden_record_id: str) -> list[SourceRecord]:
        source_ids = self.golden_source_repository.get_source_ids(golden_record_id)
        if not source_ids:
            return []
        return self.session.query(SourceRecord).filter(SourceRecord.id.in_(source_ids)).all()

    def add_source_record(self, golden_record_id: str, source_record_id: int, *, reason: str = "additional_source") -> GoldenRecord:
        golden_record = self.get(golden_record_id)
        if golden_record is None:
            raise ValueError(f"golden record not found: {golden_record_id}")

        source_record = self.session.query(SourceRecord).filter(SourceRecord.id == source_record_id).first()
        if source_record is None:
            raise ValueError(f"source record not found: {source_record_id}")

        existing_ids = self.golden_source_repository.get_source_ids(golden_record_id)
        if source_record_id in existing_ids:
            raise ValueError(f"source record {source_record_id} is already attached to this golden record")

        self.golden_source_repository.create({
            "golden_record_id": golden_record.entity_id,
            "source_record_id": source_record.id,
            "source_system": source_record.source_system,
            "source_key": source_record.source_id,
            "is_primary": False,
        })
        self.recalculate_survivorship(golden_record.entity_id, source_record_ids=existing_ids + [source_record_id], preferred_source="left", reason=reason)
        return golden_record

    def recalculate_survivorship(
        self,
        golden_record_id: str,
        *,
        source_record_ids: Optional[list[int]] = None,
        preferred_source: str = "left",
        reason: str = "survivorship_recalculation",
    ) -> GoldenRecord:
        golden_record = self.get(golden_record_id)
        if golden_record is None:
            raise ValueError(f"golden record not found: {golden_record_id}")

        chosen_ids = source_record_ids or self.golden_source_repository.get_source_ids(golden_record_id)
        source_records = self.session.query(SourceRecord).filter(SourceRecord.id.in_(chosen_ids)).all() if chosen_ids else []
        previous_values = {field: getattr(golden_record, field) for field in self.FIELD_NAMES}
        updated_values: dict[str, Any] = {}
        selections: list[dict[str, Any]] = []

        for field in self.FIELD_NAMES:
            chosen_value = self._resolve_field_value(field, source_records, preferred_source=preferred_source)
            if chosen_value is None:
                continue
            updated_values[field] = chosen_value
            selections.append({
                "field_name": field,
                "value": chosen_value,
                "source_record_id": self._field_source(field, source_records, preferred_source=preferred_source),
                "source_system": self._field_source_system(field, source_records, preferred_source=preferred_source),
                "reason": reason,
            })

        for field, value in updated_values.items():
            setattr(golden_record, field, value)

        golden_record.updated_at = datetime.now(timezone.utc)
        self.session.commit()
        self.session.refresh(golden_record)

        for selection in selections:
            self.golden_attribute_repository.create({
                "golden_record_id": golden_record.entity_id,
                "field_name": selection["field_name"],
                "value": str(selection["value"]),
                "source_record_id": selection["source_record_id"],
                "source_system": selection["source_system"],
                "reason": selection["reason"],
            })

        self._record_audit(
            golden_record.entity_id,
            [record.id for record in source_records],
            previous_values=previous_values,
            new_values=updated_values,
            reason=reason,
            operation="update",
        )
        return golden_record

    def merge_two_golden_records(
        self,
        left_golden_record_id: str,
        right_golden_record_id: str,
        *,
        preferred_source: str = "left",
        reason: str = "golden_record_merge",
    ) -> GoldenRecord:
        if left_golden_record_id == right_golden_record_id:
            raise ValueError("duplicate golden record IDs provided for merge")

        left = self.get(left_golden_record_id)
        right = self.get(right_golden_record_id)
        if left is None or right is None:
            raise ValueError("both golden records must exist to merge")

        merged_source_ids = sorted(set(self.golden_source_repository.get_source_ids(left_golden_record_id)) | set(self.golden_source_repository.get_source_ids(right_golden_record_id)))
        if not merged_source_ids:
            raise ValueError("merge requires at least one source record on each golden record")

        merged_payload = self._merge_payload(left, right, preferred_source=preferred_source)
        merged = self.golden_repository.save({
            "entity_id": f"golden-merged-{left.entity_id}-{right.entity_id}-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S%f')}",
            "legal_name": merged_payload["legal_name"],
            "normalized_name": merged_payload["normalized_name"],
            "country": merged_payload["country"],
            "state": merged_payload["state"],
            "city": merged_payload["city"],
            "registered_address": merged_payload["registered_address"],
            "website": merged_payload["website"],
            "registration_number": merged_payload["registration_number"],
            "tax_identifier": merged_payload["tax_identifier"],
            "lei": merged_payload["lei"],
            "parent_entity_id": merged_payload["parent_entity_id"],
            "entity_status": merged_payload["entity_status"],
        })

        for source_id in merged_source_ids:
            source_record = self.session.query(SourceRecord).filter(SourceRecord.id == source_id).first()
            if source_record is not None:
                self.golden_source_repository.create({
                    "golden_record_id": merged.entity_id,
                    "source_record_id": source_record.id,
                    "source_system": source_record.source_system,
                    "source_key": source_record.source_id,
                    "is_primary": False,
                })

        self._record_audit(
            merged.entity_id,
            merged_source_ids,
            previous_values={"left_entity_id": left.entity_id, "right_entity_id": right.entity_id},
            new_values={field: getattr(merged, field) for field in self.FIELD_NAMES if getattr(merged, field) is not None},
            reason=reason,
            operation="merge",
        )
        self.session.commit()
        return merged

    def revert_merge(self, golden_record_id: str, *, reason: str = "manual_revert") -> GoldenRecord:
        golden_record = self.get(golden_record_id)
        if golden_record is None:
            raise ValueError(f"golden record not found: {golden_record_id}")

        audit_entry = self.session.query(MergeAuditEntry).filter(MergeAuditEntry.merged_entity_id == golden_record_id).order_by(MergeAuditEntry.created_at.desc()).first()
        if audit_entry is None:
            raise ValueError(f"no merge audit entry found for {golden_record_id}")

        previous_values = {"entity_id": golden_record.entity_id, "legal_name": golden_record.legal_name}
        golden_record.entity_status = "reverted"
        golden_record.updated_at = datetime.now(timezone.utc)
        self.session.commit()
        self.session.refresh(golden_record)

        self._record_audit(
            golden_record.entity_id,
            [int(item) for item in audit_entry.source_record_ids.split(",") if item.strip()],
            previous_values=previous_values,
            new_values={"entity_status": "reverted", "reason": reason},
            reason=reason,
            operation="revert",
        )
        return golden_record

    def _merge_payload(self, left: GoldenRecord, right: GoldenRecord, *, preferred_source: str) -> dict[str, Any]:
        left_payload = {field: getattr(left, field) for field in self.FIELD_NAMES}
        right_payload = {field: getattr(right, field) for field in self.FIELD_NAMES}
        result: dict[str, Any] = {}
        for field in self.FIELD_NAMES:
            result[field] = SurvivorshipPolicy.choose(field, left_payload, right_payload, preferred_source=preferred_source)
        return result

    def _resolve_field_value(self, field_name: str, source_records: list[SourceRecord], *, preferred_source: str) -> Optional[str]:
        non_empty = [(record.id, getattr(record, field_name, None)) for record in source_records if getattr(record, field_name, None) not in (None, "")]
        if not non_empty:
            return None
        if preferred_source == "right":
            for _source_id, value in reversed(non_empty):
                if value not in (None, ""):
                    return value
        for _source_id, value in non_empty:
            if value not in (None, ""):
                return value
        return None

    def _field_source(self, field_name: str, source_records: list[SourceRecord], *, preferred_source: str) -> Optional[int]:
        non_empty = [(record.id, getattr(record, field_name, None)) for record in source_records if getattr(record, field_name, None) not in (None, "")]
        if not non_empty:
            return None
        if preferred_source == "right":
            for source_id, value in reversed(non_empty):
                if value not in (None, ""):
                    return source_id
        for source_id, value in non_empty:
            if value not in (None, ""):
                return source_id
        return None

    def _field_source_system(self, field_name: str, source_records: list[SourceRecord], *, preferred_source: str) -> Optional[str]:
        source_id = self._field_source(field_name, source_records, preferred_source=preferred_source)
        if source_id is None:
            return None
        for record in source_records:
            if record.id == source_id:
                return record.source_system
        return None

    def _record_audit(
        self,
        golden_record_id: str,
        source_record_ids: list[int],
        *,
        previous_values: dict[str, Any],
        new_values: dict[str, Any],
        reason: str,
        operation: str,
    ) -> MergeAuditEntry:
        details = {
            "previous_values": previous_values,
            "new_values": new_values,
            "reason": reason,
            "operation": operation,
        }
        entry = MergeAuditEntry(
            merged_entity_id=golden_record_id,
            source_record_ids=",".join(str(source_id) for source_id in source_record_ids),
            decision=operation,
            details=str(details),
            reviewed_by="system",
            reversible=True,
        )
        self.session.add(entry)
        self.session.commit()
        self.session.refresh(entry)
        return entry
