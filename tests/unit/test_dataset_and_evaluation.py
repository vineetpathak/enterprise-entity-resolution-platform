import json
from pathlib import Path

from app.data.synthetic_dataset import SyntheticCompanyDataset, SyntheticDatasetConfig
from app.entities.schemas import CompanyRecord
from app.entities.service import EntityResolutionService
from app.evaluation.evaluator import evaluate_matching, generate_evaluation_report
from app.matching.candidate_generation import generate_candidates
from app.matching.confidence_scoring import aggregate_confidence


def test_synthetic_dataset_generates_duplicates_and_non_matches() -> None:
    dataset = SyntheticCompanyDataset(
        SyntheticDatasetConfig(num_records=50, seed=7, duplicates_ratio=0.2, output_dir="data/synthetic")
    )
    records, pairs = dataset.generate()

    assert len(records) >= 50
    assert any(pair["label"] == "match" for pair in pairs)
    assert any(pair["label"] == "non_match" for pair in pairs)
    assert all("entity_id" in record for record in records)


def test_candidate_generation_and_confidence_scoring() -> None:
    left = CompanyRecord(
        entity_id="E1",
        source_id="S1",
        source_system="crm",
        legal_name="Northwind Traders Ltd",
        normalized_name="northwind traders ltd",
        country="US",
        city="Boston",
        registered_address="123 Main Street",
        website="https://northwindtraders.com",
        registration_number="REG-100",
        tax_identifier="TAX-1000",
        lei="LEI-2000",
    )
    right = CompanyRecord(
        entity_id="E2",
        source_id="S2",
        source_system="erp",
        legal_name="Northwind Traders Limited",
        normalized_name="northwind traders ltd",
        country="US",
        city="Boston",
        registered_address="123 Main Street",
        website="https://northwindtraders.com",
        registration_number="REG-100",
        tax_identifier="TAX-1000",
        lei="LEI-2000",
    )

    assert generate_candidates([left, right])
    score = aggregate_confidence({
        "exact": {"score": 1.0},
        "fuzzy": {"score": 0.9},
        "probability": {"score": 0.85},
        "semantic": {"score": 0.8},
    })
    assert 0.0 <= score <= 1.0


def test_evaluation_report_and_file_output(tmp_path: Path) -> None:
    records = [
        CompanyRecord(
            entity_id="A1",
            source_id="S1",
            source_system="crm",
            legal_name="Acme Limited",
            normalized_name="acme limited",
            country="US",
            city="Boston",
            registered_address="1 Main St",
            website="https://acme.example",
            registration_number="REG-1",
            tax_identifier="TAX-1",
            lei="LEI-1",
        ),
        CompanyRecord(
            entity_id="A2",
            source_id="S2",
            source_system="erp",
            legal_name="Acme Limited",
            normalized_name="acme limited",
            country="US",
            city="Boston",
            registered_address="1 Main St",
            website="https://acme.example",
            registration_number="REG-1",
            tax_identifier="TAX-1",
            lei="LEI-1",
        ),
        CompanyRecord(
            entity_id="B1",
            source_id="S3",
            source_system="crm",
            legal_name="Beta Labs",
            normalized_name="beta labs",
            country="CA",
            city="Toronto",
            registered_address="5 Oak Ave",
            website="https://beta.example",
            registration_number="REG-3",
            tax_identifier="TAX-3",
            lei="LEI-3",
        ),
    ]
    pairs = [
        {"left_entity_id": "A1", "right_entity_id": "A2", "label": "match"},
        {"left_entity_id": "A1", "right_entity_id": "B1", "label": "non_match"},
    ]

    report = evaluate_matching(records, pairs, EntityResolutionService())
    assert report["precision"] == 1.0
    assert report["confusion_matrix"]["tp"] == 1
    assert report["confusion_matrix"]["fp"] == 0

    records_path = tmp_path / "records.jsonl"
    pairs_path = tmp_path / "pairs.jsonl"
    with records_path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(record.model_dump_json() + "\n")
    with pairs_path.open("w", encoding="utf-8") as handle:
        for pair in pairs:
            handle.write(json.dumps(pair) + "\n")

    output_path = tmp_path / "report.json"
    report_file = generate_evaluation_report(records_path=records_path, pairs_path=pairs_path, output_path=output_path)
    assert output_path.exists()
    assert report_file["num_pairs"] == 2
