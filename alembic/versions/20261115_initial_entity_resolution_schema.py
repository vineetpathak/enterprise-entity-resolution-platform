"""Initial entity resolution schema

Revision ID: 20261115_01
Revises: 
Create Date: 2026-11-15 20:57:00.000000
"""

from alembic import op
import sqlalchemy as sa


revision = "20261115_01"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "source_records",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("entity_id", sa.String(length=64), nullable=False),
        sa.Column("source_id", sa.String(length=64), nullable=False),
        sa.Column("source_system", sa.String(length=64), nullable=False),
        sa.Column("legal_name", sa.String(length=255), nullable=False),
        sa.Column("normalized_name", sa.String(length=255), nullable=False),
        sa.Column("country", sa.String(length=64), nullable=False),
        sa.Column("state", sa.String(length=64), nullable=True),
        sa.Column("city", sa.String(length=64), nullable=True),
        sa.Column("registered_address", sa.String(length=255), nullable=True),
        sa.Column("website", sa.String(length=255), nullable=True),
        sa.Column("registration_number", sa.String(length=64), nullable=True),
        sa.Column("tax_identifier", sa.String(length=64), nullable=True),
        sa.Column("lei", sa.String(length=32), nullable=True),
        sa.Column("parent_entity_id", sa.String(length=64), nullable=True),
        sa.Column("entity_status", sa.String(length=32), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("source_system", "source_id", name="uq_source_record_source"),
    )
    op.create_index(op.f("ix_source_records_entity_id"), "source_records", ["entity_id"], unique=False)
    op.create_index(op.f("ix_source_records_id"), "source_records", ["id"], unique=False)
    op.create_index(op.f("ix_source_records_normalized_name"), "source_records", ["normalized_name"], unique=False)
    op.create_index(op.f("ix_source_records_country"), "source_records", ["country"], unique=False)

    op.create_table(
        "entity_sources",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("entity_id", sa.String(length=64), nullable=False),
        sa.Column("source_record_id", sa.Integer(), nullable=False),
        sa.Column("source_system", sa.String(length=64), nullable=False),
        sa.Column("external_identifier", sa.String(length=128), nullable=True),
        sa.Column("is_primary", sa.Boolean(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["source_record_id"], ["source_records.id"]),
    )
    op.create_index(op.f("ix_entity_sources_entity_id"), "entity_sources", ["entity_id"], unique=False)
    op.create_index(op.f("ix_entity_sources_id"), "entity_sources", ["id"], unique=False)
    op.create_index(op.f("ix_entity_sources_source_record_id"), "entity_sources", ["source_record_id"], unique=False)

    op.create_table(
        "golden_records",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("entity_id", sa.String(length=64), nullable=False),
        sa.Column("legal_name", sa.String(length=255), nullable=False),
        sa.Column("normalized_name", sa.String(length=255), nullable=False),
        sa.Column("country", sa.String(length=64), nullable=False),
        sa.Column("state", sa.String(length=64), nullable=True),
        sa.Column("city", sa.String(length=64), nullable=True),
        sa.Column("registered_address", sa.String(length=255), nullable=True),
        sa.Column("website", sa.String(length=255), nullable=True),
        sa.Column("registration_number", sa.String(length=64), nullable=True),
        sa.Column("tax_identifier", sa.String(length=64), nullable=True),
        sa.Column("lei", sa.String(length=32), nullable=True),
        sa.Column("parent_entity_id", sa.String(length=64), nullable=True),
        sa.Column("entity_status", sa.String(length=32), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("entity_id"),
    )
    op.create_index(op.f("ix_golden_records_entity_id"), "golden_records", ["entity_id"], unique=True)
    op.create_index(op.f("ix_golden_records_id"), "golden_records", ["id"], unique=False)
    op.create_index(op.f("ix_golden_records_normalized_name"), "golden_records", ["normalized_name"], unique=False)
    op.create_index(op.f("ix_golden_records_country"), "golden_records", ["country"], unique=False)

    op.create_table(
        "match_reviews",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("left_entity_id", sa.String(length=64), nullable=False),
        sa.Column("right_entity_id", sa.String(length=64), nullable=False),
        sa.Column("confidence_score", sa.Float(), nullable=True),
        sa.Column("decision", sa.String(length=32), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("reviewed_by", sa.String(length=64), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("is_accepted", sa.Boolean(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_match_reviews_id"), "match_reviews", ["id"], unique=False)

    op.create_table(
        "merge_audit_entries",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("merged_entity_id", sa.String(length=64), nullable=False),
        sa.Column("source_record_ids", sa.Text(), nullable=False),
        sa.Column("decision", sa.String(length=32), nullable=False),
        sa.Column("details", sa.Text(), nullable=True),
        sa.Column("reviewed_by", sa.String(length=64), nullable=True),
        sa.Column("reversible", sa.Boolean(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_merge_audit_entries_id"), "merge_audit_entries", ["id"], unique=False)
    op.create_index(op.f("ix_merge_audit_entries_merged_entity_id"), "merge_audit_entries", ["merged_entity_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_merge_audit_entries_merged_entity_id"), table_name="merge_audit_entries")
    op.drop_index(op.f("ix_merge_audit_entries_id"), table_name="merge_audit_entries")
    op.drop_table("merge_audit_entries")
    op.drop_index(op.f("ix_match_reviews_id"), table_name="match_reviews")
    op.drop_table("match_reviews")
    op.drop_index(op.f("ix_golden_records_country"), table_name="golden_records")
    op.drop_index(op.f("ix_golden_records_normalized_name"), table_name="golden_records")
    op.drop_index(op.f("ix_golden_records_id"), table_name="golden_records")
    op.drop_index(op.f("ix_golden_records_entity_id"), table_name="golden_records")
    op.drop_table("golden_records")
    op.drop_index(op.f("ix_entity_sources_source_record_id"), table_name="entity_sources")
    op.drop_index(op.f("ix_entity_sources_id"), table_name="entity_sources")
    op.drop_index(op.f("ix_entity_sources_entity_id"), table_name="entity_sources")
    op.drop_table("entity_sources")
    op.drop_index(op.f("ix_source_records_country"), table_name="source_records")
    op.drop_index(op.f("ix_source_records_normalized_name"), table_name="source_records")
    op.drop_index(op.f("ix_source_records_id"), table_name="source_records")
    op.drop_index(op.f("ix_source_records_entity_id"), table_name="source_records")
    op.drop_table("source_records")
