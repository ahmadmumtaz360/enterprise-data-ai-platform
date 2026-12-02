from platform_app.pipeline import ingest
from platform_app.profiling import profile


def test_profile_nulls_and_bounded_distinct(engine, order):
    ingest(
        engine,
        [
            order,
            {**order, "order_id": "O2", "customer_id": ""},
            {**order, "order_id": "O3", "customer_id": None},
        ],
        "test",
    )
    result = profile(engine, distinct_limit=2)
    assert result["bronze_events"] == 3
    assert result["fields"]["customer_id"]["null_or_blank"] == 2
    assert result["fields"]["order_id"]["distinct_count"] == 2
    assert result["fields"]["order_id"]["distinct_truncated"] is True
    assert result["fields"]["amount"]["distinct_count"] == 1


def test_empty_profile(engine):
    assert profile(engine)["bronze_events"] == 0
