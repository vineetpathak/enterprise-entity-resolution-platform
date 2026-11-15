from app.entities.schemas import CompanyRecord
from app.entities.service import EntityResolutionService


def test_identical_records_score_high_confidence():
    left = CompanyRecord(
        entity_id="E1",
        source_id="S1",
        source_system="crm",
        legal_name="Northwind Traders Ltd",
        normalized_name="northwind traders ltd",
        country="US",
        city="Boston",
        registered_address="Boston Main Street 101",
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
        registered_address="Boston Main Street 101",
        website="https://northwindtraders.com",
        registration_number="REG-100",
        tax_identifier="TAX-1000",
        lei="LEI-2000",
    )

    service = EntityResolutionService()
    result = service.match_pair(left, right)
    assert result.status == "same_entity"
    assert result.confidence >= 0.9


def test_conflicting_identifiers_and_missing_values_are_handled_safely():
    left = CompanyRecord(
        entity_id="V1",
        source_id="S1",
        source_system="crm",
        legal_name="Acme Labs",
        normalized_name="acme labs",
        country="US",
        city="Boston",
        registered_address="100 Main St",
        website="https://acme.com",
        registration_number=None,
        tax_identifier="TAX-999",
        lei="LEI-001",
    )
    right = CompanyRecord(
        entity_id="V2",
        source_id="S2",
        source_system="legacy",
        legal_name="Acme Labs Plc",
        normalized_name="acme labs plc",
        country="US",
        city="Boston",
        registered_address="100 Main St",
        website="https://different-acme.com",
        registration_number="REG-999",
        tax_identifier=None,
        lei="LEI-002",
    )

    service = EntityResolutionService()
    result = service.match_pair(left, right)
    assert result.status in {"potential_match", "same_entity", "different_entity"}
    assert result.confidence >= 0.0
    assert isinstance(result.reasons, list)


def test_false_positive_and_false_negative_boundary_cases():
    service = EntityResolutionService()

    same_name_different_country = CompanyRecord(
        entity_id="P1", source_id="S1", source_system="crm",
        legal_name="Summit Capital", normalized_name="summit capital", country="US", city="Boston",
        registered_address="1 Federal St", website="https://summitcap.example", registration_number="REG-11",
        tax_identifier="TAX-11", lei="LEI-11",
    )
    same_name_different_country_2 = CompanyRecord(
        entity_id="P2", source_id="S2", source_system="erp",
        legal_name="Summit Capital", normalized_name="summit capital", country="GB", city="London",
        registered_address="1 London Rd", website="https://summitcap.example", registration_number="REG-22",
        tax_identifier="TAX-22", lei="LEI-22",
    )

    different_name_same_country = CompanyRecord(
        entity_id="N1", source_id="S3", source_system="crm",
        legal_name="Blue Harbor Group", normalized_name="blue harbor group", country="US", city="Seattle",
        registered_address="9 Oak St", website="https://blueharbor.example", registration_number="REG-33",
        tax_identifier="TAX-33", lei="LEI-33",
    )
    different_name_same_country_2 = CompanyRecord(
        entity_id="N2", source_id="S4", source_system="erp",
        legal_name="Red Harbor Group", normalized_name="red harbor group", country="US", city="Seattle",
        registered_address="9 Oak St", website="https://redharbor.example", registration_number="REG-44",
        tax_identifier="TAX-44", lei="LEI-44",
    )

    assert service.match_pair(same_name_different_country, same_name_different_country_2).status != "same_entity"
    assert service.match_pair(different_name_same_country, different_name_same_country_2).status == "different_entity"
