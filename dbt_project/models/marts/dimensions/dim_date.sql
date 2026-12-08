-- one row per day, from the first order date to the last
WITH days AS (
    SELECT GENERATE_SERIES(
        (SELECT MIN(order_date)::DATE FROM {{ ref('stg_orders') }}),
        (SELECT MAX(order_date)::DATE FROM {{ ref('stg_orders') }}),
        INTERVAL '1 day'
    )::DATE AS date_day
)

SELECT
    CAST(TO_CHAR(date_day, 'YYYYMMDD') AS INT) AS date_key,   -- e.g. 20261207
    date_day,
    EXTRACT(YEAR FROM date_day)::INT AS year,
    EXTRACT(QUARTER FROM date_day)::INT AS quarter,
    EXTRACT(MONTH FROM date_day)::INT AS month,
    TO_CHAR(date_day, 'Month') AS month_name,
    EXTRACT(ISODOW FROM date_day)::INT AS day_of_week,       -- 1 = Monday
    TO_CHAR(date_day, 'Day') AS day_name,
    EXTRACT(ISODOW FROM date_day) IN (6, 7) AS is_weekend
FROM days
