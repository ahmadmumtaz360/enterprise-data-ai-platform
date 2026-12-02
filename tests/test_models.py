import pytest

from platform_app import models


def test_model_requires_pinned_trusted_version(monkeypatch):
    monkeypatch.setenv("MLFLOW_MODEL_URI", "https://untrusted.example/model")
    with pytest.raises(ValueError):
        models.predict(1.0, False)


def test_prediction_uses_fixed_feature_order(monkeypatch):
    class Model:
        def predict(self, rows):
            assert rows == [[-1.0, 0.0]]
            return [1]

    monkeypatch.setenv("MLFLOW_MODEL_URI", "models:/synthetic-quality-classifier/1")
    monkeypatch.setattr(models, "load_model", lambda uri: Model())
    assert models.predict(-1.0, False)["quality_issue"] is True
