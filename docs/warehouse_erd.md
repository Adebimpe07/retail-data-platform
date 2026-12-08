# Warehouse ERD (star schema)

Schema: `public_analytics`, built by dbt from the raw copies in `staging`.

```mermaid
erDiagram
    DIM_CUSTOMERS ||--o{ FACT_ORDER_ITEMS : "buys"
    DIM_PRODUCTS  ||--o{ FACT_ORDER_ITEMS : "sold as"
    DIM_DATE      ||--o{ FACT_ORDER_ITEMS : "ordered on"
    DIM_CATEGORIES ||--o{ DIM_PRODUCTS : "groups"
    DIM_CUSTOMERS ||--o{ DIM_ADDRESSES : "has"
    DIM_CUSTOMERS ||--o{ FACT_ORDERS : "places"
    DIM_DATE      ||--o{ FACT_ORDERS : "ordered on"
    FACT_ORDERS   ||--o{ FACT_PAYMENTS : "paid by"

    FACT_ORDER_ITEMS {
        bigint order_item_id PK
        bigint order_id
        text customer_key FK
        text product_key FK
        int date_key FK
        text order_status
        int quantity
        numeric unit_price
        numeric discount_pct
        numeric gross_line_amount
        numeric net_line_amount
    }

    FACT_ORDERS {
        bigint order_id PK
        text customer_key FK
        int date_key FK
        text status
        numeric total_amount
    }

    FACT_PAYMENTS {
        bigint payment_id PK
        bigint order_id FK
        text payment_method
        text payment_status
        numeric amount
    }

    DIM_CUSTOMERS {
        text customer_key PK
        bigint customer_id
        text full_name
        text email
        date signup_date
    }

    DIM_PRODUCTS {
        text product_key PK
        bigint product_id
        text product_name
        text category_name
        numeric unit_price
        numeric cost_price
    }

    DIM_CATEGORIES {
        text category_key PK
        int category_id
        text category_name
    }

    DIM_ADDRESSES {
        text address_key PK
        bigint address_id
        bigint customer_id
        text city
        text state
        text region
    }

    DIM_DATE {
        int date_key PK
        date date_day
        int year
        int month
        text month_name
        boolean is_weekend
    }
```

## Grain

One row in `fact_order_items` = **one product line on one order**.

`fact_orders` (one row per order) and `fact_payments` (one row per payment attempt) are smaller fact tables for questions about whole orders and payments.

## Design decision

Surrogate keys are `MD5(id)` instead of `ROW_NUMBER()`. The same customer or product always gets the same key, so `fact_order_items`, which is incremental and is never fully rebuilt, never points at the wrong dimension row.
