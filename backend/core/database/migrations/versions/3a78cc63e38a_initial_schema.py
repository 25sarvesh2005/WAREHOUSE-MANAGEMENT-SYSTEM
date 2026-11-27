"""initial_schema

Revision ID: 3a78cc63e38a
Revises: 'None'
Create Date: 2026-08-13 15:29:44.080459

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "3a78cc63e38a"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Create foundation identity, catalog, seller policy, and audit tables."""
    op.create_table(
        "users",
        sa.Column("email", sa.String(length=320), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("role", sa.String(length=50), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column("token_version", sa.Integer(), nullable=False),
        sa.Column("last_login_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "id",
            sa.UUID(),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_users")),
    )
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=True)
    op.create_index(op.f("ix_users_role"), "users", ["role"], unique=False)
    op.create_index(op.f("ix_users_status"), "users", ["status"], unique=False)

    op.create_table(
        "sellers",
        sa.Column("code", sa.String(length=50), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("contact_email", sa.String(length=320), nullable=True),
        sa.Column("contact_phone", sa.String(length=50), nullable=True),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "id",
            sa.UUID(),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_sellers")),
    )
    op.create_index(op.f("ix_sellers_code"), "sellers", ["code"], unique=True)
    op.create_index(op.f("ix_sellers_status"), "sellers", ["status"], unique=False)

    op.create_table(
        "warehouses",
        sa.Column("code", sa.String(length=50), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("address_line1", sa.String(length=255), nullable=True),
        sa.Column("city", sa.String(length=100), nullable=True),
        sa.Column("state", sa.String(length=100), nullable=True),
        sa.Column("postal_code", sa.String(length=30), nullable=True),
        sa.Column("timezone", sa.String(length=100), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "id",
            sa.UUID(),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_warehouses")),
    )
    op.create_index(op.f("ix_warehouses_code"), "warehouses", ["code"], unique=True)
    op.create_index(op.f("ix_warehouses_status"), "warehouses", ["status"], unique=False)

    op.create_table(
        "user_seller_assignments",
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("seller_id", sa.UUID(), nullable=False),
        sa.Column("assignment_role", sa.String(length=50), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "id",
            sa.UUID(),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["seller_id"],
            ["sellers.id"],
            name=op.f("fk_user_seller_assignments_seller_id_sellers"),
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_user_seller_assignments_user_id_users"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_user_seller_assignments")),
        sa.UniqueConstraint(
            "user_id",
            "seller_id",
            "assignment_role",
            name="uq_user_seller_role",
        ),
    )
    op.create_index(
        op.f("ix_user_seller_assignments_seller_id"),
        "user_seller_assignments",
        ["seller_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_user_seller_assignments_user_id"),
        "user_seller_assignments",
        ["user_id"],
        unique=False,
    )

    op.create_table(
        "user_warehouse_assignments",
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("warehouse_id", sa.UUID(), nullable=False),
        sa.Column("assignment_role", sa.String(length=50), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "id",
            sa.UUID(),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_user_warehouse_assignments_user_id_users"),
        ),
        sa.ForeignKeyConstraint(
            ["warehouse_id"],
            ["warehouses.id"],
            name=op.f("fk_user_warehouse_assignments_warehouse_id_warehouses"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_user_warehouse_assignments")),
        sa.UniqueConstraint(
            "user_id",
            "warehouse_id",
            "assignment_role",
            name="uq_user_warehouse_role",
        ),
    )
    op.create_index(
        op.f("ix_user_warehouse_assignments_user_id"),
        "user_warehouse_assignments",
        ["user_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_user_warehouse_assignments_warehouse_id"),
        "user_warehouse_assignments",
        ["warehouse_id"],
        unique=False,
    )

    op.create_table(
        "refresh_tokens",
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("token_hash", sa.String(length=255), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "id",
            sa.UUID(),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_refresh_tokens_user_id_users"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_refresh_tokens")),
        sa.UniqueConstraint("token_hash", name=op.f("uq_refresh_tokens_token_hash")),
    )
    op.create_index(
        op.f("ix_refresh_tokens_user_id"),
        "refresh_tokens",
        ["user_id"],
        unique=False,
    )

    op.create_table(
        "warehouse_locations",
        sa.Column("warehouse_id", sa.UUID(), nullable=False),
        sa.Column("code", sa.String(length=100), nullable=False),
        sa.Column("location_type", sa.String(length=50), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "id",
            sa.UUID(),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["warehouse_id"],
            ["warehouses.id"],
            name=op.f("fk_warehouse_locations_warehouse_id_warehouses"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_warehouse_locations")),
        sa.UniqueConstraint("warehouse_id", "code", name="uq_location_warehouse_code"),
    )
    op.create_index(
        op.f("ix_warehouse_locations_code"),
        "warehouse_locations",
        ["code"],
        unique=False,
    )
    op.create_index(
        op.f("ix_warehouse_locations_location_type"),
        "warehouse_locations",
        ["location_type"],
        unique=False,
    )
    op.create_index(
        op.f("ix_warehouse_locations_status"),
        "warehouse_locations",
        ["status"],
        unique=False,
    )
    op.create_index(
        op.f("ix_warehouse_locations_warehouse_id"),
        "warehouse_locations",
        ["warehouse_id"],
        unique=False,
    )

    op.create_table(
        "products",
        sa.Column("seller_id", sa.UUID(), nullable=False),
        sa.Column("sku", sa.String(length=100), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("description", sa.String(length=1000), nullable=True),
        sa.Column("unit_of_measure", sa.String(length=50), nullable=False),
        sa.Column("weight", sa.Numeric(precision=18, scale=4), nullable=True),
        sa.Column("length", sa.Numeric(precision=18, scale=4), nullable=True),
        sa.Column("width", sa.Numeric(precision=18, scale=4), nullable=True),
        sa.Column("height", sa.Numeric(precision=18, scale=4), nullable=True),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "id",
            sa.UUID(),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["seller_id"],
            ["sellers.id"],
            name=op.f("fk_products_seller_id_sellers"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_products")),
        sa.UniqueConstraint("seller_id", "sku", name="uq_product_seller_sku"),
    )
    op.create_index(op.f("ix_products_seller_id"), "products", ["seller_id"], unique=False)
    op.create_index(op.f("ix_products_sku"), "products", ["sku"], unique=False)
    op.create_index(op.f("ix_products_status"), "products", ["status"], unique=False)

    op.create_table(
        "product_identifiers",
        sa.Column("product_id", sa.UUID(), nullable=False),
        sa.Column("identifier_type", sa.String(length=50), nullable=False),
        sa.Column("identifier_value", sa.String(length=200), nullable=False),
        sa.Column("is_primary", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "id",
            sa.UUID(),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["product_id"],
            ["products.id"],
            name=op.f("fk_product_identifiers_product_id_products"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_product_identifiers")),
        sa.UniqueConstraint(
            "identifier_type",
            "identifier_value",
            name="uq_product_identifier_type_value",
        ),
    )
    op.create_index(
        op.f("ix_product_identifiers_identifier_type"),
        "product_identifiers",
        ["identifier_type"],
        unique=False,
    )
    op.create_index(
        op.f("ix_product_identifiers_identifier_value"),
        "product_identifiers",
        ["identifier_value"],
        unique=False,
    )
    op.create_index(
        op.f("ix_product_identifiers_product_id"),
        "product_identifiers",
        ["product_id"],
        unique=False,
    )

    op.create_table(
        "seller_order_policies",
        sa.Column("seller_id", sa.UUID(), nullable=False),
        sa.Column("allow_backorder", sa.Boolean(), nullable=False),
        sa.Column("allow_partial_fulfillment", sa.Boolean(), nullable=False),
        sa.Column("reservation_expiry_minutes", sa.Integer(), nullable=False),
        sa.Column("allocation_strategy", sa.String(length=50), nullable=False),
        sa.Column("cancellation_policy", sa.String(length=500), nullable=True),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "id",
            sa.UUID(),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["seller_id"],
            ["sellers.id"],
            name=op.f("fk_seller_order_policies_seller_id_sellers"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_seller_order_policies")),
    )
    op.create_index(
        op.f("ix_seller_order_policies_seller_id"),
        "seller_order_policies",
        ["seller_id"],
        unique=False,
    )

    op.create_table(
        "audit_events",
        sa.Column("actor_user_id", sa.UUID(), nullable=True),
        sa.Column("action_type", sa.String(length=100), nullable=False),
        sa.Column("source_record_type", sa.String(length=100), nullable=False),
        sa.Column("source_record_id", sa.UUID(), nullable=True),
        sa.Column("reason", sa.String(length=1000), nullable=True),
        sa.Column("metadata_json", sa.JSON(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "id",
            sa.UUID(),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["actor_user_id"],
            ["users.id"],
            name=op.f("fk_audit_events_actor_user_id_users"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_audit_events")),
    )
    op.create_index(
        op.f("ix_audit_events_action_type"),
        "audit_events",
        ["action_type"],
        unique=False,
    )
    op.create_index(
        op.f("ix_audit_events_actor_user_id"),
        "audit_events",
        ["actor_user_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_audit_events_source_record_id"),
        "audit_events",
        ["source_record_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_audit_events_source_record_type"),
        "audit_events",
        ["source_record_type"],
        unique=False,
    )


def downgrade() -> None:
    """Drop foundation tables in reverse dependency order."""
    op.drop_index(op.f("ix_audit_events_source_record_type"), table_name="audit_events")
    op.drop_index(op.f("ix_audit_events_source_record_id"), table_name="audit_events")
    op.drop_index(op.f("ix_audit_events_actor_user_id"), table_name="audit_events")
    op.drop_index(op.f("ix_audit_events_action_type"), table_name="audit_events")
    op.drop_table("audit_events")

    op.drop_index(
        op.f("ix_seller_order_policies_seller_id"),
        table_name="seller_order_policies",
    )
    op.drop_table("seller_order_policies")

    op.drop_index(op.f("ix_product_identifiers_product_id"), table_name="product_identifiers")
    op.drop_index(
        op.f("ix_product_identifiers_identifier_value"),
        table_name="product_identifiers",
    )
    op.drop_index(
        op.f("ix_product_identifiers_identifier_type"),
        table_name="product_identifiers",
    )
    op.drop_table("product_identifiers")

    op.drop_index(op.f("ix_products_status"), table_name="products")
    op.drop_index(op.f("ix_products_sku"), table_name="products")
    op.drop_index(op.f("ix_products_seller_id"), table_name="products")
    op.drop_table("products")

    op.drop_index(op.f("ix_warehouse_locations_warehouse_id"), table_name="warehouse_locations")
    op.drop_index(op.f("ix_warehouse_locations_status"), table_name="warehouse_locations")
    op.drop_index(op.f("ix_warehouse_locations_location_type"), table_name="warehouse_locations")
    op.drop_index(op.f("ix_warehouse_locations_code"), table_name="warehouse_locations")
    op.drop_table("warehouse_locations")

    op.drop_index(op.f("ix_refresh_tokens_user_id"), table_name="refresh_tokens")
    op.drop_table("refresh_tokens")

    op.drop_index(
        op.f("ix_user_warehouse_assignments_warehouse_id"),
        table_name="user_warehouse_assignments",
    )
    op.drop_index(
        op.f("ix_user_warehouse_assignments_user_id"),
        table_name="user_warehouse_assignments",
    )
    op.drop_table("user_warehouse_assignments")

    op.drop_index(
        op.f("ix_user_seller_assignments_user_id"),
        table_name="user_seller_assignments",
    )
    op.drop_index(
        op.f("ix_user_seller_assignments_seller_id"),
        table_name="user_seller_assignments",
    )
    op.drop_table("user_seller_assignments")

    op.drop_index(op.f("ix_warehouses_status"), table_name="warehouses")
    op.drop_index(op.f("ix_warehouses_code"), table_name="warehouses")
    op.drop_table("warehouses")

    op.drop_index(op.f("ix_sellers_status"), table_name="sellers")
    op.drop_index(op.f("ix_sellers_code"), table_name="sellers")
    op.drop_table("sellers")

    op.drop_index(op.f("ix_users_status"), table_name="users")
    op.drop_index(op.f("ix_users_role"), table_name="users")
    op.drop_index(op.f("ix_users_email"), table_name="users")
    op.drop_table("users")
