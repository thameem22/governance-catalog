"""initial domain catalog schema

Revision ID: 0001
Revises:
Create Date: 2026-04-11
"""
from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

JsonType = sa.JSON().with_variant(postgresql.JSONB(), "postgresql")


def upgrade() -> None:
    op.create_table(
        "domain",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("slug", sa.String(128), nullable=False),
        sa.Column("name", sa.String(256), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("owner_sub", sa.String(128), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_domain_slug", "domain", ["slug"], unique=True)
    op.create_index("ix_domain_owner_sub", "domain", ["owner_sub"])

    op.create_table(
        "domain_member",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("domain_id", sa.String(64), sa.ForeignKey("domain.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_sub", sa.String(128), nullable=False),
        sa.Column("role", sa.String(32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("domain_id", "user_sub", name="uq_domain_member"),
    )
    op.create_index("ix_domain_member_domain_id", "domain_member", ["domain_id"])
    op.create_index("ix_domain_member_user_sub", "domain_member", ["user_sub"])

    op.create_table(
        "data_product",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("domain_id", sa.String(64), sa.ForeignKey("domain.id", ondelete="CASCADE"), nullable=False),
        sa.Column("slug", sa.String(128), nullable=False),
        sa.Column("name", sa.String(256), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("owner_sub", sa.String(128), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_data_product_domain_id", "data_product", ["domain_id"])
    op.create_index("ix_data_product_slug", "data_product", ["slug"])
    op.create_index("ix_data_product_owner_sub", "data_product", ["owner_sub"])

    op.create_table(
        "reference_product",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("domain_id", sa.String(64), sa.ForeignKey("domain.id", ondelete="CASCADE"), nullable=False),
        sa.Column("slug", sa.String(128), nullable=False),
        sa.Column("name", sa.String(256), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("owner_sub", sa.String(128), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_reference_product_domain_id", "reference_product", ["domain_id"])
    op.create_index("ix_reference_product_slug", "reference_product", ["slug"])
    op.create_index("ix_reference_product_owner_sub", "reference_product", ["owner_sub"])

    op.create_table(
        "data_asset",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("domain_id", sa.String(64), sa.ForeignKey("domain.id", ondelete="CASCADE"), nullable=False),
        sa.Column("slug", sa.String(128), nullable=False),
        sa.Column("name", sa.String(256), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("asset_type", sa.String(64), nullable=False),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("owner_sub", sa.String(128), nullable=False),
        sa.Column("connection_meta", JsonType, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_data_asset_domain_id", "data_asset", ["domain_id"])
    op.create_index("ix_data_asset_slug", "data_asset", ["slug"])
    op.create_index("ix_data_asset_asset_type", "data_asset", ["asset_type"])
    op.create_index("ix_data_asset_owner_sub", "data_asset", ["owner_sub"])

    op.create_table(
        "dataset",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("domain_id", sa.String(64), sa.ForeignKey("domain.id", ondelete="CASCADE"), nullable=False),
        sa.Column("data_product_id", sa.String(64), sa.ForeignKey("data_product.id", ondelete="CASCADE"), nullable=True),
        sa.Column("reference_product_id", sa.String(64), sa.ForeignKey("reference_product.id", ondelete="CASCADE"), nullable=True),
        sa.Column("slug", sa.String(128), nullable=False),
        sa.Column("title", sa.String(512), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("is_private", sa.Boolean(), nullable=False),
        sa.Column("owner_sub", sa.String(128), nullable=False),
        sa.Column("license_id", sa.String(64), nullable=True),
        sa.Column("theme", sa.String(128), nullable=True),
        sa.Column("tags", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_dataset_domain_id", "dataset", ["domain_id"])
    op.create_index("ix_dataset_data_product_id", "dataset", ["data_product_id"])
    op.create_index("ix_dataset_reference_product_id", "dataset", ["reference_product_id"])
    op.create_index("ix_dataset_slug", "dataset", ["slug"])
    op.create_index("ix_dataset_owner_sub", "dataset", ["owner_sub"])

    op.create_table(
        "data_product_component",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("data_product_id", sa.String(64), sa.ForeignKey("data_product.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(256), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("component_role", sa.String(64), nullable=False),
        sa.Column("dataset_id", sa.String(64), sa.ForeignKey("dataset.id", ondelete="SET NULL"), nullable=True),
        sa.Column("data_asset_id", sa.String(64), sa.ForeignKey("data_asset.id", ondelete="SET NULL"), nullable=True),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_data_product_component_data_product_id", "data_product_component", ["data_product_id"])
    op.create_index("ix_data_product_component_dataset_id", "data_product_component", ["dataset_id"])
    op.create_index("ix_data_product_component_data_asset_id", "data_product_component", ["data_asset_id"])

    op.create_table(
        "logical_physical_mapping",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("domain_id", sa.String(64), sa.ForeignKey("domain.id", ondelete="CASCADE"), nullable=False),
        sa.Column("logical_type", sa.String(64), nullable=False),
        sa.Column("logical_id", sa.String(64), nullable=False),
        sa.Column("logical_path", sa.String(512), nullable=True),
        sa.Column("data_asset_id", sa.String(64), sa.ForeignKey("data_asset.id", ondelete="CASCADE"), nullable=False),
        sa.Column("physical_path", sa.String(1024), nullable=False),
        sa.Column("mapping_notes", sa.Text(), nullable=True),
        sa.Column("created_by", sa.String(128), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint(
            "domain_id",
            "logical_type",
            "logical_id",
            "logical_path",
            "data_asset_id",
            "physical_path",
            name="uq_logical_physical",
        ),
    )
    op.create_index("ix_logical_physical_mapping_domain_id", "logical_physical_mapping", ["domain_id"])
    op.create_index("ix_logical_physical_mapping_logical_type", "logical_physical_mapping", ["logical_type"])
    op.create_index("ix_logical_physical_mapping_logical_id", "logical_physical_mapping", ["logical_id"])
    op.create_index("ix_logical_physical_mapping_data_asset_id", "logical_physical_mapping", ["data_asset_id"])

    op.create_table(
        "dataset_grant",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("dataset_id", sa.String(64), sa.ForeignKey("dataset.id", ondelete="CASCADE"), nullable=False),
        sa.Column("grantee_sub", sa.String(128), nullable=False),
        sa.Column("granted_by", sa.String(128), nullable=False),
        sa.Column("source", sa.String(32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("dataset_id", "grantee_sub", name="uq_dataset_grantee"),
    )
    op.create_index("ix_dataset_grant_dataset_id", "dataset_grant", ["dataset_id"])
    op.create_index("ix_dataset_grant_grantee_sub", "dataset_grant", ["grantee_sub"])

    op.create_table(
        "access_request",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("dataset_id", sa.String(64), sa.ForeignKey("dataset.id", ondelete="CASCADE"), nullable=False),
        sa.Column("requester_sub", sa.String(128), nullable=False),
        sa.Column("owner_sub", sa.String(128), nullable=False),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_access_request_dataset_id", "access_request", ["dataset_id"])
    op.create_index("ix_access_request_requester_sub", "access_request", ["requester_sub"])
    op.create_index("ix_access_request_owner_sub", "access_request", ["owner_sub"])
    op.create_index("ix_access_request_status", "access_request", ["status"])


def downgrade() -> None:
    op.drop_table("access_request")
    op.drop_table("dataset_grant")
    op.drop_table("logical_physical_mapping")
    op.drop_table("data_product_component")
    op.drop_table("dataset")
    op.drop_table("data_asset")
    op.drop_table("reference_product")
    op.drop_table("data_product")
    op.drop_table("domain_member")
    op.drop_table("domain")
