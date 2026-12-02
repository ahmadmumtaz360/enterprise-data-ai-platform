"""Deterministic business rules; money is represented in integer USD cents."""

import re
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation


def normalize(row: dict) -> tuple[dict, list[tuple[str, str]]]:
    clean = {}
    errors = []
    for field in ("order_id", "customer_id"):
        value = str(row.get(field) or "").strip()
        if not value or len(value) > 100:
            errors.append((f"invalid_{field}", f"{field} must contain 1 to 100 characters"))
        clean[field] = value
    country = str(row.get("country") or "").strip().upper()
    if not re.fullmatch(r"[A-Z]{2}", country):
        errors.append(("invalid_country", "country must be a two-letter code"))
    clean["country"] = country
    try:
        amount = Decimal(str(row.get("amount")))
        if not amount.is_finite() or amount < 0 or amount > Decimal("1000000000"):
            raise ValueError
        if amount != amount.quantize(Decimal("0.01")):
            raise ValueError
        clean["amount_cents"] = int(amount * 100)
    except (InvalidOperation, ValueError, TypeError):
        errors.append(
            ("invalid_amount", "amount must be finite USD, nonnegative, with at most two decimals")
        )
    try:
        timestamp = datetime.fromisoformat(str(row.get("updated_at")).replace("Z", "+00:00"))
        if timestamp.tzinfo is None:
            raise ValueError
        clean["updated_at"] = timestamp.astimezone(UTC).isoformat(timespec="microseconds")
    except (ValueError, TypeError):
        errors.append(("invalid_timestamp", "updated_at must be an ISO timestamp with timezone"))
    return clean, errors
