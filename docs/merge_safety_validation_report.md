# Legal Entity Merge Safety Validation Report

## 1. Objective

Improve the existing Python entity-resolution project by preventing incorrect merges between separate legal entities that may have similar names, shared websites, or conflicting registration details.

## 2. Implementation

A merge validation layer was added before the merge operation.

The validation checks:
- Records cannot be merged with themselves.
- Direct parent and subsidiary entities cannot be merged.
- Conflicting legal identifiers block a merge.
- Shared websites alone are not sufficient evidence for a merge.
- Missing identity information blocks a merge when sufficient evidence is unavailable.
- Matching legal identifiers can support a merge.

The API returns HTTP 409 when merge validation rejects a request.

## 3. Benchmark Method

The benchmark uses synthetic company records and manually labelled legal-entity edge cases.

- Synthetic records: 100
- Manual edge cases: 6
- Total evaluated pairs: 247

The baseline represents the original merge operation without legal-entity validation. The improved version applies the new validation safeguards.

## 4. Benchmark Results

| Metric | Original merge behaviour | Improved safeguards |
|---|---:|---:|
| True positives | 21 | 21 |
| False positives | 226 | 0 |
| True negatives | 0 | 226 |
| False negatives | 0 | 0 |
| Precision | 0.0850 | 1.0000 |
| Recall | 1.0000 | 1.0000 |
| F1 score | 0.1567 | 1.0000 |
| False positive rate | 1.0000 | 0.0000 |
| False merge rate | 0.9150 | 0.0000 |

False positive rate = FP / (FP + TN).

False merge rate = FP / total evaluated pairs.

## 5. Test Results

- Total automated tests: 23
- Passed: 23
- Failed: 0
- Overall application code coverage: 88%

The tests include API integration, matching, merge validation, synthetic dataset evaluation, benchmark checks and standardization.

## 6. Limitations

The benchmark uses synthetic data and a manually labelled set of edge cases. The results do not establish production performance.

The baseline represents the original permissive merge operation without validation. It is not a comparison against the original entity-matching algorithm.

The current validation is a first-pass safeguard and should receive further testing for indirect corporate relationships, jurisdiction-specific identifier rules and production data quality.

## 7. Deliverables

- Merge validation implementation
- Updated merge API handling
- Unit and integration tests
- Synthetic benchmark implementation
- Synthetic benchmark JSON results
- Automated test and coverage evidence
