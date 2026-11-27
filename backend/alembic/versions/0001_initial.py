"""Initial schema for users, businesses, predictions, allocations, decisions

Revision ID: 0001_initial
Revises:
Create Date: 2026-11-27
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("role", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.create_index("ix_users_id", "users", ["id"], unique=False)

    op.create_table(
        "businesses",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("business_id", sa.String(length=32), nullable=False),
        sa.Column("sector", sa.String(length=64), nullable=False),
        sa.Column("current_ratio", sa.Float(), nullable=False),
        sa.Column("quick_ratio", sa.Float(), nullable=False),
        sa.Column("debt_to_equity", sa.Float(), nullable=False),
        sa.Column("return_on_assets", sa.Float(), nullable=False),
        sa.Column("net_profit_margin", sa.Float(), nullable=False),
        sa.Column("revenue_growth_3m", sa.Float(), nullable=False),
        sa.Column("payment_delay_days", sa.Float(), nullable=False),
        sa.Column("cash_flow_to_debt", sa.Float(), nullable=False),
        sa.Column("interest_coverage_ratio", sa.Float(), nullable=False),
        sa.Column("working_capital_to_assets", sa.Float(), nullable=False),
        sa.Column("requested_capital_lakhs", sa.Float(), nullable=False),
        sa.Column("distress", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_businesses_business_id", "businesses", ["business_id"], unique=True)
    op.create_index("ix_businesses_id", "businesses", ["id"], unique=False)
    op.create_index("ix_businesses_sector", "businesses", ["sector"], unique=False)

    op.create_table(
        "predictions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("business_id", sa.String(length=32), nullable=False),
        sa.Column("risk_score", sa.Float(), nullable=False),
        sa.Column("expected_recovery_prob", sa.Float(), nullable=False),
        sa.Column("expected_value", sa.Float(), nullable=False),
        sa.Column("model_name", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["business_id"], ["businesses.business_id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_predictions_business_id", "predictions", ["business_id"], unique=True)
    op.create_index("ix_predictions_id", "predictions", ["id"], unique=False)
    op.create_index("ix_predictions_risk_score", "predictions", ["risk_score"], unique=False)

    op.create_table(
        "allocations",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("budget_lakhs", sa.Float(), nullable=False),
        sa.Column("n_candidates", sa.Integer(), nullable=False),
        sa.Column("baseline_n_funded", sa.Integer(), nullable=False),
        sa.Column("baseline_spend", sa.Float(), nullable=False),
        sa.Column("baseline_expected_value", sa.Float(), nullable=False),
        sa.Column("baseline_businesses_json", sa.Text(), nullable=False),
        sa.Column("optimizer_n_funded", sa.Integer(), nullable=False),
        sa.Column("optimizer_spend", sa.Float(), nullable=False),
        sa.Column("optimizer_expected_value", sa.Float(), nullable=False),
        sa.Column("optimizer_businesses_json", sa.Text(), nullable=False),
        sa.Column("uplift_pct", sa.Float(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_allocations_id", "allocations", ["id"], unique=False)

    op.create_table(
        "decisions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("allocation_id", sa.Integer(), nullable=False),
        sa.Column("decision", sa.String(length=64), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("decided_by", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["allocation_id"], ["allocations.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_decisions_allocation_id", "decisions", ["allocation_id"], unique=False)
    op.create_index("ix_decisions_id", "decisions", ["id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_decisions_id", table_name="decisions")
    op.drop_index("ix_decisions_allocation_id", table_name="decisions")
    op.drop_table("decisions")

    op.drop_index("ix_allocations_id", table_name="allocations")
    op.drop_table("allocations")

    op.drop_index("ix_predictions_risk_score", table_name="predictions")
    op.drop_index("ix_predictions_id", table_name="predictions")
    op.drop_index("ix_predictions_business_id", table_name="predictions")
    op.drop_table("predictions")

    op.drop_index("ix_businesses_sector", table_name="businesses")
    op.drop_index("ix_businesses_id", table_name="businesses")
    op.drop_index("ix_businesses_business_id", table_name="businesses")
    op.drop_table("businesses")

    op.drop_index("ix_users_id", table_name="users")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
