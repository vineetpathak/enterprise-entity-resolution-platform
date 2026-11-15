from __future__ import annotations


def aggregate_confidence(candidate_results: dict[str, dict]) -> float:
    exact_score = float(candidate_results.get("exact", {}).get("score", 0.0))
    fuzzy_score = float(candidate_results.get("fuzzy", {}).get("score", 0.0))
    probabilistic_score = float(candidate_results.get("probability", {}).get("score", 0.0))
    semantic_score = float(candidate_results.get("semantic", {}).get("score", 0.0))

    weighted = (
        0.45 * exact_score
        + 0.25 * fuzzy_score
        + 0.20 * probabilistic_score
        + 0.10 * semantic_score
    )
    return round(max(0.0, min(1.0, weighted)), 4)
