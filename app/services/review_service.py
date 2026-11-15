class ReviewService:
    @staticmethod
    def decide(decision: str) -> str:
        mapping = {
            "accept": "same_entity",
            "reject": "different_entity",
            "manual_review": "potential_match",
        }
        return mapping.get(decision, "potential_match")
