# Database design

- `source_records`: raw imported records from source systems.
- `golden_records`: canonical merged records.
- `match_reviews`: manual review decisions and audit trail.

This separation preserves provenance while enabling deterministic matching and merge workflows.
