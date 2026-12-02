# Prioritized engineering backlog

T001, T027 and T069 are complete with recorded evidence; the remaining 72 tasks are unfinished. Pick the first achievable task with satisfied dependencies; one task should fit a reviewed PR. Record completion only with tests/evidence and a dated report. `base` means the existing vertical slice. `review` means a human-driven change to protected automation/dependency paths. Kafka remains last, after core stability.

| ID | Category | Small task and acceptance criterion | Depends on |
|---|---|---|---|
| T001 DONE | Data quality | Add field-level null and distinct counts; test against a fixed fixture | base |
| T002 | Data quality | Validate ISO country membership with a versioned allowlist and tests | base |
| T003 | Data quality | Add maximum future-timestamp tolerance and boundary tests | base |
| T004 | Data quality | Report equal-timestamp conflicting orders as auditable warnings | base |
| T005 | Data quality | Link resolved issue events to their valid replacement event | base |
| T006 | Testing | Add mocked HTTPS success, timeout, redirect and oversize tests | base |
| T007 | Testing | Test concurrent PostgreSQL writers preserve one Silver winner | base |
| T008 | Testing | Test repeated source timestamps across cursor page boundaries | base |
| T009 | Recovery | Detect stale running records with an explicit operator recovery command | base |
| T010 | Recovery | Add snapshot orphan discovery in dry-run mode with no deletion | base |
| T011 | Performance | Batch Bronze existence lookups; benchmark relative to current implementation | base |
| T012 | Performance | Measure Gold rebuild cost on reproducible synthetic sizes | base |
| T013 | Performance | Incrementally refresh only affected Gold countries with equivalence tests | T012 |
| T014 | Architecture | Introduce reviewed schema migration tooling and an empty-database migration | review |
| T015 | Architecture | Add migration for business-key source namespaces and replay tests | T014 |
| T016 | Ingestion | Add bounded JSON Lines ingestion with line-specific validation | base |
| T017 | Ingestion | Add API pagination with maximum page and response limits | T006 |
| T018 | Ingestion | Honor Retry-After for HTTP 429 with a capped retry budget | T006 |
| T019 | Ingestion | Add PostgreSQL lookback reconciliation for backdated updates | T008 |
| T020 | Ingestion | Design and test source deletion tombstones without deleting Bronze | T015 |
| T021 | Security | Add credential rotation runbook and revoked-token API tests | base |
| T022 | Security | Add per-client API request limiting with deterministic tests | review |
| T023 | Security | Restrict outgoing API DNS results against private and reserved networks | T006 |
| T024 | Security | Add request audit IDs without recording keys or payloads | base |
| T025 | Security | Add HTTPS ingress values and trusted-proxy documentation to Helm | base |
| T026 | Security | Add namespace ingress/egress NetworkPolicy templates and render tests | T025 |
| T027 DONE | CI/CD | Pin all GitHub actions to reviewed immutable SHAs | review |
| T028 | CI/CD | Pin tested container image digests and validate architecture availability | review |
| T029 | CI/CD | Add CodeQL scanning and verify first scan artifacts | review |
| T030 | CI/CD | Add container vulnerability scan and an explicit exception policy | review |
| T031 | CI/CD | Publish SBOM and build provenance for reviewed images | T030, review |
| T032 | Testing | Add dbt reconciliation test against operational Gold totals | base |
| T033 | Testing | Add Spark versus SQL Gold parity test in a Java-enabled runner | review |
| T034 | Testing | Load-test read endpoints on seeded data and save measured results | base |
| T035 | Testing | Test failure during each Delta table write preserves the old manifest | base |
| T036 | Monitoring | Record run duration histogram from persisted runs without double counting | base |
| T037 | Monitoring | Add checkpoint age and successful-ingestion freshness metrics | base |
| T038 | Monitoring | Add alert for overdue successful ingestion with a tested rule | T037 |
| T039 | Monitoring | Add Grafana panels for run duration, rejection ratio and freshness | T036, T037 |
| T040 | Monitoring | Add HTTP request traces and trace/run correlation | base |
| T041 | Monitoring | Configure Alertmanager test routing without external notifications | base |
| T042 | Infrastructure | Add Terraform format/validate checks with a locked provider version | review |
| T043 | Infrastructure | Add Azure private endpoint and private DNS as an opt-in module | base |
| T044 | Infrastructure | Add workload identity role assignments scoped to the lake | T043 |
| T045 | Infrastructure | Add encrypted remote-state bootstrap documentation and recovery steps | base |
| T046 | Infrastructure | Add Helm chart render/schema validation in CI | review |
| T047 | Infrastructure | Add backup CronJob example using an existing secret and restore test plan | base |
| T048 | Infrastructure | Add local PostgreSQL backup and disposable restore integration test | base |
| T049 | AI/RAG | Expand retrieval evaluation to 30 labeled remediation questions | base |
| T050 | AI/RAG | Add adversarial runbook and prompt-injection evaluation cases | T049 |
| T051 | AI/RAG | Add configurable local semantic embeddings behind the existing interface | T049, review |
| T052 | AI/RAG | Compare lexical and semantic retrieval using held-out queries | T051 |
| T053 | AI/RAG | Add document version citations and source hashes in assistant responses | base |
| T054 | AI/RAG | Add remote Qdrant configuration and integration tests | base |
| T055 | AI/RAG | Add relevance abstention calibration and unrelated-question evaluation | T049 |
| T056 | AI costs | Add persistent token usage ledger without user prompt contents | base |
| T057 | AI costs | Add configurable model pricing and explicitly versioned cost estimates | T056 |
| T058 | AI costs | Add reservation-based daily spend gate with concurrent-request tests | T057 |
| T059 | MLOps | Add model signature and dataset fingerprint to each MLflow run | base |
| T060 | MLOps | Add reviewed model promotion thresholds with no automatic promotion | T059 |
| T061 | MLOps | Serve a pinned trusted MLflow model version with input validation | T060 |
| T062 | MLOps | Add drift metrics against a persisted training baseline | T059 |
| T063 | Documentation | Add a reproducible analyst walkthrough from raw event to issue remediation | base |
| T064 | Documentation | Add glossary and data contract including currency and timestamp assumptions | base |
| T065 | Documentation | Add measured resource guidance for each optional Compose profile | service runtime |
| T066 | Refactoring | Separate quality rule registry from normalization without changing outputs | base |
| T067 | Refactoring | Extract relational repository interfaces and preserve transaction tests | base |
| T068 | Refactoring | Package runbooks/dashboard as installed resources and test wheel deployment | review |
| T069 DONE | Automation | Test rejection of symlinks, sensitive files and docs-only agent patches | review |
| T070 | Automation | Add no-progress alerting and durable blocked-task reports without fake commits | review |
| T071 | Automation | Configure and test a no-additional-API-cost desktop schedule if supported | authenticated native scheduler |
| T072 | Automation | Run paid daily agent acceptance test only after explicit spending approval | owner approval |
| T073 | Streaming | Add opt-in Kafka order producer with deterministic synthetic events | T007, T008, T048 |
| T074 | Streaming | Add bounded Kafka consumer with durable offsets and replay tests | T073 |
| T075 | Streaming | Compare streaming and batch results with duplicate/out-of-order fixtures | T074 |
