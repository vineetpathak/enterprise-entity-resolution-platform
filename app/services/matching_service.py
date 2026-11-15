from app.entities.schemas import CompanyRecord, MatchResult
from app.entities.service import EntityResolutionService


class MatchingService:
    def __init__(self) -> None:
        self.engine = EntityResolutionService()

    def match_records(self, left: CompanyRecord, right: CompanyRecord) -> MatchResult:
        return self.engine.match_pair(left, right)
