from __future__ import annotations

from typing import Any, Optional


class SurvivorshipPolicy:
    @staticmethod
    def choose(field_name: str, left: dict[str, Any], right: dict[str, Any], *, preferred_source: Optional[str] = None) -> Optional[str]:
        left_value = left.get(field_name)
        right_value = right.get(field_name)

        values = [
            ("left", left_value),
            ("right", right_value),
        ]
        cleaned = [
            value for _, value in values if value is not None and str(value).strip() != ""
        ]
        if not cleaned:
            return None

        if left_value == right_value:
            return left_value

        if preferred_source == "right" and right_value not in (None, ""):
            return right_value
        if preferred_source == "left" and left_value not in (None, ""):
            return left_value

        if left_value not in (None, ""):
            return left_value
        return right_value

    @staticmethod
    def choose_field(field_name: str, left: dict[str, Any], right: dict[str, Any], *, preferred_source: Optional[str] = None) -> Optional[str]:
        return SurvivorshipPolicy.choose(field_name, left, right, preferred_source=preferred_source)
