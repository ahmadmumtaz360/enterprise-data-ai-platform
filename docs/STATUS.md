# Project status

Updated: 2026-12-02 (Asia/Karachi).

- Implemented: synthetic CSV/JSON ingestion; bounded allowlisted HTTPS connector; PostgreSQL tuple-cursor connector; transactional Bronze/Silver/Gold; issue ledger; replay/deduplication; integer USD cents; Delta snapshot export; authenticated FastAPI; local dashboard; Qdrant runbook assistant; optional OpenAI adapter disabled by default.
- Included integrations: Spark Gold job; dbt models/tests; Airflow DAG; MLflow training/registration; Docker profiles; Prometheus/Grafana/OpenTelemetry; Azure Terraform foundation; Helm deployment; CI and manual container publishing.
- Initial local checks: 36 tests passed, one PostgreSQL test skipped, 75% measured coverage. Bandit and YAML/JSON/schedule checks passed. Final validation is recorded in the dated progress report.
- Docker, PostgreSQL, Java/Spark, Terraform, Helm and optional service runtimes were not available on the initial PATH; do not infer runtime validation from their configuration files.
- GitHub publication and branch protection: public repository created; initial push and remote checks pending.
- Daily coding: disabled by owner preference; no paid agent execution authorized or performed.
- Next engineering task: T002, ISO country-code membership validation.
