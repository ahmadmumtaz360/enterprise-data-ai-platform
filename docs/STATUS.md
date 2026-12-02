# Project status

Updated: 2026-12-02 (Asia/Karachi).

- Implemented: synthetic CSV/JSON ingestion; bounded allowlisted HTTPS connector; PostgreSQL tuple-cursor connector; transactional Bronze/Silver/Gold; issue ledger; replay/deduplication; integer USD cents; Delta snapshot export; authenticated FastAPI; local dashboard; Qdrant runbook assistant; optional OpenAI adapter disabled by default.
- Included integrations: Spark Gold job; dbt models/tests; Airflow DAG; MLflow training/registration; Docker profiles; Prometheus/Grafana/OpenTelemetry; Azure Terraform foundation; Helm deployment; CI and manual container publishing.
- Local checks: 36 tests passed, one PostgreSQL test skipped, 75% measured coverage. Ruff, Bandit, dependency auditing and YAML/JSON/schedule checks passed. The audit found no known vulnerabilities in the locked runtime dependencies at check time.
- GitHub [CI for the initial main commit](https://github.com/ahmadmumtaz360/enterprise-data-ai-platform/actions/runs/46863579048) passed: unit/security checks, PostgreSQL tuple-cursor integration, dbt build/tests, container build, ingestion and HTTP health check.
- GitHub publication: public repository and initial commit `08653b9ab1180bb3832b5631c0fe1038eaf4d214` verified. Main requires one approving review plus test/postgres/container checks, including for administrators. Auto-merge and force pushes are disabled.
- Daily coding: disabled by owner preference. The [dispatched gate test](https://github.com/ahmadmumtaz360/enterprise-data-ai-platform/actions/runs/46867419565) succeeded; generate/validate/publish were skipped. This is not a successful coding-agent acceptance test and autonomous coding is NOT active.
- Live local HTTP checks returned 7 Bronze events, 3 Silver orders, 3 issues, correct Gold totals and an assistant answer citing amounts.md.
- Still unverified at runtime: Spark job, Airflow profile, MLflow training/registry serving, observability profiles, Helm deployment and Azure resources. Provider requests remain disabled; Azure was not deployed.
- Next engineering task: T002, ISO country-code membership validation.
