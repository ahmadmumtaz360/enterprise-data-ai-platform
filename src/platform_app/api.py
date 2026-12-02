"""Read-only data API, authenticated assistant, metrics and local dashboard."""

import os
import secrets
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel, Field
from sqlalchemy import func, select

from platform_app.db import bronze, engine_for, gold, issues, runs, silver
from platform_app.rag import KnowledgeBase

ROOT = Path(__file__).resolve().parents[2]


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=1000)


class Prediction(BaseModel):
    amount: float = Field(ge=-1_000_000_000, le=1_000_000_000, allow_inf_nan=False)
    missing_customer: bool


def create_app(engine=None, knowledge=None):
    @asynccontextmanager
    async def lifespan(app):
        app.state.engine = engine if engine is not None else engine_for()
        app.state.knowledge = knowledge or KnowledgeBase(
            path=os.getenv("VECTOR_PATH", "./var/vectors"), url=os.getenv("QDRANT_URL")
        )
        app.state.knowledge.index(ROOT / "docs" / "runbooks")
        yield
        if knowledge is None:
            app.state.knowledge.close()
        if engine is None:
            app.state.engine.dispose()

    app = FastAPI(title="Enterprise Data & AI Platform", version="0.1.0", lifespan=lifespan)

    def authorize(authorization: str = Header(default="")):
        expected = os.getenv("API_KEY", "")
        if not expected:
            raise HTTPException(503, "Set API_KEY before accessing platform data")
        if not secrets.compare_digest(authorization, f"Bearer {expected}"):
            raise HTTPException(401, "Invalid API credential")

    @app.get("/health")
    def health():
        with app.state.engine.connect() as conn:
            conn.execute(select(1))
        return {"status": "ok"}

    @app.get("/", include_in_schema=False)
    def dashboard():
        return FileResponse(ROOT / "dashboard" / "index.html")

    @app.get("/v1/summary", dependencies=[Depends(authorize)])
    def summary():
        with app.state.engine.connect() as conn:
            return {
                "bronze_events": conn.scalar(select(func.count()).select_from(bronze)),
                "silver_orders": conn.scalar(select(func.count()).select_from(silver)),
                "quality_issues": conn.scalar(select(func.count()).select_from(issues)),
                "gold": [
                    dict(r) for r in conn.execute(select(gold).order_by(gold.c.country)).mappings()
                ],
            }

    @app.get("/v1/runs", dependencies=[Depends(authorize)])
    def pipeline_runs():
        with app.state.engine.connect() as conn:
            return [
                dict(r)
                for r in conn.execute(
                    select(runs).order_by(runs.c.started_at.desc()).limit(50)
                ).mappings()
            ]

    @app.get("/v1/profile", dependencies=[Depends(authorize)])
    def data_profile():
        from platform_app.profiling import profile

        return profile(app.state.engine)

    @app.get("/v1/issues", dependencies=[Depends(authorize)])
    def quality_issues():
        with app.state.engine.connect() as conn:
            return [
                dict(r)
                for r in conn.execute(
                    select(issues).order_by(issues.c.event_key, issues.c.rule).limit(100)
                ).mappings()
            ]

    @app.post("/v1/models/quality/predict", dependencies=[Depends(authorize)])
    def predict_quality(body: Prediction):
        from platform_app.models import predict

        try:
            return predict(body.amount, body.missing_customer)
        except (ValueError, ImportError):
            raise HTTPException(
                503, "Install the ml extra and configure a trusted model version"
            ) from None
        except Exception:
            raise HTTPException(502, "Model service unavailable") from None

    @app.post("/v1/assistant", dependencies=[Depends(authorize)])
    def assistant(body: Question):
        if os.getenv("LLM_ENABLED", "false").lower() == "true":
            from platform_app.llm import generate

            try:
                return generate(body.question, app.state.knowledge.retrieve(body.question))
            except Exception:
                raise HTTPException(
                    502, "Provider unavailable; no provider detail is exposed"
                ) from None
        return app.state.knowledge.answer(body.question)

    @app.get("/metrics", dependencies=[Depends(authorize)])
    def metrics():
        with app.state.engine.connect() as conn:
            counts = conn.execute(select(runs.c.status, func.count()).group_by(runs.c.status)).all()
            failures = conn.scalar(select(func.count()).select_from(issues))
        lines = ["# TYPE platform_pipeline_runs_total counter"]
        status_counts = dict(counts)
        lines.extend(
            f'platform_pipeline_runs_total{{status="{status}"}} {status_counts.get(status, 0)}'
            for status in ("success", "failed")
        )
        lines.extend(
            ["# TYPE platform_quality_issues gauge", f"platform_quality_issues {failures}"]
        )
        return Response("\n".join(lines) + "\n", media_type="text/plain; version=0.0.4")

    @app.post("/internal/pipelines/demo", dependencies=[Depends(authorize)])
    def demo_pipeline():
        from platform_app.lake import export_delta
        from platform_app.pipeline import ingest
        from platform_app.sources import read_file

        result = ingest(app.state.engine, read_file(str(ROOT / "data/orders.csv")), "orders-file")
        manifest = export_delta(app.state.engine, os.getenv("LAKE_PATH", "./var/lake"))
        return {"run": result, "snapshot": manifest}

    return app


app = create_app()
