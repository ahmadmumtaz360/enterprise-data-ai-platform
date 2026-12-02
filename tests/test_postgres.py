import os
from pathlib import Path

import pytest
from sqlalchemy import create_engine, select, text

from platform_app.db import engine_for, gold
from platform_app.sources import ingest_postgres


@pytest.mark.integration
def test_postgres_tuple_cursor():
    url = os.getenv("TEST_POSTGRES_URL")
    if not url:
        pytest.skip("Set TEST_POSTGRES_URL to a disposable test database")
    source = create_engine(url)
    engine = engine_for(url)
    try:
        with source.begin() as conn:
            for statement in Path("infra/postgres/init.sql").read_text().split(";"):
                if statement.strip():
                    conn.execute(text(statement))
        assert ingest_postgres(engine, source, page_size=1)["new_events"] == 1
        assert ingest_postgres(engine, source, page_size=1)["new_events"] == 1
        assert ingest_postgres(engine, source, page_size=1)["new_events"] == 0
        with engine.connect() as conn:
            assert sum(conn.execute(select(gold.c.revenue_cents)).scalars()) == 4000
    finally:
        engine.dispose()
        source.dispose()
