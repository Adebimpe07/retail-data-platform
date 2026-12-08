SELECT
    order_id,
    MD5(CAST(customer_id AS TEXT)) AS customer_key,
    CAST(TO_CHAR(order_date, 'YYYYMMDD') AS INT) AS date_key,
    customer_id,
    shipping_address_id,
    order_date,
    status,
    total_amount,
    created_at,
    updated_at
FROM {{ ref('stg_orders') }}
