{{ config(
    materialized='incremental',
    unique_key='order_item_id'
) }}

-- grain: one row per product line on an order

SELECT
    oi.order_item_id,
    oi.order_id,
    MD5(CAST(o.customer_id AS TEXT)) AS customer_key,
    MD5(CAST(oi.product_id AS TEXT)) AS product_key,
    CAST(TO_CHAR(o.order_date, 'YYYYMMDD') AS INT) AS date_key,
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
    CAST(oi.quantity * oi.unit_price * (1 - oi.discount_pct / 100) AS NUMERIC(14,2))
        AS net_line_amount,
    oi.created_at,
    oi.updated_at,
    -- an order's status can change without its items changing,
    -- so watch both tables for changes
    GREATEST(oi.updated_at, o.updated_at) AS last_changed_at
FROM {{ ref('stg_order_items') }} oi
INNER JOIN {{ ref('stg_orders') }} o
    ON oi.order_id = o.order_id

{% if is_incremental() %}
-- on later runs: only rows that changed since the last run
WHERE GREATEST(oi.updated_at, o.updated_at)
    >= (SELECT MAX(last_changed_at) FROM {{ this }})
{% endif %}
