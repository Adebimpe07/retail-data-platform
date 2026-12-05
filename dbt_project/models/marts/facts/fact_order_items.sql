SELECT
    oi.order_item_id,
    oi.order_id,
    o.customer_id,
    o.shipping_address_id,
    oi.product_id,
    o.order_date,
    o.status AS order_status,
    oi.quantity,
    oi.unit_price,
    oi.discount_pct,
    CAST(oi.quantity * oi.unit_price AS NUMERIC(14,2))
        AS gross_line_amount,
    oi.created_at,
    oi.updated_at
FROM {{ ref('stg_order_items') }} oi
INNER JOIN {{ ref('stg_orders') }} o
    ON oi.order_id = o.order_id
