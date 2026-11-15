class EntityResolutionError(Exception):
    """Base domain exception."""


class RecordNotFoundError(EntityResolutionError):
    pass


class CandidateGenerationError(EntityResolutionError):
    pass


class MatchingError(EntityResolutionError):
    pass
