"""Portable relational control plane. SQLite locally, PostgreSQL in Compose."""

import os
from pathlib import Path

from sqlalchemy import (
    BigInteger,
    Column,
    Float,
    Integer,
    MetaData,
    String,
    Table,
    Text,
    create_engine,
)

metadata = MetaData()
bronze = Table(
    "bronze_events",
    metadata,
    Column("event_key", String(64), primary_key=True),
    Column("source", String(128), nullable=False),
    Column("payload", Text, nullable=False),
    Column("ingested_at", String(40), nullable=False),
)
silver = Table(
    "silver_orders",
    metadata,
    Column("order_id", String(100), primary_key=True),
    Column("customer_id", String(100), nullable=False),
    Column("country", String(2), nullable=False),
    Column("amount_cents", BigInteger, nullable=False),
    Column("updated_at", String(40), nullable=False),
    Column("event_key", String(64), nullable=False),
)
gold = Table(
    "gold_country_revenue",
    metadata,
    Column("country", String(2), primary_key=True),
    Column("orders", Integer, nullable=False),
    Column("revenue_cents", BigInteger, nullable=False),
)
issues = Table(
    "quality_issues",
    metadata,
    Column("event_key", String(64), primary_key=True),
    Column("rule", String(80), primary_key=True),
    Column("order_id", String(100)),
    Column("detail", Text, nullable=False),
)
runs = Table(
    "pipeline_runs",
    metadata,
    Column("run_id", String(36), primary_key=True),
    Column("source", String(128), nullable=False),
    Column("status", String(20), nullable=False),
    Column("started_at", String(40), nullable=False),
    Column("duration_seconds", Float, nullable=False),
    Column("input_rows", Integer, nullable=False),
    Column("new_events", Integer, nullable=False),
    Column("rejected_rows", Integer, nullable=False),
    Column("error_type", String(100)),
)
cursors = Table(
    "source_cursors",
    metadata,
    Column("source", String(128), primary_key=True),
    Column("cursor", Text, nullable=False),
)


def engine_for(url: str | None = None):
    url = url or os.getenv("DATABASE_URL", "sqlite:///./var/platform.db")
    if url.startswith("sqlite:///") and ":memory:" not in url:
        Path(url.removeprefix("sqlite:///")).parent.mkdir(parents=True, exist_ok=True)
    kwargs = (
        {"connect_args": {"check_same_thread": False, "timeout": 30}}
        if url.startswith("sqlite")
        else {}
    )
    engine = create_engine(url, pool_pre_ping=True, **kwargs)
    metadata.create_all(engine)
    return engine
