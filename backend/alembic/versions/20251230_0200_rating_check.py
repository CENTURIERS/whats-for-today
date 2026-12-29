"""oceny 1-5: CHECK i NOT NULL na rating

Revision ID: 20251230_0200
Revises: 20251230_0100
Create Date: 2025-12-30 02:00:00

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "20251230_0200"
down_revision: Union[str, Sequence[str], None] = "20251230_0100"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _check_exists(name: str, table: str) -> bool:
    bind = op.get_bind()
    checks = sa.inspect(bind).get_check_constraints(table)
    return name in {c["name"] for c in checks}


def upgrade() -> None:
    if not _check_exists("ck_rating_value", "rating"):
        op.create_check_constraint(
            "ck_rating_value",
            "rating",
            "rating >= 1 AND rating <= 5",
        )
    op.alter_column("rating", "rating", existing_type=sa.Integer(), nullable=False)


def downgrade() -> None:
    op.alter_column("rating", "rating", existing_type=sa.Integer(), nullable=True)
    if _check_exists("ck_rating_value", "rating"):
        op.drop_constraint("ck_rating_value", "rating", type_="check")