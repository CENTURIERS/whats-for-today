import os

import pytest
from sqlalchemy import text


@pytest.mark.skipif(
    not os.getenv("DATABASE_URL"),
    reason="Ustaw DATABASE_URL (np. docker compose / CI)",
)
def test_postgres_odpowiada():
    from database import engine

    with engine.connect() as conn:
        assert conn.execute(text("SELECT 1")).scalar() == 1