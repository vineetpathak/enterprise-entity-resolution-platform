from typing import Optional
from urllib.parse import urlparse

from rapidfuzz import fuzz

from app.entities.schemas import CompanyRecord


def _domain(value: Optional[str]) -> str:
    if not value:
        return ""
    parsed = urlparse(value)
    host = parsed.netloc or parsed.path
    if host.startswith("www."):
        host = host[4:]
    return host.lower()


def fuzzy_match(left: CompanyRecord, right: CompanyRecord) -> dict:
    reasons = []
    name_score = fuzz.ratio((left.normalized_name or ""), (right.normalized_name or "")) / 100.0
    address_score = fuzz.ratio((left.registered_address or ""), (right.registered_address or "")) / 100.0
    domain_score = 1.0 if _domain(left.website) and _domain(left.website) == _domain(right.website) else 0.0
    country_score = 1.0 if left.country == right.country else 0.0

    aggregate = 0.45 * name_score + 0.25 * domain_score + 0.2 * address_score + 0.1 * country_score
    if name_score >= 0.9:
        reasons.append("name similarity is strong")
    if domain_score:
        reasons.append("website domain matches")
    if address_score >= 0.75:
        reasons.append("address similarity is high")
    if country_score:
        reasons.append("country matches")

    return {"match": aggregate >= 0.55, "score": min(aggregate, 1.0), "reasons": reasons}
