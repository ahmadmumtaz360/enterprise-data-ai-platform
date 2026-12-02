"""Atomic medallion processing with content deduplication and deterministic replay."""

import hashlib
import json
import logging
import time
import uuid
from datetime import UTC, datetime

from opentelemetry import trace
from sqlalchemy import delete, func, insert, select, update

from platform_app.db import bronze, cursors, gold, issues, runs, silver
from platform_app.quality import normalize

logger = logging.getLogger(__name__)
tracer = trace.get_tracer(__name__)


def ingest(engine, rows: list[dict], source: str, cursor: str | None = None) -> dict:
    if not source or len(source) > 128:
        raise ValueError("source must contain 1 to 128 characters")
    run = dict(
        run_id=str(uuid.uuid4()),
        source=source,
        status="running",
        started_at=datetime.now(UTC).isoformat(),
        duration_seconds=0.0,
        input_rows=len(rows),
        new_events=0,
        rejected_rows=0,
        error_type=None,
    )
    started = time.monotonic()
    with engine.begin() as conn:
        conn.execute(insert(runs).values(**run))
    try:
        with tracer.start_as_current_span("medallion.ingest"), engine.begin() as conn:
            # Serialize writers across PostgreSQL workers; SQLite uses its write transaction.
            if engine.dialect.name == "postgresql":
                from sqlalchemy import text

                conn.execute(text("SELECT pg_advisory_xact_lock(431925)"))
            else:
                conn.execute(
                    update(runs).where(runs.c.run_id == run["run_id"]).values(status="running")
                )
            for row in rows:
                payload = json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False)
                event_key = hashlib.sha256((source + "\n" + payload).encode()).hexdigest()
                if conn.execute(
                    select(bronze.c.event_key).where(bronze.c.event_key == event_key)
                ).first():
                    continue
                conn.execute(
                    insert(bronze).values(
                        event_key=event_key,
                        source=source,
                        payload=payload,
                        ingested_at=run["started_at"],
                    )
                )
                run["new_events"] += 1
                clean, violations = normalize(row)
                if violations:
                    run["rejected_rows"] += 1
                    for rule, detail in violations:
                        conn.execute(
                            insert(issues).values(
                                event_key=event_key,
                                rule=rule,
                                order_id=clean["order_id"][:100],
                                detail=detail,
                            )
                        )
                    continue
                old = (
                    conn.execute(select(silver).where(silver.c.order_id == clean["order_id"]))
                    .mappings()
                    .first()
                )
                # Stable hashes break timestamp ties independently of arrival order.
                if old and (old["updated_at"], old["event_key"]) >= (
                    clean["updated_at"],
                    event_key,
                ):
                    continue
                conn.execute(delete(silver).where(silver.c.order_id == clean["order_id"]))
                conn.execute(insert(silver).values(**clean, event_key=event_key))
            aggregates = (
                conn.execute(
                    select(
                        silver.c.country,
                        func.count().label("orders"),
                        func.sum(silver.c.amount_cents).label("revenue_cents"),
                    ).group_by(silver.c.country)
                )
                .mappings()
                .all()
            )
            conn.execute(delete(gold))
            if aggregates:
                conn.execute(insert(gold), [dict(row) for row in aggregates])
            if cursor is not None:
                conn.execute(delete(cursors).where(cursors.c.source == source))
                conn.execute(insert(cursors).values(source=source, cursor=cursor))
            run.update(status="success", duration_seconds=time.monotonic() - started)
            conn.execute(update(runs).where(runs.c.run_id == run["run_id"]).values(**run))
    except Exception as exc:
        # Persist only error type, never connection strings, payloads, or exception secrets.
        run.update(
            status="failed",
            duration_seconds=time.monotonic() - started,
            new_events=0,
            rejected_rows=0,
            error_type=type(exc).__name__,
        )
        with engine.begin() as conn:
            conn.execute(update(runs).where(runs.c.run_id == run["run_id"]).values(**run))
        logger.error("pipeline_failed run_id=%s error_type=%s", run["run_id"], run["error_type"])
        raise
    logger.info("pipeline_complete run_id=%s new_events=%s", run["run_id"], run["new_events"])
    return run
