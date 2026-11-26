from uuid import uuid4

from fastapi.testclient import TestClient

from app.database.connection import SessionLocal
from app.database.models import SourceRecord
from app.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_matching_endpoint():
    payload = {
        "left": {
            "entity_id": "E1",
            "source_id": "S1",
            "source_system": "crm",
            "legal_name": "Northwind Traders Ltd",
            "normalized_name": "northwind traders ltd",
            "country": "US",
            "city": "Boston",
            "registered_address": "Boston Main Street 101",
            "website": "https://northwindtraders.com",
            "registration_number": "REG-100",
            "tax_identifier": "TAX-1000",
            "lei": "LEI-2000",
        },
        "right": {
            "entity_id": "E2",
            "source_id": "S2",
            "source_system": "erp",
            "legal_name": "Northwind Traders Limited",
            "normalized_name": "northwind traders ltd",
            "country": "US",
            "city": "Boston",
            "registered_address": "Boston Main Street 101",
            "website": "https://northwindtraders.com",
            "registration_number": "REG-100",
            "tax_identifier": "TAX-1000",
            "lei": "LEI-2000",
        },
    }
    response = client.post("/api/v1/matching", json=payload)
    assert response.status_code == 200
    assert response.json()["status"] in {"same_entity", "potential_match"}


def test_merge_records_endpoint():
    uid = uuid4().hex[:8]
    db = SessionLocal()
    db.query(SourceRecord).filter(SourceRecord.entity_id.like("MERGE-%")).delete()
    db.add(
        SourceRecord(
            entity_id=f"MERGE-LEFT-{uid}",
            source_id=f"LEFT-UNIQUE-{uid}",
            source_system="crm",
            legal_name="Northwind Traders Ltd",
            normalized_name="northwind traders ltd",
            country="US",
            city="Boston",
            registered_address="101 Main St",
            website="https://northwindtraders.com",
            registration_number="REG-100",
            tax_identifier="TAX-1000",
            lei="LEI-2000",
        )
    )
    db.add(
        SourceRecord(
            entity_id=f"MERGE-RIGHT-{uid}",
            source_id=f"RIGHT-UNIQUE-{uid}",
            source_system="erp",
            legal_name="Northwind Traders LLC",
            normalized_name="northwind traders llc",
            country="US",
            city="Boston",
            registered_address="101 Main St",
            website="https://northwindtraders.com",
            registration_number="REG-100",
            tax_identifier="TAX-1000",
            lei="LEI-2000",
        )
    )
    db.commit()
    db.close()

    response = client.post(
        "/api/v1/records/merge",
        json={
            "left_entity_id": f"MERGE-LEFT-{uid}",
            "right_entity_id": f"MERGE-RIGHT-{uid}",
            "preferred_source": "left",
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["merged_record"]["legal_name"] == "Northwind Traders Ltd"
    assert payload["merged_record"]["source_record_ids"]


def test_merge_records_api_blocks_conflicting_lei():
    uid = uuid4().hex[:8]
    db = SessionLocal()

    db.add_all([
        SourceRecord(
            entity_id=f"UNSAFE-LEFT-{uid}",
            source_id=f"UNSAFE-LEFT-SOURCE-{uid}",
            source_system="crm",
            legal_name="Northwind Traders Ltd",
            normalized_name="northwind traders ltd",
            country="US",
            registered_address="101 Main St",
            registration_number="REG-100",
            tax_identifier="TAX-100",
            lei="LEI-100",
        ),
        SourceRecord(
            entity_id=f"UNSAFE-RIGHT-{uid}",
            source_id=f"UNSAFE-RIGHT-SOURCE-{uid}",
            source_system="erp",
            legal_name="Northwind Traders Ltd",
            normalized_name="northwind traders ltd",
            country="US",
            registered_address="101 Main St",
            registration_number="REG-100",
            tax_identifier="TAX-100",
            lei="LEI-200",
        ),
    ])

    db.commit()
    db.close()

    response = client.post(
        "/api/v1/records/merge",
        json={
            "left_entity_id": f"UNSAFE-LEFT-{uid}",
            "right_entity_id": f"UNSAFE-RIGHT-{uid}",
            "preferred_source": "left",
        },
    )

    assert response.status_code == 409
    assert "Conflicting lei" in response.json()["detail"]


def test_golden_record_lifecycle_endpoints():
    uid = uuid4().hex[:8]
    db = SessionLocal()
    db.query(SourceRecord).filter(SourceRecord.entity_id.like("GR-%")).delete()
    left = SourceRecord(
        entity_id=f"GR-LEFT-{uid}",
        source_id=f"GR-LEFT-SOURCE-{uid}",
        source_system="crm",
        legal_name="Acme Analytics",
        normalized_name="acme analytics",
        country="US",
        city="Austin",
        registered_address="100 Main St",
        website="https://acme-analytics.com",
        registration_number="REG-1",
        tax_identifier="TAX-1",
        lei="LEI-1",
    )
    right = SourceRecord(
        entity_id=f"GR-RIGHT-{uid}",
        source_id=f"GR-RIGHT-SOURCE-{uid}",
        source_system="erp",
        legal_name="Acme Analytics LLC",
        normalized_name="acme analytics llc",
        country="US",
        city="Austin",
        registered_address="100 Main St",
        website="https://acme-analytics.com",
        registration_number="REG-1",
        tax_identifier="TAX-1",
        lei="LEI-1",
    )
    db.add_all([left, right])
    db.commit()
    left_id = left.id
    right_id = right.id
    db.close()

    create_response = client.post(
        "/api/v1/golden-records",
        json={"source_record_ids": [left_id, right_id], "preferred_source": "left", "reason": "initial_creation"},
    )
    assert create_response.status_code == 201, create_response.text
    golden = create_response.json()
    assert golden["legal_name"] == "Acme Analytics"
    assert golden["source_record_ids"] == [left_id, right_id]

    add_response = client.post(
        f"/api/v1/golden-records/{golden['entity_id']}/sources",
        json={"source_record_id": left_id, "reason": "additional_source"},
    )
    assert add_response.status_code == 400

    sources_response = client.get(f"/api/v1/golden-records/{golden['entity_id']}/sources")
    assert sources_response.status_code == 200
    assert len(sources_response.json()) >= 2

    create_second = client.post(
        "/api/v1/golden-records",
        json={"source_record_ids": [left_id], "preferred_source": "left", "reason": "second_creation"},
    )
    assert create_second.status_code == 201
    second = create_second.json()

    merge_response = client.post(
        "/api/v1/golden-records/merge",
        json={
            "left_golden_record_id": golden["entity_id"],
            "right_golden_record_id": second["entity_id"],
            "preferred_source": "left",
            "reason": "merge_golden_records",
        },
    )
    assert merge_response.status_code == 200, merge_response.text
    merged = merge_response.json()
    assert merged["entity_id"]

    revert_response = client.post(
        f"/api/v1/golden-records/{merged['entity_id']}/revert",
        json={"reason": "manual_revert"},
    )
    assert revert_response.status_code == 200, revert_response.text
    assert revert_response.json()["entity_status"] == "reverted"
