SELECT
    order_id,
    customer_id,
    shipping_address_id,
    order_date,

    -- 'Completed' and 'COMPLETE' both mean completed
    CASE
        WHEN LOWER(TRIM(status)) IN ('completed', 'complete') THEN 'completed'
        ELSE LOWER(TRIM(status))
    END AS status,

    -- a negative order total is invalid: set it to NULL
    CASE
        WHEN total_amount < 0 THEN NULL
        ELSE CAST(total_amount AS NUMERIC(14,2))
    END AS total_amount,

    created_at,
    updated_at
FROM {{ source('retail', 'orders') }}
