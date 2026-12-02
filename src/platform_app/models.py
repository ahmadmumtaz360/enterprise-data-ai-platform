"""Serve only an explicitly selected, trusted MLflow model version."""

import os
import re
from functools import lru_cache


@lru_cache(maxsize=1)
def load_model(uri):
    import mlflow
    import mlflow.sklearn

    mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000"))
    return mlflow.sklearn.load_model(uri)


def predict(amount: float, missing_customer: bool):
    uri = os.getenv("MLFLOW_MODEL_URI", "")
    if not re.fullmatch(r"models:/synthetic-quality-classifier/[1-9][0-9]*", uri):
        raise ValueError("Set a trusted, pinned synthetic-quality-classifier model version")
    model = load_model(uri)
    prediction = int(model.predict([[amount, float(missing_customer)]])[0])
    return {"quality_issue": bool(prediction), "model_uri": uri, "dataset": "synthetic-rule-demo"}
