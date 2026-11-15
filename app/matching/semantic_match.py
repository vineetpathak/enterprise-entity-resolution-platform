from __future__ import annotations

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.entities.schemas import CompanyRecord


def semantic_match(left: CompanyRecord, right: CompanyRecord) -> dict:
    texts = [
        f"{left.legal_name} {left.registered_address or ''} {left.website or ''}",
        f"{right.legal_name} {right.registered_address or ''} {right.website or ''}",
    ]
    vectorizer = TfidfVectorizer(stop_words="english")
    matrix = vectorizer.fit_transform(texts)
    similarity = cosine_similarity(matrix[0], matrix[1])[0][0]
    return {"match": similarity >= 0.5, "score": float(similarity), "reasons": ["tf-idf cosine similarity"]}
