SELECT
    MD5(CAST(p.product_id AS TEXT)) AS product_key,   -- surrogate key
    p.product_id,
    p.category_id,
    c.category_name,
    p.sku,
    p.product_name,
    p.unit_price,
    p.cost_price,
    p.is_active,
    p.created_at,
    p.updated_at
FROM {{ ref('stg_products') }} p
LEFT JOIN {{ ref('stg_categories') }} c
    ON p.category_id = c.category_id
