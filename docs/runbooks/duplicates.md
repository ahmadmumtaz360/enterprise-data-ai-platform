# Duplicate orders and replay

Exact duplicates within the same source share a SHA-256 event key and enter Bronze once. Silver holds one globally unique order_id. A newer valid updated_at wins. Equal timestamps use the event hash as a deterministic tiebreaker. If different systems reuse order IDs, namespace IDs before ingestion.

Repeated ingestion should add zero new events. Investigate unstable serialization, changing source names, or actual source changes if it does not. Correct inconsistent source timestamps rather than deleting raw events. Historical quality issues remain auditable after source remediation.
