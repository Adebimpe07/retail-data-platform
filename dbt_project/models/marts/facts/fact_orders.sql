SELECT
    order_id,
    customer_id,
    shipping_address_id,
    order_date,
    status,
    total_amount,
    created_at,
    updated_at
FROM {{ ref('stg_orders') }}
