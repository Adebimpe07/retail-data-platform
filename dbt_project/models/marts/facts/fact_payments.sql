SELECT
    p.payment_id,
    p.order_id,
    MD5(CAST(o.customer_id AS TEXT)) AS customer_key,
    CAST(TO_CHAR(o.order_date, 'YYYYMMDD') AS INT) AS date_key,
    o.customer_id,
    o.order_date,
    p.payment_method,
    p.payment_status,
    p.amount,
    p.transaction_ref,
    p.paid_at,
    p.created_at,
    p.updated_at
FROM {{ ref('stg_payments') }} p
LEFT JOIN {{ ref('stg_orders') }} o
    ON p.order_id = o.order_id
