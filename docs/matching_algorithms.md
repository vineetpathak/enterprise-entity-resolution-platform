# Matching algorithms

## Exact matching

This layer compares identifiers such as registration numbers, LEI, tax IDs, and normalized names. It provides high-confidence signals but only works when the identifiers are available and identical.

## Fuzzy matching

Fast fuzzy comparisons are computed using `rapidfuzz` for names and address similarity.

## Probabilistic matching

A weighted rule-based probabilistic match models attribute agreement and disagreement. It is intentionally explainable and suitable for business review.

## Semantic matching

TF-IDF and cosine similarity provide a lightweight semantic layer for text-based similarity across records.
