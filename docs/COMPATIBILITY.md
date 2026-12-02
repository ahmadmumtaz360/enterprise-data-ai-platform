# Dependencies and compatibility

The initial lockfile was resolved against the package registry on 2026-12-02. It pins transitive versions and hashes; `uv sync --frozen` must not change it. Core testing targets Python 3.12. Optional integrations have separate extras and require their own runtime checks; successful dependency resolution is not proof that every integration runs.

| Component | Selection | Official reference |
|---|---|---|
| Delta/Spark | Delta 4.0.x with PySpark 4.0.x, Java 17 | https://docs.delta.io/releases/ |
| Delta local writer | Locked deltalake Python package | https://delta-io.github.io/delta-rs/usage/writing/ |
| Airflow | Standalone Docker development profile, 3.4.0 | https://airflow.apache.org/docs/apache-airflow/stable/howto/docker-compose/index.html |
| dbt/PostgreSQL | Locked dbt-postgres 1.x adapter | https://docs.getdbt.com/docs/local/connect-data-platform/postgres-setup |
| OpenAI generation | Responses API, explicit model required | https://developers.openai.com/api/reference/resources/responses/methods/create |
| Coding agent | Official Codex action, disabled | https://learn.chatgpt.com/docs/github-action |
| Python reproducibility | uv lockfile, uv 0.13.12 | https://docs.astral.sh/uv/concepts/projects/sync/ |

Container tags are explicit compatibility candidates; pin image digests after successful pulls/runtime validation. Automated dependency upgrades should arrive as reviewable PRs with integration checks. Do not select versions solely because they are newest.
