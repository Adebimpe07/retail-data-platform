SELECT
    order_item_id,
    order_id,
    product_id,
    quantity,
    CAST(unit_price AS NUMERIC(14,2)) AS unit_price,
    discount_pct,
    created_at,
    updated_at
FROM {{ source('retail', 'order_items') }}
