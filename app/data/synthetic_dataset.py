from __future__ import annotations

import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional


@dataclass
class SyntheticDatasetConfig:
    num_records: int = 5000
    seed: int = 42
    duplicates_ratio: float = 0.18
    output_dir: str = "data/synthetic"


class SyntheticCompanyDataset:
    """Generate a realistic synthetic company dataset with labeled duplicates and non-matches."""

    legal_suffixes = [
        "Ltd",
        "Limited",
        "LLC",
        "Inc",
        "Corp",
        "Corporation",
        "Private Limited",
        "PVT LTD",
        "PLC",
        "Group",
    ]
    source_systems = ["crm", "erp", "masterdata", "marketing", "billing", "legacy"]
    countries = ["US", "GB", "DE", "FR", "CA", "AU", "IN", "SG"]
    cities = {
        "US": ["Boston", "Chicago", "New York", "Austin", "Seattle"],
        "GB": ["London", "Manchester", "Birmingham", "Leeds", "Glasgow"],
        "DE": ["Berlin", "Munich", "Frankfurt", "Hamburg"],
        "FR": ["Paris", "Lyon", "Marseille", "Nice"],
        "CA": ["Toronto", "Vancouver", "Montreal"],
        "AU": ["Sydney", "Melbourne", "Perth"],
        "IN": ["Bengaluru", "Mumbai", "Delhi", "Hyderabad"],
        "SG": ["Singapore"],
    }
    base_names = [
        "Asterion",
        "BluePeak",
        "Crescent",
        "Summit",
        "Northwind",
        "Harbor",
        "Lattice",
        "Helios",
        "Fieldstone",
        "Orion",
        "Evergreen",
        "Silverline",
        "Redwood",
        "MapleLeaf",
        "Horizon",
    ]

    def __init__(self, config: Optional[SyntheticDatasetConfig] = None) -> None:
        self.config = config or SyntheticDatasetConfig()
        self.rng = random.Random(self.config.seed)

    def _random_suffix(self) -> str:
        return self.rng.choice(self.legal_suffixes)

    def _variant_name(self, name: str) -> str:
        variants = [name]
        if len(name) > 4:
            variants.append(name.replace(" ", ""))
            variants.append(name + " " + self._random_suffix())
        mistakes = [
            name.replace("i", "1").replace("o", "0"),
            name.lower(),
            name.replace("ee", "e"),
            name.replace("ph", "f"),
        ]
        for candidate in mistakes:
            if candidate not in variants:
                variants.append(candidate)
        return self.rng.choice(variants)

    def _variant_website(self, domain: str) -> str:
        domain = domain.lower().replace("https://", "").replace("http://", "")
        choices = [
            f"https://{domain}",
            f"https://www.{domain}",
            f"http://{domain}",
            f"https://{domain}/index.php",
            f"https://{domain}?utm=campaign",
        ]
        return self.rng.choice(choices)

    def _variant_address(self, street: str, city: str, country: str) -> str:
        street_variants = [street, f"{street} Apt {self.rng.randint(1, 99)}", f"{street} Unit {self.rng.randint(1, 50)}"]
        city_variants = [city, city.upper(), f"{city} City"]
        return f"{self.rng.choice(street_variants)}, {self.rng.choice(city_variants)}, {country}"

    def _build_entity(self, entity_id: str, canonical_name: str, country: str, city: str) -> dict[str, Any]:
        domain = f"{canonical_name.lower().replace(' ', '').replace('.', '').replace(',', '')}.{country.lower()}.example"
        return {
            "entity_id": entity_id,
            "source_id": f"source-{entity_id}",
            "source_system": self.rng.choice(self.source_systems),
            "legal_name": canonical_name,
            "normalized_name": canonical_name.lower().replace(".", "").replace("-", " "),
            "country": country,
            "state": self.rng.choice(["CA", "MA", "TX", "ON", "WA", "M1", "NY", "NW"]),
            "city": city,
            "registered_address": self._variant_address("Main Street", city, country),
            "website": f"https://{domain}",
            "registration_number": f"REG-{self.rng.randint(100000, 999999)}",
            "tax_identifier": f"TAX-{self.rng.randint(100000, 999999)}",
            "lei": f"LEI-{self.rng.randint(10000000000000000, 99999999999999999)}",
            "parent_entity_id": None,
            "entity_status": "active",
            "golden_entity_id": entity_id,
            "duplicate_label": True,
        }

    def generate(self) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        records: list[dict[str, Any]] = []
        pairs: list[dict[str, Any]] = []
        total_pairs = max(1, int(self.config.num_records * self.config.duplicates_ratio))

        for idx in range(self.config.num_records):
            country = self.rng.choice(self.countries)
            city = self.rng.choice(self.cities[country])
            base_name = f"{self.rng.choice(self.base_names)} {self.rng.choice(['Group', 'Capital', 'Holdings', 'Partners', 'Services'])}"
            canonical_name = f"{base_name} {self._random_suffix()}"
            entity_id = f"entity-{idx:06d}"
            primary_record = self._build_entity(entity_id, canonical_name, country, city)
            records.append(primary_record)

        # Create duplicate records by creating variant copies tied to the same golden entity.
        duplicates_created = 0
        while duplicates_created < total_pairs:
            source_idx = self.rng.randrange(len(records))
            row = records[source_idx]
            entity_id = row["entity_id"]
            country = row["country"]
            city = row["city"]
            legal_name = row["legal_name"]
            variant_name = self._variant_name(legal_name)
            duplicate = self._build_entity(f"{entity_id}-dup-{duplicates_created}", variant_name, country, city)
            duplicate["source_id"] = f"source-{duplicate['entity_id']}"
            duplicate["source_system"] = self.rng.choice(self.source_systems)
            duplicate["website"] = self._variant_website(row["website"])
            duplicate["registered_address"] = self._variant_address("Oak Avenue", city, country)
            duplicate["registration_number"] = None if self.rng.random() < 0.25 else row["registration_number"]
            duplicate["tax_identifier"] = None if self.rng.random() < 0.15 else row["tax_identifier"]
            duplicate["lei"] = None if self.rng.random() < 0.10 else row["lei"]
            duplicate["golden_entity_id"] = entity_id
            duplicate["duplicate_label"] = True
            records.append(duplicate)
            pairs.append({
                "left_entity_id": entity_id,
                "right_entity_id": duplicate["entity_id"],
                "label": "match",
                "reason": "duplicate company record",
            })
            duplicates_created += 1

        # Create non-matching pairs with distinct groups.
        total_non_matches = max(200, min(800, self.config.num_records // 10))
        for _ in range(total_non_matches):
            left = self.rng.choice(records)
            right = self.rng.choice(records)
            if left["entity_id"] == right["entity_id"]:
                continue
            if left["golden_entity_id"] == right["golden_entity_id"]:
                continue
            pairs.append({
                "left_entity_id": left["entity_id"],
                "right_entity_id": right["entity_id"],
                "label": "non_match",
                "reason": "different legal entities",
            })

        # Ensure at least some false-negative and false-positive edge cases exist.
        for i in range(25):
            candidate_a = self.rng.choice(records)
            candidate_b = self.rng.choice(records)
            if candidate_a["golden_entity_id"] != candidate_b["golden_entity_id"]:
                pairs.append({
                    "left_entity_id": candidate_a["entity_id"],
                    "right_entity_id": candidate_b["entity_id"],
                    "label": "non_match",
                    "reason": "conflicting identifier edge case",
                })

        return records, pairs

    def save(self, output_dir: Optional[str] = None) -> dict[str, Path]:
        target_dir = Path(output_dir or self.config.output_dir)
        target_dir.mkdir(parents=True, exist_ok=True)
        records, pairs = self.generate()
        companies_path = target_dir / "synthetic_companies.jsonl"
        pairs_path = target_dir / "synthetic_pairs.jsonl"
        summary_path = target_dir / "synthetic_summary.json"

        with companies_path.open("w", encoding="utf-8") as handle:
            for record in records:
                handle.write(json.dumps(record, sort_keys=True) + "\n")

        with pairs_path.open("w", encoding="utf-8") as handle:
            for pair in pairs:
                handle.write(json.dumps(pair, sort_keys=True) + "\n")

        summary = {
            "num_records": len(records),
            "num_pairs": len(pairs),
            "seed": self.config.seed,
            "duplicates_ratio": self.config.duplicates_ratio,
        }
        with summary_path.open("w", encoding="utf-8") as handle:
            json.dump(summary, handle, indent=2, sort_keys=True)

        return {"companies": companies_path, "pairs": pairs_path, "summary": summary_path}
