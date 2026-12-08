-- 1. Monthly revenue compared with previous month

WITH monthly_sales AS (
    SELECT
        DATE_TRUNC('month', order_date)::date AS sales_month,
        COUNT(DISTINCT order_id) AS total_orders,
        SUM(total_amount) AS monthly_revenue
    FROM public_analytics.fact_orders
    WHERE LOWER(status) = 'completed'
    GROUP BY DATE_TRUNC('month', order_date)
),

revenue_comparison AS (
    SELECT
        sales_month,
        total_orders,
        monthly_revenue,
        LAG(monthly_revenue) OVER (
            ORDER BY sales_month
        ) AS previous_month_revenue
    FROM monthly_sales
)

SELECT
    sales_month,
    total_orders,
    monthly_revenue,
    previous_month_revenue,
    monthly_revenue - previous_month_revenue AS revenue_difference,
    ROUND(
        (
            (monthly_revenue - previous_month_revenue)
            / NULLIF(previous_month_revenue, 0)
        ) * 100,
        2
    ) AS percentage_change
FROM revenue_comparison
ORDER BY sales_month;

-- Q1: Revenue grew from 2.3M in February to a peak of 7.5M in October. November and December are partial months in the data, so their drop is not a real decline.

-- 2. Top 5 products by revenue within each category

WITH product_revenue AS (
    SELECT
        p.category_id,
        p.category_name,
        p.product_id,
        p.product_name,
        SUM(oi.gross_line_amount) AS total_revenue
    FROM public_analytics.fact_order_items oi
    JOIN public_analytics.dim_products p
        ON oi.product_id = p.product_id
    WHERE LOWER(oi.order_status) = 'completed'
    GROUP BY
        p.category_id,
        p.category_name,
        p.product_id,
        p.product_name
),

ranked_products AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY category_id
            ORDER BY total_revenue DESC
        ) AS product_rank
    FROM product_revenue
)

SELECT
    category_name,
    product_id,
    product_name,
    total_revenue,
    product_rank
FROM ranked_products
WHERE product_rank <= 5
ORDER BY category_name, product_rank;
-- Q2: Smart Watch (Electronics, 3.5M) is the top product overall; every category's top 5 is listed.


-- 3. Customer lifetime value and customer tiers

WITH customer_lifetime_value AS (
    SELECT
        c.customer_id,
        c.full_name,
        COUNT(DISTINCT o.order_id) AS total_orders,
        SUM(o.total_amount) AS lifetime_value
    FROM public_analytics.dim_customers c
    JOIN public_analytics.fact_orders o
        ON c.customer_id = o.customer_id
    WHERE LOWER(o.status) = 'completed'
    GROUP BY
        c.customer_id,
        c.full_name
),

customer_ranking AS (
    SELECT
        *,
        NTILE(3) OVER (
            ORDER BY lifetime_value DESC
        ) AS customer_group
    FROM customer_lifetime_value
)

SELECT
    customer_id,
    full_name,
    total_orders,
    lifetime_value,
    CASE
        WHEN customer_group = 1 THEN 'Gold'
        WHEN customer_group = 2 THEN 'Silver'
        ELSE 'Bronze'
    END AS customer_tier
FROM customer_ranking
ORDER BY lifetime_value DESC;

-- Q3: Gold customers (top third) have an average lifetime value of 274K, about 5 times Bronze customers (54K).


-- 4. Payment success rate by payment method

SELECT
    payment_method,
    COUNT(*) AS total_transactions,

    COUNT(*) FILTER (
        WHERE LOWER(payment_status) = 'successful'
    ) AS successful_payments,

    COUNT(*) FILTER (
        WHERE LOWER(payment_status) <> 'successful'
    ) AS unsuccessful_payments,

    ROUND(
        COUNT(*) FILTER (
            WHERE LOWER(payment_status) = 'successful'
        ) * 100.0 / NULLIF(COUNT(*), 0),
        2
    ) AS payment_success_rate
FROM public_analytics.fact_payments
GROUP BY payment_method
ORDER BY payment_success_rate DESC;
-- Q4: Success rates are close across methods (75-80%); pay on delivery and bank transfer are highest, card is lowest at 75%.



-- 5. New versus returning customers each month

WITH customer_first_order AS (
    SELECT
        customer_id,
        DATE_TRUNC('month', MIN(order_date))::date AS first_order_month
    FROM public_analytics.fact_orders
    WHERE LOWER(status) = 'completed'
    GROUP BY customer_id
),

monthly_customer_activity AS (
    SELECT DISTINCT
        DATE_TRUNC('month', o.order_date)::date AS sales_month,
        o.customer_id,
        c.first_order_month
    FROM public_analytics.fact_orders o
    JOIN customer_first_order c
        ON o.customer_id = c.customer_id
    WHERE LOWER(o.status) = 'completed'
)

SELECT
    sales_month,

    COUNT(DISTINCT CASE
        WHEN sales_month = first_order_month
        THEN customer_id
    END) AS new_customers,

    COUNT(DISTINCT CASE
        WHEN sales_month > first_order_month
        THEN customer_id
    END) AS returning_customers,

    COUNT(DISTINCT customer_id) AS total_active_customers

FROM monthly_customer_activity
GROUP BY sales_month
ORDER BY sales_month;

-- Q5: From June, returning customers outnumber new ones; in October 73 of 92 active customers were returning.
