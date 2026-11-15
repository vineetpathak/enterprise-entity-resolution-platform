# Architecture

```mermaid
flowchart LR
    A[Source Systems] --> B[Ingestion Service]
    B --> C[Standardization Layer]
    C --> D[Candidate Generation]
    D --> E[Exact / Fuzzy / Probabilistic / Semantic Matchers]
    E --> F[Confidence Scoring]
    F --> G[Human Review Workflow]
    G --> H[Golden Record Store]
    H --> I[Streamlit Dashboard]
    H --> J[FastAPI API]
```

## Design principles

- Separate domain logic from storage mechanisms.
- Standardize records before matching.
- Use blocking to narrow comparisons.
- Maintain review and auditability for human overrides.
- Keep matching strategies modular and testable.
