from __future__ import annotations

from typing import Optional
from uuid import uuid4

from app.entities.schemas import CompanyRecord
from app.standardization.company_name import normalize_company_name


def build_company(
    name: str,
    country: str,
    city: str,
    website: str,
    registration_number: Optional[str] = None,
    tax_identifier: Optional[str] = None,
    lei: Optional[str] = None,
) -> CompanyRecord:
    return CompanyRecord(
        entity_id=str(uuid4()),
        source_id=str(uuid4()),
        source_system="synthetic",
        legal_name=name,
        normalized_name=normalize_company_name(name),
        country=country,
        city=city,
        registered_address=f"{city} Main Street 101",
        website=website,
        registration_number=registration_number,
        tax_identifier=tax_identifier,
        lei=lei,
        entity_status="active",
    )


def generate_dataset(n: int = 20) -> list[CompanyRecord]:
    names = [
        "Northwind Traders Ltd",
        "Northwind Traders Limited",
        "Apex Pharmaceuticals Inc",
        "Apex Pharma Corp",
        "Harbor Logistics Private Limited",
        "BluePeak Energy LLC",
        "BluePeak Energy Corporation",
        "Summit Retail Group",
    ]
    records: list[CompanyRecord] = []
    for index in range(min(n, len(names))):
        record = build_company(
            names[index],
            "US" if index % 2 == 0 else "GB",
            "Boston" if index % 2 == 0 else "London",
            f"https://www.{names[index].lower().replace(' ', '')}.com",
            f"REG-{index + 100}",
            f"TAX-{index + 1000}",
            f"LEI-{index + 2000}",
        )
        records.append(record)
    return records


if __name__ == "__main__":
    records = generate_dataset()
    for record in records:
        print(record.model_dump_json())
