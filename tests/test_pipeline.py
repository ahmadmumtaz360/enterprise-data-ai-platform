from sqlalchemy import func, select

from platform_app.db import bronze, cursors, gold, issues, runs, silver
from platform_app.pipeline import ingest
from platform_app.sources import read_file


def test_fixture_and_replay(engine):
    rows = read_file("data/orders.csv")
    first = ingest(engine, rows, "demo")
    second = ingest(engine, rows, "demo")
    assert (first["new_events"], first["rejected_rows"]) == (7, 3)
    assert second["new_events"] == 0
    with engine.connect() as conn:
        assert conn.scalar(select(func.count()).select_from(silver)) == 3
        assert conn.scalar(select(func.sum(gold.c.revenue_cents))) == 26225
        assert conn.scalar(select(func.count()).select_from(issues)) == 3


def test_updates_and_late_events(engine, order):
    ingest(engine, [order], "test")
    ingest(engine, [{**order, "amount": "20", "updated_at": "2026-02-01T00:00:00Z"}], "test")
    ingest(engine, [{**order, "amount": "1"}], "test")
    ingest(engine, [{**order, "amount": "-5", "updated_at": "2026-03-01T00:00:00Z"}], "test")
    with engine.connect() as conn:
        assert conn.scalar(select(silver.c.amount_cents)) == 2000


def test_rollback_does_not_advance_cursor(engine, order):
    import pytest

    with pytest.raises(ValueError):
        ingest(engine, [order, {"amount": float("nan")}], "test", cursor="unsafe")
    with engine.connect() as conn:
        assert conn.scalar(select(func.count()).select_from(bronze)) == 0
        assert conn.scalar(select(func.count()).select_from(cursors)) == 0
        assert conn.scalar(select(runs.c.status)) == "failed"
    assert ingest(engine, [order], "test", cursor="safe")["status"] == "success"


def test_equal_timestamp_is_order_independent(engine, order, tmp_path):
    from platform_app.db import engine_for

    alternative = {**order, "amount": "35"}
    ingest(engine, [order, alternative], "test")
    other = engine_for(f"sqlite:///{tmp_path / 'other.db'}")
    try:
        ingest(other, [alternative, order], "test")
        with engine.connect() as left, other.connect() as right:
            assert left.scalar(select(silver.c.amount_cents)) == right.scalar(
                select(silver.c.amount_cents)
            )
    finally:
        other.dispose()
