from __future__ import annotations

from app.core.config import get_settings
from app.entities.schemas import CompanyRecord, MatchRequest, MatchResult
from app.matching.candidate_generation import generate_candidates
from app.matching.confidence_scoring import aggregate_confidence
from app.matching.exact_match import exact_match
from app.matching.fuzzy_match import fuzzy_match
from app.matching.probabilistic_match import probabilistic_match
from app.matching.semantic_match import semantic_match


class EntityResolutionService:
    def __init__(self) -> None:
        self.blocking = generate_candidates
        self.settings = get_settings()

    def match_pair(self, left: CompanyRecord, right: CompanyRecord) -> MatchResult:
        candidate_results = {
            "exact": exact_match(left, right),
            "fuzzy": fuzzy_match(left, right),
            "probability": probabilistic_match(left, right),
            "semantic": semantic_match(left, right),
        }

        confidence = aggregate_confidence(candidate_results)
        status = self._classify(confidence)
        reasons = []
        for name, item in candidate_results.items():
            if isinstance(item, dict):
                reasons.extend(item.get("reasons", []))

        return MatchResult(
            left_entity_id=left.entity_id,
            right_entity_id=right.entity_id,
            status=status,
            confidence=confidence,
            reasons=reasons[:8],
        )

    def _classify(self, confidence: float) -> str:
        if confidence >= self.settings.same_entity_threshold:
            return "same_entity"
        if confidence >= self.settings.potential_match_threshold:
            return "potential_match"
        return "different_entity"

    def match_request(self, request: MatchRequest) -> MatchResult:
        return self.match_pair(request.left, request.right)

    def find_candidates(self, records: list[CompanyRecord]) -> list[tuple[CompanyRecord, CompanyRecord]]:
        return self.blocking(records)
