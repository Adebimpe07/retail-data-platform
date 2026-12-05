SELECT
    order_id,
    customer_id,
    shipping_address_id,
    order_date,
    status,
    CAST(total_amount AS NUMERIC(14,2)) AS total_amount,
    created_at,
    updated_at
FROM {{ source('retail', 'orders') }}
