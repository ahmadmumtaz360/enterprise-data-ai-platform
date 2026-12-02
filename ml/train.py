"""Train/evaluate a synthetic quality classifier and register it in MLflow."""

import os

import mlflow
import mlflow.sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score
from sklearn.model_selection import train_test_split

# Explicitly synthetic examples; labels encode a demonstration rule, not business accuracy.
features = [[float(i - 100), float(i % 7 == 0)] for i in range(400)]
labels = [int(amount < 0 or missing) for amount, missing in features]
train_x, test_x, train_y, test_y = train_test_split(
    features, labels, test_size=0.25, random_state=42, stratify=labels
)
mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000"))
mlflow.set_experiment("synthetic-quality-baseline")
with mlflow.start_run():
    model = RandomForestClassifier(n_estimators=40, max_depth=4, random_state=42)
    model.fit(train_x, train_y)
    mlflow.log_params({"dataset": "synthetic-rule-demo", "seed": 42, "test_size": 0.25})
    mlflow.log_metric("holdout_f1", f1_score(test_y, model.predict(test_x)))
    mlflow.sklearn.log_model(
        model,
        name="quality-classifier",
        input_example=features[:2],
        registered_model_name="synthetic-quality-classifier",
    )
