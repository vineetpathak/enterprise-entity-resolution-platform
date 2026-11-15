from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


class MergeAudit:
    @staticmethod
    def record(event: str, details: dict[str, Any]) -> dict[str, Any]:
        return {
            "event": event,
            "details": details,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
