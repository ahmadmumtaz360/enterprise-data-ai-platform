import pytest

from platform_app.db import engine_for


@pytest.fixture
def engine(tmp_path):
    db = engine_for(f"sqlite:///{tmp_path / 'test.db'}")
    yield db
    db.dispose()


@pytest.fixture
def order():
    return {
        "order_id": "O1",
        "customer_id": "C1",
        "country": "pk",
        "amount": "10.25",
        "updated_at": "2026-01-01T12:00:00Z",
    }
