from app.entities.schemas import CompanyRecord


class IngestionService:
    @staticmethod
    def normalize_company_record(record: CompanyRecord) -> CompanyRecord:
        record.normalized_name = (record.legal_name or "").strip().lower()
        return record
