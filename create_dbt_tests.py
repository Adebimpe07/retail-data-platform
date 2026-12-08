
from pathlib import Path

schema_file = Path("dbt_project/models/marts/schema.yml")

schema_yaml = """
version: 2

models:
  - name: dim_addresses
    columns:
      - name: address_id
        data_tests:
          - unique
          - not_null
      - name: customer_id
        data_tests:
          - relationships:
              arguments:
                to: ref('dim_customers')
                field: customer_id

  - name: dim_categories
    columns:
      - name: category_id
        data_tests:
          - unique
          - not_null

  - name: dim_customers
    columns:
      - name: customer_id
        data_tests:
          - unique
          - not_null

  - name: dim_products
    columns:
      - name: product_id
        data_tests:
          - unique
          - not_null
      - name: category_id
        data_tests:
          - relationships:
              arguments:
                to: ref('dim_categories')
                field: category_id

  - name: fact_orders
    columns:
      - name: order_id
        data_tests:
          - unique
          - not_null
      - name: customer_id
        data_tests:
          - relationships:
              arguments:
                to: ref('dim_customers')
                field: customer_id
      - name: shipping_address_id
        data_tests:
          - relationships:
              arguments:
                to: ref('dim_addresses')
                field: address_id

  - name: fact_order_items
    columns:
      - name: order_item_id
        data_tests:
          - unique
          - not_null
      - name: order_id
        data_tests:
          - not_null
          - relationships:
              arguments:
                to: ref('fact_orders')
                field: order_id
      - name: product_id
        data_tests:
          - relationships:
              arguments:
                to: ref('dim_products')
                field: product_id

  - name: fact_payments
    columns:
      - name: payment_id
        data_tests:
          - unique
          - not_null
      - name: order_id
        data_tests:
          - relationships:
              arguments:
                to: ref('fact_orders')
                field: order_id
"""

schema_file.parent.mkdir(parents=True, exist_ok=True)
schema_file.write_text(schema_yaml.strip() + "\n", encoding="utf-8")

print(f"Created dbt tests: {schema_file}")
