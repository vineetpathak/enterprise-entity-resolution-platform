from __future__ import annotations
from app.merge.validation import validate_merge
from typing import Any, Optional

from app.merge.audit import MergeAudit
from app.merge.survivorship import SurvivorshipPolicy


class MergeEngine:
    def __init__(self, policy: Optional[SurvivorshipPolicy] = None) -> None:
        self.policy = policy or SurvivorshipPolicy()

    def merge(self, left: dict[str, Any], right: dict[str, Any], *, preferred_source: Optional[str] = "left") -> dict[str, Any]:
        validate_merge(left, right)
        fields = [
            "entity_id",
            "source_id",
            "source_system",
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
        merged: dict[str, Any] = {}
        for field in fields:
            merged[field] = self.policy.choose(field, left, right, preferred_source=preferred_source)

        merged["source_record_ids"] = sorted({str(left.get("source_id", "")), str(right.get("source_id", ""))})
        merged["merged_entity_id"] = left.get("entity_id") or right.get("entity_id")
        merged["merge_audit"] = MergeAudit.record(
            "merge",
            {
                "source_ids": merged["source_record_ids"],
                "preferred_source": preferred_source,
                "merged_entity_id": merged["merged_entity_id"],
            },
        )
        return merged


    def revert_merge(self, merged_record: dict[str, Any], *, reason: str = "manual_reversal") -> dict[str, Any]:
        reverted = dict(merged_record)
        reverted["reverted"] = True
        reverted["reversal_reason"] = reason
        reverted["merge_audit"] = MergeAudit.record(
            "revert",
            {
                "merged_entity_id": merged_record.get("merged_entity_id"),
                "source_ids": merged_record.get("source_record_ids", []),
                "reason": reason,
            },
        )
        return reverted
