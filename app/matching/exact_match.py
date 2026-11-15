from app.entities.schemas import CompanyRecord


def exact_match(left: CompanyRecord, right: CompanyRecord) -> dict:
    reasons = []
    score = 0.0
    if left.registration_number and right.registration_number:
        if left.registration_number == right.registration_number:
            score += 0.45
            reasons.append("registration identifiers match")
        elif left.registration_number and right.registration_number:
            reasons.append("registration identifier differs")

    if left.tax_identifier and right.tax_identifier:
        if left.tax_identifier == right.tax_identifier:
            score += 0.25
            reasons.append("tax identifiers match")

    if left.lei and right.lei:
        if left.lei == right.lei:
            score += 0.2
            reasons.append("LEI matches")

    if left.normalized_name and right.normalized_name:
        if left.normalized_name == right.normalized_name:
            score += 0.1
            reasons.append("normalized company name matches")

    return {
        "match": score >= 0.45,
        "score": min(score, 1.0),
        "reasons": reasons,
    }
