FROM ghcr.io/astral-sh/uv:0.13.12 AS uv
FROM python:3.12-slim AS app
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project
COPY src ./src
COPY data ./data
COPY docs/runbooks ./docs/runbooks
COPY dashboard ./dashboard
RUN uv sync --frozen --no-dev && useradd --uid 10001 --create-home platform && mkdir /app/var && chown -R platform:platform /app/var
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/health', timeout=3)"]
CMD ["uvicorn", "platform_app.api:app", "--host", "0.0.0.0", "--port", "8000"]

FROM app AS dbt
USER root
RUN uv sync --frozen --no-dev --extra dbt
COPY dbt ./dbt
RUN chown -R platform:platform /app/dbt
USER 10001:10001
ENTRYPOINT ["dbt"]
CMD ["build", "--project-dir", "dbt", "--profiles-dir", "dbt"]
