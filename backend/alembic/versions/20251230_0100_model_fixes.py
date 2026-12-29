"""poprawki modelu 0.2 (import, miary, users, indeksy)

Revision ID: 20251230_0100
Revises: 20251229_2200
Create Date: 2025-12-30 01:00:00

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

revision: str = "20251230_0100"
down_revision: Union[str, Sequence[str], None] = "20251229_2200"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _table_names() -> set[str]:
    bind = op.get_bind()
    return set(sa.inspect(bind).get_table_names())


def _column_names(table: str) -> set[str]:
    bind = op.get_bind()
    return {c["name"] for c in sa.inspect(bind).get_columns(table)}


def _unique_names(table: str) -> set[str]:
    bind = op.get_bind()
    return {c["name"] for c in sa.inspect(bind).get_unique_constraints(table)}


def _index_names(table: str) -> set[str]:
    bind = op.get_bind()
    return {i["name"] for i in sa.inspect(bind).get_indexes(table)}


def _create_lower_unique_index(name: str, table: str, column: str) -> None:
    if name in _index_names(table):
        return
    op.create_index(
        name,
        table,
        [sa.text(f"lower({column})")],
        unique=True,
    )


def upgrade() -> None:
    tables = _table_names()

    if "user" in tables and "users" not in tables:
        op.rename_table("user", "users")

    if "recipe" in tables:
        cols = _column_names("recipe")
        if "external_id" not in cols:
            op.add_column("recipe", sa.Column("external_id", sa.String(), nullable=True))
        if "source" not in cols:
            op.add_column("recipe", sa.Column("source", sa.String(), nullable=True))
        if "uq_recipe_source_external_id" not in _unique_names("recipe"):
            op.create_unique_constraint(
                "uq_recipe_source_external_id",
                "recipe",
                ["source", "external_id"],
            )
        op.alter_column("recipe", "estimated_time", existing_type=sa.Integer(), nullable=True)
        op.alter_column("recipe", "portions", existing_type=sa.Integer(), nullable=True)

    if "recipe_ingredient" in tables:
        cols = _column_names("recipe_ingredient")
        if "raw_measure" not in cols:
            op.add_column(
                "recipe_ingredient",
                sa.Column("raw_measure", sa.String(), nullable=True),
            )
        op.alter_column(
            "recipe_ingredient",
            "amount",
            existing_type=sa.Float(),
            nullable=True,
        )
        op.alter_column(
            "recipe_ingredient",
            "unit",
            existing_type=sa.String(),
            nullable=True,
        )

    if "meal_plan" in tables:
        cols = _column_names("meal_plan")
        if "portions" not in cols:
            op.add_column("meal_plan", sa.Column("portions", sa.Integer(), nullable=True))

    if "rating" in tables:
        op.alter_column(
            "rating",
            "recipe_id",
            existing_type=sa.Integer(),
            nullable=False,
        )

    if "users" in tables:
        _create_lower_unique_index("uq_users_email_lower", "users", "email")
        _create_lower_unique_index("uq_users_nickname_lower", "users", "nickname")

    if "ingredient" in tables:
        _create_lower_unique_index("uq_ingredient_name_lower", "ingredient", "name")


def downgrade() -> None:
    tables = _table_names()

    if "ingredient" in tables and "uq_ingredient_name_lower" in _index_names("ingredient"):
        op.drop_index("uq_ingredient_name_lower", table_name="ingredient")

    if "users" in tables:
        if "uq_users_nickname_lower" in _index_names("users"):
            op.drop_index("uq_users_nickname_lower", table_name="users")
        if "uq_users_email_lower" in _index_names("users"):
            op.drop_index("uq_users_email_lower", table_name="users")

    if "meal_plan" in tables and "portions" in _column_names("meal_plan"):
        op.drop_column("meal_plan", "portions")

    if "recipe_ingredient" in tables:
        if "raw_measure" in _column_names("recipe_ingredient"):
            op.drop_column("recipe_ingredient", "raw_measure")

    if "recipe" in tables:
        op.drop_constraint("uq_recipe_source_external_id", "recipe", type_="unique")
        if "external_id" in _column_names("recipe"):
            op.drop_column("recipe", "external_id")
        if "source" in _column_names("recipe"):
            op.drop_column("recipe", "source")

    if "users" in tables and "user" not in tables:
        op.rename_table("users", "user")