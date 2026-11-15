# Enterprise Entity Resolution Platform

This project implements a modular platform for identifying duplicate organizations and companies across multiple source systems. It uses exact checks, fuzzy matching, probabilistic scoring, TF-IDF-based similarity, and a review-ready API.

## Features

- Entity normalization for names, websites, identifiers, and addresses
- Candidate generation using blocking strategies
- Exact, fuzzy, and probabilistic matching
- Human review and confidence scoring
- FastAPI service layer with OpenAPI docs
- SQLAlchemy persistence with SQLite by default and PostgreSQL-ready config
- Redis-ready infrastructure for caching and background tasks
- Synthetic data generation and tests

## Quick start

```bash
cd enterprise-entity-resolution
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/generate_synthetic_dataset.py --records 5000 --seed 42 --duplicates-ratio 0.18 --output-dir data/synthetic
python3 scripts/evaluate_matching.py --records data/synthetic/synthetic_companies.jsonl --pairs data/synthetic/synthetic_pairs.jsonl --output data/synthetic/evaluation_report.json
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

The API is available at `http://localhost:8000/docs`.

## Dashboard

```bash
streamlit run dashboard/app.py
```

## Golden record lifecycle

The platform can create, enrich, and merge canonical golden records from one or more source records while preserving source provenance and auditability.

```bash
# create a golden record from existing source records
curl -X POST http://localhost:8000/api/v1/golden-records \
  -H "Content-Type: application/json" \
  -d '{"source_record_ids":[1,2],"preferred_source":"left","reason":"initial_creation"}'

# add another source record
curl -X POST http://localhost:8000/api/v1/golden-records/golden-entity-123/sources \
  -H "Content-Type: application/json" \
  -d '{"source_record_id":3,"reason":"additional_source"}'

# merge two golden records
curl -X POST http://localhost:8000/api/v1/golden-records/merge \
  -H "Content-Type: application/json" \
  -d '{"left_golden_record_id":"golden-entity-123","right_golden_record_id":"golden-entity-456","preferred_source":"left"}'
```

The service keeps the selected value for each field, the source record that supplied it, and the survivorship reason. Merge and revert actions are recorded in the audit trail and can be reversed through the revert endpoint when policy allows it.

## Testing

```bash
. .venv/bin/activate
pytest --cov=app --cov-report=term-missing -q
```

## Docker

```bash
docker compose up --build
```

## Database schema and local setup

The project uses a layered persistence model:

- `source_records` stores each incoming company row and enforces a unique `(source_system, source_id)` key.
- `golden_records` stores the canonical merged company entity and its selected attributes.
- `golden_record_sources` links a golden record to the contributing source records.
- `golden_record_attribute_selections` captures the selected value for each field and the provenance of the choice.
- `merge_audit_entries` records operations, source IDs, previous/new values, timestamps, and reversal metadata.

For local development, use the repository virtual environment and the default SQLite database. PostgreSQL is compatible via environment configuration, but the app is validated against the SQLite-backed setup for local work.

## Data and evaluation notes

- Synthetic company datasets are generated under `data/synthetic/` and are safe for demos and testing.
- The matching pipeline supports exact identifiers, RapidFuzz fuzzy name comparisons, domain matching, address similarity, and thresholded confidence scoring.
- The project defaults to SQLite for local development and can be configured for PostgreSQL-backed persistence via the application settings.
