# Setup, operations and deployment

## Credentials and startup

Run `uv sync --frozen`, then `uv run python scripts/init_env.py`. The generator refuses to overwrite an existing `.env`. It also creates the ignored Prometheus bearer-token file. Load `.env` into your process as shown in README. Do not paste credentials into issues or progress reports.

For Compose, `docker compose up -d --build api` starts PostgreSQL and the API. `docker compose --profile jobs run --rm pipeline` loads synthetic CSV data and exports Delta. The API health check is public; data, metrics and assistant endpoints require `Authorization: Bearer <API_KEY>`. Containers bind externally exposed ports to 127.0.0.1.

## Sources and replay

```sh
uv run platformctl ingest-file data/orders.csv --source orders-file
uv run platformctl ingest-api https://approved.example/orders --allow-host approved.example
uv run platformctl export-delta
docker compose --profile jobs run --rm pipeline platformctl ingest-postgres
```

The HTTPS example requires your actual approved source; it is not a live demo endpoint. The PostgreSQL demo source is initialized by `infra/postgres/init.sql`. `SOURCE_DATABASE_URL` is a separate credential in a real deployment and should have read-only access to `source_orders`. One invocation fetches up to 1,000 rows. Repeat until `input_rows` is zero; the tuple checkpoint advances atomically. Keep source names stable for replay deduplication.

If ingestion fails, inspect `/v1/runs`, repair the source/connection and rerun the same command. Do not delete Bronze to recover. If Delta export fails, the prior manifest remains usable; rerun export. Back up the relational database and published snapshot together. No automatic cleanup or destructive recovery is implemented.

## dbt and Spark

`docker compose --profile analytics run --rm dbt` builds and tests the analytics view after ingestion. Outside Docker, install `uv sync --extra dbt`, load PostgreSQL credentials and run `uv run dbt build --project-dir dbt --profiles-dir dbt`.

Spark requires Java 17 and additional memory. Install `uv sync --extra spark`, export a local Delta snapshot, and run `uv run python spark/gold_job.py --lake var/lake`. Do not combine a Spark release with an incompatible Delta connector. See COMPATIBILITY.md and the lockfile.

## Airflow, MLflow and observability

The Airflow profile uses `airflow standalone`, persisted local state, and a mounted DAG. Read its generated administrator credential locally using the Airflow container logs. The DAG calls the authenticated demo operation daily at 14:00 UTC with retries. This data orchestration schedule is separate from the 15:00 UTC coding schedule. Standalone is not an HA production Airflow deployment.

The ML profile starts MLflow on localhost:5000. Install the `ml` extra and run `uv run python ml/train.py`. It logs a synthetic quality classifier, holdout F1, parameters and a registered model version. Only load trusted model artifacts; model deserialization can execute code. The deterministic quality rules remain the serving baseline until a reviewed model is promoted.

After reviewing a registered version, set `MLFLOW_MODEL_URI=models:/synthetic-quality-classifier/1` (using your actual approved version) and restart the API with the `ml` extra installed. POST `{"amount":-1,"missing_customer":false}` to `/v1/models/quality/predict` with bearer authentication. The endpoint rejects unpinned or arbitrary model URIs. The default API image does not include optional ML dependencies; extend it explicitly before model serving. This path has mocked contract tests but no live MLflow acceptance test yet.

The observability profile provides Grafana at localhost:3000, Prometheus at localhost:9090 and an OTLP HTTP receiver at localhost:4318. Grafana's admin password is in `.env`. Set `OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4318` for CLI traces (or `http://otel:4318` inside Compose). Prometheus scrapes with the generated bearer file. Alert rules are included; external notification routing is not configured.

## Kubernetes

Build/publish a tested container SHA, create a namespace and a secret named `platform-secrets` containing `DATABASE_URL` and `API_KEY` through your secret manager, then:

```sh
helm lint helm/platform --set image.tag=YOUR_TESTED_SHA
helm upgrade --install platform helm/platform --namespace platform --create-namespace --set image.tag=YOUR_TESTED_SHA
```

The chart uses a PVC, a non-root user, a read-only root filesystem, resource limits, probes, no service-account token, and a ClusterIP service. Provision PostgreSQL separately. No public ingress, cluster creation or cloud spending is automatic. Use TLS and network policies before exposing the service.

## Azure foundation

Terraform creates a resource group, private-network-only ADLS Gen2 storage account, and budget alerts. It intentionally provisions no AKS, VMs or database instances. The disabled public endpoint requires future private connectivity for data access. Authentication uses Azure CLI/OIDC; no keys belong in tfvars.

Copy `terraform.tfvars.example` to an ignored `.tfvars`, set real values and the first day of the current billing month. Run `terraform init`, `terraform fmt -check`, `terraform validate`, and review `terraform plan`. **Do not apply without explicit spending approval.** Budget alerts do not enforce a spending cap. Storage has `prevent_destroy`; removal requires a reviewed recovery and retention plan. Configure encrypted remote state with locking before team use.

## GitHub identity and contribution attribution

The initial implementation is authored by OpenAI Codex; daily agent commits use github-actions[bot]. The owner's global Git identity was not changed. For personally authored changes, confirm that the configured email is connected to the intended GitHub account. Contributions on a development branch generally count after reaching the default branch; do not rewrite attribution or create activity-only commits. See [GitHub's contribution guidance](https://docs.github.com/en/account-and-profile/how-tos/contribution-settings/troubleshooting-missing-contributions).

During setup, GitHub CLI calls authenticated using the existing Windows Git Credential Manager credential through a process-scoped GH_TOKEN. The CLI saved-login flow requested a read:org scope absent from that credential; no broader scope was granted and no token was persisted in this project. To use ordinary gh commands later, complete `gh auth login` yourself or use your organization's approved credential flow. Git pushes already use Windows Git Credential Manager.
