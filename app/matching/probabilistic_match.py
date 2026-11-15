from app.entities.schemas import CompanyRecord


def probabilistic_match(left: CompanyRecord, right: CompanyRecord) -> dict:
    weights = {
        "name": 0.35,
        "website": 0.2,
        "registration": 0.2,
        "address": 0.15,
        "country": 0.1,
    }
    score = 0.0
    reasons = []

    if left.normalized_name and right.normalized_name:
        name_similarity = 1.0 if left.normalized_name == right.normalized_name else 0.7
        score += weights["name"] * name_similarity
        reasons.append("name evidence")
    if left.website and right.website:
        website_similarity = 1.0 if left.website == right.website else 0.35 if left.website.split("/")[2].split(":")[0] == right.website.split("/")[2].split(":")[0] else 0.0
        score += weights["website"] * website_similarity
        if website_similarity > 0:
            reasons.append("website evidence")
    if left.registration_number and right.registration_number:
        registration_similarity = 1.0 if left.registration_number == right.registration_number else 0.0
        score += weights["registration"] * registration_similarity
        if registration_similarity:
            reasons.append("registration evidence")
    if left.registered_address and right.registered_address:
        address_similarity = 0.7 if left.registered_address.lower() == right.registered_address.lower() else 0.3 if left.city == right.city else 0.0
        score += weights["address"] * address_similarity
        if address_similarity > 0:
            reasons.append("address evidence")
    if left.country and right.country:
        country_similarity = 1.0 if left.country == right.country else 0.0
        score += weights["country"] * country_similarity
        if country_similarity:
            reasons.append("country evidence")

    return {"match": score >= 0.55, "score": min(score, 1.0), "reasons": reasons}
