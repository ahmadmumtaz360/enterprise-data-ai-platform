CREATE TABLE IF NOT EXISTS source_orders (
    order_id text PRIMARY KEY,
    customer_id text NOT NULL,
    country text NOT NULL,
    amount numeric(18, 2) NOT NULL,
    updated_at timestamptz NOT NULL
);
CREATE INDEX IF NOT EXISTS source_orders_cursor ON source_orders(updated_at, order_id);
INSERT INTO source_orders VALUES
 ('PG-001', 'CUST-PG-001', 'PK', 15.25, '2026-11-01T00:00:00Z'),
 ('PG-002', 'CUST-PG-002', 'GB', 24.75, '2026-11-01T00:00:00Z')
ON CONFLICT (order_id) DO NOTHING;
