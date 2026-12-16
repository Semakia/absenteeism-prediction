"""Persist candidate model comparison metrics.

Revision ID: 0003
Revises: 0002
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0003"
down_revision: Union[str, None] = "0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "model_versions",
        sa.Column("selected_model", sa.String(length=100), nullable=True),
    )
    op.add_column(
        "model_versions",
        sa.Column("cv_folds", sa.Integer(), nullable=True),
    )
    op.add_column(
        "model_versions",
        sa.Column("cv_results", sa.JSON(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("model_versions", "cv_results")
    op.drop_column("model_versions", "cv_folds")
    op.drop_column("model_versions", "selected_model")
