"""Versioned Delta snapshots; atomic manifest makes cross-table reads consistent."""

import json
import os
import uuid
from pathlib import Path

import pyarrow as pa
from deltalake import write_deltalake
from sqlalchemy import select

from platform_app.db import bronze, gold, silver

SCHEMAS = {
    "bronze": pa.schema(
        [(c, pa.string()) for c in ["event_key", "source", "payload", "ingested_at"]]
    ),
    "silver": pa.schema(
        [
            ("order_id", pa.string()),
            ("customer_id", pa.string()),
            ("country", pa.string()),
            ("amount_cents", pa.int64()),
            ("updated_at", pa.string()),
            ("event_key", pa.string()),
        ]
    ),
    "gold": pa.schema(
        [("country", pa.string()), ("orders", pa.int64()), ("revenue_cents", pa.int64())]
    ),
}


def export_delta(engine, root: str) -> dict:
    root_path = Path(root).resolve()
    snapshot = str(uuid.uuid4())
    manifest = {"snapshot_id": snapshot, "tables": {}}
    with engine.connect() as conn:
        if engine.dialect.name == "postgresql":
            conn = conn.execution_options(isolation_level="REPEATABLE READ")
        with conn.begin():
            if engine.dialect.name == "sqlite":
                # Python sqlite legacy transaction mode does not BEGIN for SELECT.
                conn.exec_driver_sql("BEGIN")
            for name, table in [("bronze", bronze), ("silver", silver), ("gold", gold)]:
                rows = [dict(r) for r in conn.execute(select(table)).mappings()]
                relative = f"snapshots/{snapshot}/{name}"
                write_deltalake(
                    str(root_path / relative), pa.Table.from_pylist(rows, schema=SCHEMAS[name])
                )
                manifest["tables"][name] = relative
    root_path.mkdir(parents=True, exist_ok=True)
    temporary = root_path / f"manifest-{snapshot}.tmp"
    temporary.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    os.replace(temporary, root_path / "manifest.json")
    return manifest
