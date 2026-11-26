
import pytest

from app.merge.merge_engine import MergeEngine


def make_record(**overrides):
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


def test_matching_legal_identifiers_allow_merge():
    left = make_record()
    right = make_record(entity_id="E2", source_id="S2")

    result = MergeEngine().merge(left, right)

    assert result["merged_entity_id"] == "E1"
    assert len(result["source_record_ids"]) == 2


def test_conflicting_lei_blocks_merge():
    left = make_record()
    right = make_record(
        entity_id="E2",
        source_id="S2",
        lei="LEI-200",
    )

    with pytest.raises(ValueError):
        MergeEngine().merge(left, right)


def test_conflicting_registration_number_blocks_merge():
    left = make_record()
    right = make_record(
        entity_id="E2",
        source_id="S2",
        registration_number="REG-200",
    )

    with pytest.raises(ValueError):
        MergeEngine().merge(left, right)


def test_parent_and_subsidiary_cannot_be_merged():
    parent = make_record(entity_id="PARENT")
    subsidiary = make_record(
        entity_id="SUB",
        source_id="S2",
        parent_entity_id="PARENT",
    )

    with pytest.raises(ValueError):
        MergeEngine().merge(parent, subsidiary)


def test_shared_website_alone_does_not_allow_merge():
    left = make_record()
    right = make_record(
        entity_id="E2",
        source_id="S2",
        registration_number=None,
        tax_identifier=None,
        lei=None,
        normalized_name="different legal entity",
    )

    with pytest.raises(ValueError):
        MergeEngine().merge(left, right)


def test_missing_identity_information_blocks_merge():
    left = make_record(
        legal_name=None,
        normalized_name=None,
        country=None,
        registered_address=None,
        registration_number=None,
        tax_identifier=None,
        lei=None,
    )

    right = make_record(
        entity_id="E2",
        source_id="S2",
        legal_name=None,
        normalized_name=None,
        country=None,
        registered_address=None,
        registration_number=None,
        tax_identifier=None,
        lei=None,
    )

    with pytest.raises(ValueError):
        MergeEngine().merge(left, right)
