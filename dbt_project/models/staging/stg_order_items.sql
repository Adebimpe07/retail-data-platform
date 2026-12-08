SELECT
    order_item_id,
    order_id,
    product_id,
    quantity,
    CAST(unit_price AS NUMERIC(14,2)) AS unit_price,
    CAST(discount_pct AS NUMERIC(5,2)) AS discount_pct,
    created_at,
    updated_at
FROM {{ source('retail', 'order_items') }}
-- a quantity of zero or less is invalid: leave those rows out
WHERE quantity > 0
