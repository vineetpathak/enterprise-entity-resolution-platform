
from __future__ import annotations

from typing import Any

from app.standardization.identifiers import normalize_identifier


class MergeValidationError(ValueError):
    """Raised when two records cannot safely be merged."""


def validate_merge(left: dict[str, Any], right: dict[str, Any]) -> None:
    # A record cannot be merged with itself.
    if left.get("entity_id") == right.get("entity_id"):
        raise MergeValidationError("Cannot merge an entity with itself.")

    left_id = left.get("entity_id")
    right_id = right.get("entity_id")
    left_parent = left.get("parent_entity_id")
    right_parent = right.get("parent_entity_id")

    # Direct parent-child relationships must remain separate entities.
    if left_parent == right_id or right_parent == left_id:
        raise MergeValidationError(
            "Cannot merge a parent company with its subsidiary."
        )

    # Different countries may have different registration-number systems.

    left_country = str(left.get("country") or "").strip().upper()
    right_country = str(right.get("country") or "").strip().upper()

    same_country = bool(left_country and right_country and left_country == right_country)

    identifier_fields = ["lei"]

    if same_country:
        identifier_fields.extend(["registration_number", "tax_identifier"])

    matching_identifier_found = False

    for field in identifier_fields:
        left_value = normalize_identifier(str(left.get(field) or ""))
        right_value = normalize_identifier(str(right.get(field) or ""))

        if left_value and right_value:
            if left_value != right_value:
                raise MergeValidationError(
                    f"Conflicting {field}: merge blocked."
                )
            matching_identifier_found = True

    # Website similarity alone is not sufficient identity evidence.

    left_name = normalize_identifier(
        str(left.get("normalized_name") or left.get("legal_name") or "")
    )
    right_name = normalize_identifier(
        str(right.get("normalized_name") or right.get("legal_name") or "")
    )
    same_name = bool(left_name and right_name and left_name == right_name)

    left_address = str(left.get("registered_address") or "").strip().casefold()
    right_address = str(right.get("registered_address") or "").strip().casefold()
    same_address = bool(
        left_address and right_address and left_address == right_address
    )

    if not matching_identifier_found and not (same_name and same_address and same_country):
        raise MergeValidationError(
            "Insufficient legal-entity identity evidence for merge."
        )
