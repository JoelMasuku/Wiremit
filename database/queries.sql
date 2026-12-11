-- A. Pending for strictly longer than one hour.
SELECT t.id, c.full_name AS customer_name, r.full_name AS recipient_name,
       t.amount, t.created_at
FROM transfers AS t
JOIN customers AS c ON c.id = t.customer_id
JOIN recipients AS r ON r.id = t.recipient_id
WHERE t.status = 'PENDING' AND t.created_at < now() - interval '1 hour'
ORDER BY t.created_at, t.id;

-- B. All transfer amounts and fees in the current UTC calendar month.
WITH month_start AS (
    SELECT date_trunc('month', now() AT TIME ZONE 'UTC') AS utc_start
)
SELECT c.id AS customer_id, c.full_name,
       COALESCE(SUM(t.amount), 0.00) AS total_amount,
       COALESCE(SUM(t.fee), 0.00) AS total_fees
FROM customers AS c
CROSS JOIN month_start AS m
LEFT JOIN transfers AS t ON t.customer_id = c.id
    AND t.created_at >= (m.utc_start AT TIME ZONE 'UTC')
    AND t.created_at < ((m.utc_start + interval '1 month') AT TIME ZONE 'UTC')
GROUP BY c.id, c.full_name
ORDER BY total_amount DESC, c.id;

-- C. Customers with no transfer in any status.
SELECT c.id, c.full_name
FROM customers AS c
WHERE NOT EXISTS (SELECT 1 FROM transfers AS t WHERE t.customer_id = c.id)
ORDER BY c.id;
