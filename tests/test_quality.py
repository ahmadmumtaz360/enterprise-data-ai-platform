import pytest

from platform_app.quality import normalize


@pytest.mark.parametrize("amount", ["NaN", "Infinity", "-1", "0.001", "1000000001", None, "abc"])
def test_invalid_amount(order, amount):
    _, errors = normalize({**order, "amount": amount})
    assert "invalid_amount" in dict(errors)


@pytest.mark.parametrize("timestamp", ["2026-01-01", "garbage", None, "2026-01-01T00:00:00"])
def test_timezone_required(order, timestamp):
    _, errors = normalize({**order, "updated_at": timestamp})
    assert "invalid_timestamp" in dict(errors)


def test_money_and_timezone(order):
    result, errors = normalize(
        {**order, "amount": "0.29", "updated_at": "2026-01-01T17:00:00+05:00"}
    )
    assert not errors
    assert result["amount_cents"] == 29
    assert result["country"] == "PK"
    assert result["updated_at"] == "2026-01-01T12:00:00.000000+00:00"
