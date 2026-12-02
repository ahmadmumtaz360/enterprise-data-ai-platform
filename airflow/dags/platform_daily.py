"""Airflow 3 DAG; invokes a fixed, authenticated local pipeline operation."""

import json
import os
from datetime import datetime, timedelta
from urllib.request import Request, urlopen

from airflow.sdk import dag, task


@dag(
    schedule="0 14 * * *",
    start_date=datetime(2026, 1, 1),
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=1)},
    tags=["medallion", "demo"],
)
def platform_daily():
    @task
    def ingest_and_publish():
        request = Request(
            "http://api:8000/internal/pipelines/demo",
            method="POST",
            headers={"Authorization": "Bearer " + os.environ["API_KEY"]},
        )
        with urlopen(request, timeout=180) as response:  # noqa: S310
            return json.loads(response.read())

    ingest_and_publish()


platform_daily()
