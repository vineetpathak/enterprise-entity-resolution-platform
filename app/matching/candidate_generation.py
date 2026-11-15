from collections import defaultdict
from typing import Optional
from urllib.parse import urlparse

from app.entities.schemas import CompanyRecord


def _domain(value: Optional[str]) -> str:
    if not value:
        return ""
    parsed = urlparse(value)
    host = parsed.netloc or parsed.path
    if host.startswith("www."):
        host = host[4:]
    return host.lower()


def generate_candidates(records: list[CompanyRecord]) -> list[tuple[CompanyRecord, CompanyRecord]]:
    buckets = defaultdict(list)
    for record in records:
        normalized_name = (record.normalized_name or "").strip()
        first_token = normalized_name.split()[0] if normalized_name else ""
        domain = _domain(record.website)
        key = (record.country or "unknown", first_token[:5], domain.split(".")[0] if domain else "")
        buckets[key].append(record)

    pairs: list[tuple[CompanyRecord, CompanyRecord]] = []
    for group in buckets.values():
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                pairs.append((group[i], group[j]))
    return pairs
