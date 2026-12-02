import json

from deltalake import DeltaTable

from platform_app.lake import export_delta
from platform_app.pipeline import ingest


def test_delta_empty_and_populated_snapshots(engine, order, tmp_path):
    root = tmp_path / "lake"
    empty = export_delta(engine, str(root))
    assert DeltaTable(str(root / empty["tables"]["silver"])).to_pyarrow_table().num_rows == 0
    ingest(engine, [order], "test")
    full = export_delta(engine, str(root))
    assert json.loads((root / "manifest.json").read_text()) == full
    assert full["snapshot_id"] != empty["snapshot_id"]
    table = DeltaTable(str(root / full["tables"]["gold"])).to_pyarrow_table()
    assert table.to_pylist()[0]["revenue_cents"] == 1025


def test_failed_export_preserves_manifest(engine, order, tmp_path, monkeypatch):
    import pytest

    from platform_app import lake

    root = tmp_path / "lake"
    ingest(engine, [order], "test")
    previous = export_delta(engine, str(root))

    def fail(*args, **kwargs):
        raise OSError("simulated storage failure")

    monkeypatch.setattr(lake, "write_deltalake", fail)
    with pytest.raises(OSError):
        export_delta(engine, str(root))
    assert json.loads((root / "manifest.json").read_text()) == previous
