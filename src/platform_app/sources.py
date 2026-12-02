"""Bounded file/API sources and tuple-cursor PostgreSQL extraction."""

import csv
import json
from pathlib import Path
from urllib.parse import urlparse

import httpx
from sqlalchemy import select, text
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from platform_app.db import cursors
from platform_app.pipeline import ingest

MAX_ROWS = 100_000
MAX_BYTES = 20_000_000


def read_file(path: str) -> list[dict]:
    file = Path(path)
    if file.stat().st_size > MAX_BYTES:
        raise ValueError("file exceeds 20 MB limit")
    with file.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream)) if file.suffix == ".csv" else json.load(stream)
    return validate_batch(rows)


def validate_batch(rows) -> list[dict]:
    if (
        not isinstance(rows, list)
        or len(rows) > MAX_ROWS
        or any(not isinstance(r, dict) for r in rows)
    ):
        raise ValueError("source must return a bounded list of objects")
    return rows


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(min=1, max=4),
    retry=retry_if_exception_type((httpx.TransportError, httpx.HTTPStatusError)),
    reraise=True,
)
def read_api(url: str, allowed_hosts: set[str]) -> list[dict]:
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in allowed_hosts or parsed.username:
        raise ValueError("API URL must use HTTPS and an operator-approved hostname")
    with httpx.stream("GET", url, timeout=20, follow_redirects=False) as response:
        response.raise_for_status()
        payload = bytearray()
        for chunk in response.iter_bytes():
            payload.extend(chunk)
            if len(payload) > MAX_BYTES:
                raise ValueError("API payload exceeds 20 MB limit")
    return validate_batch(json.loads(payload))


def ingest_postgres(engine, source_engine, source="postgres-orders", page_size=1000):
    if source_engine.dialect.name != "postgresql":
        raise ValueError("source must be PostgreSQL")
    with engine.connect() as conn:
        saved = conn.execute(
            select(cursors.c.cursor).where(cursors.c.source == source)
        ).scalar_one_or_none()
    timestamp, order_id = json.loads(saved) if saved else ["1970-01-01T00:00:00+00:00", ""]
    # Static relation and bound values: no user-controlled SQL identifiers.
    with source_engine.connect() as conn:
        rows = (
            conn.execute(
                text("""
            SELECT order_id, customer_id, country, amount, updated_at
            FROM source_orders
            WHERE (updated_at, order_id) > (CAST(:timestamp AS timestamptz), :order_id)
            ORDER BY updated_at, order_id LIMIT :limit
        """),
                {"timestamp": timestamp, "order_id": order_id, "limit": page_size},
            )
            .mappings()
            .all()
        )
    data = [
        {**row, "amount": str(row["amount"]), "updated_at": row["updated_at"].isoformat()}
        for row in rows
    ]
    next_cursor = json.dumps([data[-1]["updated_at"], data[-1]["order_id"]]) if data else saved
    return ingest(engine, data, source, next_cursor)
