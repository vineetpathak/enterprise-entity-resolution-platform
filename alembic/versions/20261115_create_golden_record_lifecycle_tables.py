"""Add golden record lifecycle tables.

Revision ID: 20261115_02
Revises: 20261115_01
Create Date: 2026-11-15 21:45:00.000000
"""

from alembic import op
import sqlalchemy as sa


revision = "20261115_02"
down_revision = "20261115_01"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "golden_record_sources",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("golden_record_id", sa.String(length=64), nullable=False),
        sa.Column("source_record_id", sa.Integer(), nullable=False),
        sa.Column("source_system", sa.String(length=64), nullable=False),
        sa.Column("source_key", sa.String(length=64), nullable=False),
        sa.Column("is_primary", sa.Boolean(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["source_record_id"], ["source_records.id"]),
        sa.UniqueConstraint("golden_record_id", "source_record_id", name="uq_golden_record_source"),
    )
    op.create_index(op.f("ix_golden_record_sources_golden_record_id"), "golden_record_sources", ["golden_record_id"], unique=False)
    op.create_index(op.f("ix_golden_record_sources_id"), "golden_record_sources", ["id"], unique=False)
    op.create_index(op.f("ix_golden_record_sources_source_record_id"), "golden_record_sources", ["source_record_id"], unique=False)

    op.create_table(
        "golden_record_attribute_selections",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("golden_record_id", sa.String(length=64), nullable=False),
        sa.Column("field_name", sa.String(length=64), nullable=False),
        sa.Column("value", sa.Text(), nullable=True),
        sa.Column("source_record_id", sa.Integer(), nullable=True),
        sa.Column("source_system", sa.String(length=64), nullable=True),
        sa.Column("reason", sa.String(length=128), nullable=True),
        sa.Column("selected_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["source_record_id"], ["source_records.id"]),
    )
    op.create_index(op.f("ix_golden_record_attribute_selections_golden_record_id"), "golden_record_attribute_selections", ["golden_record_id"], unique=False)
    op.create_index(op.f("ix_golden_record_attribute_selections_id"), "golden_record_attribute_selections", ["id"], unique=False)
    op.create_index(op.f("ix_golden_record_attribute_selections_source_record_id"), "golden_record_attribute_selections", ["source_record_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_golden_record_attribute_selections_source_record_id"), table_name="golden_record_attribute_selections")
    op.drop_index(op.f("ix_golden_record_attribute_selections_id"), table_name="golden_record_attribute_selections")
    op.drop_index(op.f("ix_golden_record_attribute_selections_golden_record_id"), table_name="golden_record_attribute_selections")
    op.drop_table("golden_record_attribute_selections")

    op.drop_index(op.f("ix_golden_record_sources_source_record_id"), table_name="golden_record_sources")
    op.drop_index(op.f("ix_golden_record_sources_id"), table_name="golden_record_sources")
    op.drop_index(op.f("ix_golden_record_sources_golden_record_id"), table_name="golden_record_sources")
    op.drop_table("golden_record_sources")
