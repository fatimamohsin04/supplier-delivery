WITH eligible_orders AS (
    SELECT order_id FROM lines WHERE cancelled = 0
    GROUP BY order_id HAVING MAX(promised_at) <= :cutoff
), running AS (
    SELECT r.line_id, r.received_at,
           SUM(r.quantity) OVER (PARTITION BY r.line_id ORDER BY r.received_at, r.receipt_id) AS received
    FROM receipts r WHERE r.received_at <= :cutoff
), line_status AS (
    SELECT l.*,
           MIN(CASE WHEN r.received >= l.quantity THEN r.received_at END) AS completed_at,
           COALESCE(MAX(r.received), 0) AS received
    FROM lines l LEFT JOIN running r ON l.line_id = r.line_id
    WHERE l.cancelled = 0 AND l.order_id IN (SELECT order_id FROM eligible_orders)
    GROUP BY l.line_id
), orders AS (
    SELECT order_id, supplier,
           MIN(CASE WHEN completed_at IS NOT NULL AND completed_at <= promised_at THEN 1 ELSE 0 END) AS otif,
           MAX(CASE WHEN completed_at IS NULL THEN 1 ELSE 0 END) AS incomplete,
           SUM(quantity - received) AS outstanding_units
    FROM line_status GROUP BY order_id, supplier
)
SELECT supplier, COUNT(*) AS eligible_orders, SUM(otif) AS otif_orders,
       ROUND(100.0 * SUM(otif) / COUNT(*), 2) AS otif_pct,
       SUM(incomplete) AS incomplete_orders, SUM(outstanding_units) AS outstanding_units
FROM orders GROUP BY supplier ORDER BY supplier;
