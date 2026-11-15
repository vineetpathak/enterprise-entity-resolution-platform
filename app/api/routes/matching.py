from fastapi import APIRouter

from app.entities.schemas import MatchRequest, MatchResult
from app.entities.service import EntityResolutionService

router = APIRouter(prefix="/matching", tags=["matching"])
service = EntityResolutionService()


@router.post("", response_model=MatchResult)
def match_records(request: MatchRequest) -> MatchResult:
    return service.match_request(request)
