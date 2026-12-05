SELECT
    payment_id,
    order_id,
    payment_method,
    payment_status,
    CAST(amount AS NUMERIC(14,2)) AS amount,
    transaction_ref,
    paid_at,
    created_at,
    updated_at
FROM {{ source('retail', 'payments') }}
