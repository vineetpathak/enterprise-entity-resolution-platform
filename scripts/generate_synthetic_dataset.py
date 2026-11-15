from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.data.synthetic_dataset import SyntheticCompanyDataset, SyntheticDatasetConfig


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic company dataset for entity resolution exercises.")
    parser.add_argument("--records", type=int, default=5000, help="Number of source company records to generate.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for deterministic generation.")
    parser.add_argument("--duplicates-ratio", type=float, default=0.18, help="Fraction of generated records that will be duplicates.")
    parser.add_argument("--output-dir", type=str, default="data/synthetic", help="Directory where the dataset files are saved.")
    args = parser.parse_args()

    generator = SyntheticCompanyDataset(
        SyntheticDatasetConfig(
            num_records=args.records,
            seed=args.seed,
            duplicates_ratio=args.duplicates_ratio,
            output_dir=args.output_dir,
        )
    )
    paths = generator.save(args.output_dir)
    print(json.dumps({key: str(path) for key, path in paths.items()}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
