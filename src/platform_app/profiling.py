"""Bounded-memory field profiling over immutable Bronze payloads."""

import json

from sqlalchemy import select

from platform_app.db import bronze

FIELDS = ("order_id", "customer_id", "country", "amount", "updated_at")


def profile(engine, distinct_limit=10_000):
    if distinct_limit < 1:
        raise ValueError("distinct_limit must be positive")
    stats = {
        field: {"null_or_blank": 0, "distinct": set(), "distinct_truncated": False}
        for field in FIELDS
    }
    total = 0
    with engine.connect() as conn:
        result = conn.execution_options(stream_results=True).execute(select(bronze.c.payload))
        for payload in result.scalars():
            total += 1
            row = json.loads(payload)
            for field, stat in stats.items():
                value = row.get(field)
                if value is None or isinstance(value, str) and not value.strip():
                    stat["null_or_blank"] += 1
                    continue
                key = json.dumps(value, sort_keys=True)
                if len(stat["distinct"]) < distinct_limit:
                    stat["distinct"].add(key)
                elif key not in stat["distinct"]:
                    stat["distinct_truncated"] = True
    return {
        "bronze_events": total,
        "fields": {
            field: {
                "null_or_blank": stat["null_or_blank"],
                "distinct_count": len(stat["distinct"]),
                "distinct_truncated": stat["distinct_truncated"],
            }
            for field, stat in stats.items()
        },
    }
