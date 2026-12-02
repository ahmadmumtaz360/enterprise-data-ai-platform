# Architecture and decisions

## ADR-001: local-first control plane

SQLite supports low-cost local development. PostgreSQL is the service deployment target. SQLAlchemy defines the same Bronze, Silver, Gold, run, quality issue and checkpoint relations for both. Schema creation is suitable for this initial version; migrations are a prioritized follow-up before schema evolution in deployment.

An ingestion transaction writes Bronze, applies validation, selects the latest valid Silver version, rebuilds Gold, advances any checkpoint and records success together. A separate initial run record survives rollback; failures retain only the exception type to avoid leaking credentials. PostgreSQL uses a transaction advisory lock to serialize pipeline writes. SQLite takes a write lock before processing.

Exact event hashes include the source name and canonical JSON. Business order IDs are globally unique across sources. A valid record with the latest UTC timestamp wins; hash ordering breaks timestamp ties deterministically. Invalid updates preserve the previous valid order and create a historical issue. This policy favors last-known-valid analytics; it does not imply the upstream record is repaired. There is no source delete propagation yet.

## ADR-002: Delta snapshots with a publication manifest

The relational transaction is the operational source of truth. An explicit export produces immutable Delta tables for Bronze, Silver, and Gold under a snapshot UUID. Only after all three writes succeed is `manifest.json` atomically replaced. Consumers must read the manifest once and use its three paths. A failed export leaves the prior manifest intact; retry is safe and abandoned snapshot folders require later retention cleanup. Local filesystem replacement is assumed; object-store publication needs a separate conditional-write implementation.

Snapshot export is a bounded-memory implementation, not a billion-row claim. Spark reads the published Silver Delta table and writes a separately named Gold Delta result. It does not share transactional control-plane writes. This separation permits a small laptop demo while retaining an actual Spark/Delta path.

## ADR-003: grounded assistance before paid generation

Qdrant local mode stores deterministic, normalized 256-dimensional hashed lexical vectors. These are inexpensive lexical embeddings, not pretrained semantic embeddings. Runbooks have stable chunk IDs and content hashes; unchanged content is not reindexed, and removed chunks are deleted. The local assistant returns retrieved passages and filenames. A retrieval evaluation checks three known runbook questions.

The opt-in OpenAI adapter accepts only a bounded question and runbook evidence. It uses no tools and never receives raw customer rows. Tokens are reported; provider cost is unknown unless pricing is configured. Production rate limiting, spend enforcement and broader adversarial evaluation are unfinished, so paid integration remains disabled. Model training uses synthetic rule labels and a held-out split; any resulting metric describes that synthetic experiment only.

## Boundaries and current limitations

- API bearer authentication is a local/shared-secret baseline. Internet deployment requires TLS, per-user authorization, rate limiting, audit policy and secret rotation.
- The demo trigger can run a fixed synthetic ingestion only. No arbitrary SQL, file paths or URLs are accepted by HTTP endpoints.
- File/API ingestion is capped at 100,000 rows and 20 MB; full Gold aggregation and snapshots favor correctness over scale.
- API source hosts are operator-approved and redirects are rejected. The CLI is trusted; production network policy must additionally prevent private-network/DNS-rebinding destinations.
- PostgreSQL tuple cursors assume monotonically advancing `updated_at` values and unique order IDs. Backdated updates and deletes require reconciliation/CDC.
- Qdrant local storage requires one API worker. The Helm chart deliberately has one replica. Use a remote Qdrant service before scaling horizontally.
- Process termination can leave a run in `running`; stale-run recovery is a backlog task.
- Docker/Helm/Azure resources are development foundations. Production rollout requires environment-specific networking, identity, backup, recovery and load tests.
