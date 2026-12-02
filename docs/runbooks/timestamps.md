# Invalid timestamps and source recovery

updated_at must be an ISO 8601 timestamp with an explicit timezone. The pipeline normalizes timestamps to UTC. Reject ambiguous local times and correct the source timezone before replay.

PostgreSQL ingestion checkpoints the ordered pair (updated_at, order_id) in the same transaction as Bronze, Silver, and Gold. A failed transaction does not advance the cursor. Retry safely after fixing the source or connection. This cursor requires source timestamps to advance monotonically; use periodic full file/API reconciliation for late or backdated changes. Source deletes are not yet captured. Stuck running records after process termination require operator investigation before replay.
