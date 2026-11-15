from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.evaluation.evaluator import generate_evaluation_report


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate the matching engine against the synthetic labeled dataset.")
    parser.add_argument("--records", type=str, default="data/synthetic/synthetic_companies.jsonl", help="Synthetic company records JSONL path.")
    parser.add_argument("--pairs", type=str, default="data/synthetic/synthetic_pairs.jsonl", help="Synthetic labeled pairs JSONL path.")
    parser.add_argument("--output", type=str, default="data/synthetic/evaluation_report.json", help="Where to save the evaluation report.")
    args = parser.parse_args()

    report = generate_evaluation_report(args.records, args.pairs, args.output)
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
