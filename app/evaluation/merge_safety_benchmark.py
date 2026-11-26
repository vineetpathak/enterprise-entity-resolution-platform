
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.data.synthetic_dataset import (
    SyntheticCompanyDataset,
    SyntheticDatasetConfig,
)
from app.merge.survivorship import SurvivorshipPolicy
from app.merge.validation import MergeValidationError, validate_merge


def make_record(**overrides: Any) -> dict[str, Any]:
    record = {
        "entity_id": "E1",
        "source_id": "S1",
        "source_system": "crm",
        "legal_name": "Northwind Traders Ltd",
        "normalized_name": "northwind traders ltd",
        "country": "US",
        "city": "Boston",
        "registered_address": "100 Main Street",
        "website": "https://northwind.example",
        "registration_number": "REG-100",
        "tax_identifier": "TAX-100",
        "lei": "LEI-100",
        "parent_entity_id": None,
        "entity_status": "active",
    }
    record.update(overrides)
    return record


def build_edge_cases() -> list[dict[str, Any]]:
    """Create manually labelled legal-entity edge cases."""
    return [
        {
            "case_id": "valid_same_company",
            "description": "Same company with matching identifiers",
            "expected_merge": True,
            "left": make_record(),
            "right": make_record(entity_id="E2", source_id="S2"),
        },
        {
            "case_id": "conflicting_lei",
            "description": "Different LEIs",
            "expected_merge": False,
            "left": make_record(),
            "right": make_record(
                entity_id="E2", source_id="S2", lei="LEI-200"
            ),
        },
        {
            "case_id": "conflicting_registration",
            "description": "Different registration numbers",
            "expected_merge": False,
            "left": make_record(),
            "right": make_record(
                entity_id="E2",
                source_id="S2",
                registration_number="REG-200",
            ),
        },
        {
            "case_id": "parent_subsidiary",
            "description": "Parent and subsidiary are separate entities",
            "expected_merge": False,
            "left": make_record(entity_id="PARENT"),
            "right": make_record(
                entity_id="SUB",
                source_id="S2",
                parent_entity_id="PARENT",
            ),
        },
        {
            "case_id": "shared_website_only",
            "description": "Different legal entities sharing a website",
            "expected_merge": False,
            "left": make_record(
                registration_number=None,
                tax_identifier=None,
                lei=None,
            ),
            "right": make_record(
                entity_id="E2",
                source_id="S2",
                registration_number=None,
                tax_identifier=None,
                lei=None,
                legal_name="Different Legal Entity Inc",
                normalized_name="different legal entity inc",
            ),
        },
        {
            "case_id": "missing_identity",
            "description": "Both records have missing identity information",
            "expected_merge": False,
            "left": make_record(
                legal_name=None,
                normalized_name=None,
                country=None,
                registered_address=None,
                registration_number=None,
                tax_identifier=None,
                lei=None,
            ),
            "right": make_record(
                entity_id="E2",
                source_id="S2",
                legal_name=None,
                normalized_name=None,
                country=None,
                registered_address=None,
                registration_number=None,
                tax_identifier=None,
                lei=None,
            ),
        },
    ]


def build_synthetic_cases(
    num_records: int = 100,
    seed: int = 42,
) -> list[dict[str, Any]]:
    """Convert the existing synthetic dataset into labelled benchmark pairs."""
    dataset = SyntheticCompanyDataset(
        SyntheticDatasetConfig(
            num_records=num_records,
            seed=seed,
            duplicates_ratio=0.20,
        )
    )

    records, pairs = dataset.generate()
    records_by_id = {
        record["entity_id"]: record for record in records
    }

    cases = []

    for index, pair in enumerate(pairs, start=1):
        left = records_by_id.get(pair["left_entity_id"])
        right = records_by_id.get(pair["right_entity_id"])

        if left is None or right is None:
            continue

        cases.append({
            "case_id": f"synthetic_{index:04d}",
            "description": pair.get("reason", "Synthetic company pair"),
            "expected_merge": pair["label"] == "match",
            "left": left,
            "right": right,
        })

    return cases


def build_benchmark_cases() -> list[dict[str, Any]]:
    """Combine manual edge cases and generated synthetic pairs."""
    return build_edge_cases() + build_synthetic_cases()


def baseline_merge(
    left: dict[str, Any],
    right: dict[str, Any],
) -> bool:
    """Reproduce the original merge behavior without validation."""
    policy = SurvivorshipPolicy()

    fields = [
        "entity_id",
        "source_id",
        "source_system",
        "legal_name",
        "normalized_name",
        "country",
        "state",
        "city",
        "registered_address",
        "website",
        "registration_number",
        "tax_identifier",
        "lei",
        "parent_entity_id",
        "entity_status",
    ]

    merged = {}

    for field in fields:
        merged[field] = policy.choose(
            field,
            left,
            right,
            preferred_source="left",
        )

    return bool(merged)


def improved_merge(
    left: dict[str, Any],
    right: dict[str, Any],
) -> bool:
    """Apply the current legal-entity merge safeguards."""
    try:
        validate_merge(left, right)
        return True
    except MergeValidationError:
        return False


def calculate_metrics(
    cases: list[dict[str, Any]],
    decision_key: str,
) -> dict[str, Any]:
    tp = fp = tn = fn = 0

    for case in cases:
        actual = case["expected_merge"]
        predicted = case[decision_key]

        if actual and predicted:
            tp += 1
        elif not actual and predicted:
            fp += 1
        elif not actual and not predicted:
            tn += 1
        else:
            fn += 1

    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall
        else 0.0
    )

    total = len(cases)
    negative_cases = fp + tn

    return {
        "true_positives": tp,
        "false_positives": fp,
        "true_negatives": tn,
        "false_negatives": fn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(f1, 4),
        "false_merge_rate": round(fp / total, 4) if total else 0.0,
        "false_positive_rate": (
            round(fp / negative_cases, 4) if negative_cases else 0.0
        ),
        "total_cases": total,
    }


def run_benchmark(
    output_path: str | Path = "data/merge_safety_benchmark.json",
) -> dict[str, Any]:
    cases = build_benchmark_cases()

    for case in cases:
        case["baseline_merge"] = baseline_merge(
            case["left"], case["right"]
        )
        case["improved_merge"] = improved_merge(
            case["left"], case["right"]
        )

    baseline_metrics = calculate_metrics(cases, "baseline_merge")
    improved_metrics = calculate_metrics(cases, "improved_merge")

    report = {
        "benchmark": "Synthetic legal entity merge safety",
        "dataset_type": "synthetic",
        "synthetic_record_count": 100,
        "manual_edge_case_count": len(build_edge_cases()),
        "number_of_cases": len(cases),
        "baseline": baseline_metrics,
        "improved": improved_metrics,
        "cases": [
            {
                "case_id": case["case_id"],
                "description": case["description"],
                "expected_merge": case["expected_merge"],
                "baseline_merge": case["baseline_merge"],
                "improved_merge": case["improved_merge"],
            }
            for case in cases
        ],
    }

    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    return report


if __name__ == "__main__":
    print(json.dumps(run_benchmark(), indent=2))
