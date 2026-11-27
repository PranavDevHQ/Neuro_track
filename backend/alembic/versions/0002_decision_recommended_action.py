"""Add recommended_action to decisions

Revision ID: 0002_decision_recommended_action
Revises: 0001_initial
Create Date: 2026-11-27
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0002_decision_recommended_action"
down_revision: Union[str, None] = "0001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "decisions",
        sa.Column(
            "recommended_action",
            sa.String(length=64),
            nullable=False,
            server_default="Approve Optimizer",
        ),
    )


def downgrade() -> None:
    op.drop_column("decisions", "recommended_action")
