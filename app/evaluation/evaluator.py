from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Optional, Union

from app.entities.schemas import CompanyRecord
from app.entities.service import EntityResolutionService


def load_company_records(path: Union[str, Path]) -> list[CompanyRecord]:
    records: list[CompanyRecord] = []
    with Path(path).open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                payload = json.loads(line)
                records.append(CompanyRecord.model_validate(payload))
    return records


def load_pair_labels(path: Union[str, Path]) -> list[dict[str, Any]]:
    pairs: list[dict[str, Any]] = []
    with Path(path).open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                pairs.append(json.loads(line))
    return pairs


def evaluate_matching(records: list[CompanyRecord], pairs: list[dict[str, Any]], service: Optional[EntityResolutionService] = None) -> dict[str, Any]:
    matcher = service or EntityResolutionService()
    records_by_id = {record.entity_id: record for record in records}
    true_labels = []
    predicted_labels = []
    tp = fp = tn = fn = 0

    for pair in pairs:
        left = records_by_id.get(pair["left_entity_id"])
        right = records_by_id.get(pair["right_entity_id"])
        if left is None or right is None:
            continue
        actual = pair["label"] == "match"
        result = matcher.match_pair(left, right)
        predicted = result.status in {"same_entity", "potential_match"}
        true_labels.append(actual)
        predicted_labels.append(predicted)

        if actual and predicted:
            tp += 1
        elif actual and not predicted:
            fn += 1
        elif not actual and predicted:
            fp += 1
        else:
            tn += 1

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1_score = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
    false_positive_rate = fp / (fp + tn) if (fp + tn) else 0.0
    false_negative_rate = fn / (fn + tp) if (fn + tp) else 0.0

    return {
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(f1_score, 4),
        "confusion_matrix": {"tp": tp, "fp": fp, "tn": tn, "fn": fn},
        "false_positive_rate": round(false_positive_rate, 4),
        "false_negative_rate": round(false_negative_rate, 4),
        "num_pairs": len(pairs),
        "predicted_positive": sum(predicted_labels),
        "actual_positive": sum(true_labels),
    }


def generate_evaluation_report(records_path: Union[str, Path], pairs_path: Union[str, Path], output_path: Optional[Union[str, Path]] = None) -> dict[str, Any]:
    records = load_company_records(records_path)
    pairs = load_pair_labels(pairs_path)
    report = evaluate_matching(records, pairs)
    if output_path is not None:
        target = Path(output_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("w", encoding="utf-8") as handle:
            import json
            json.dump(report, handle, indent=2, sort_keys=True)
    return report
