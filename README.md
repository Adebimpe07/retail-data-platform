# Online Retail Data Platform

Capstone project: an end-to-end pipeline that copies an online store's database into a data warehouse and turns it into a star schema for reporting.

## Architecture

```
Source DB (Supabase PostgreSQL, schema: shop)      read-only
        |
        |  Python: src/main.py  (full + incremental loads)
        v
Warehouse: staging schema        raw copies of the 7 source tables
        |
        |  dbt (staging models -> marts)
        v
Warehouse: public_analytics      star schema: facts and dimensions
        |
        v
sql/analysis_queries.sql         5 business questions
```

**Tools:** Python, pandas, SQLAlchemy, PostgreSQL, dbt, Git

## Extraction choice: Python

I chose **Python** over Airbyte to keep full control over how incremental loads, retries and logging work, and to get more Python practice.

## Setup

```powershell
git clone https://github.com/Adebimpe07/retail-data-platform.git
cd retail-data-platform
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Fill in `.env` with the source details (from the instructor) and your local warehouse details. `.env` is in `.gitignore` and is never committed.

You also need:
- a local PostgreSQL database for the warehouse (e.g. `retail_dw`)
- a dbt profile named `dbt_project` in `~/.dbt/profiles.yml` pointing at that database

## How to run

```powershell
# 1. Extract and load into the staging schema
python src/main.py

# 2. Build the star schema and run the tests
cd dbt_project
dbt build
```

The first time only, run `dbt build --full-refresh`.

## How the pipeline works

| File | What it does |
|---|---|
| `src/config.py` | Reads `.env`, lists the tables, says which are full loads |
| `src/db.py` | Creates the connections and retries a failed connection 3 times, 5 seconds apart |
| `src/extract.py` | Reads a source table in chunks of 10,000 rows |
| `src/load.py` | Writes to staging and keeps the watermarks |
| `src/logger.py` | Logs to the screen and to `logs/pipeline.log` |
| `src/main.py` | Runs everything in order |

**Full load** (`categories`, `products`, small tables): empty the staging table with `TRUNCATE`, then insert every row.

**Incremental load** (`customers`, `addresses`, `orders`, `order_items`, `payments`):
1. Look up the table's **watermark**, the newest `updated_at` loaded so far, in `etl.watermarks`.
2. Read only source rows where `updated_at >= watermark`.
3. For those rows, **delete the old copy in staging, then insert the new one**. Re-runs therefore never create duplicates.
4. Save the new watermark **in the same transaction**. If the load fails, the watermark doesn't move either.

`TRUNCATE` and `DELETE` are used instead of dropping tables, because the dbt views depend on the staging tables.

### Run records

Every run writes its start, end, rows loaded per table and any error to `logs/pipeline.log`:

```
2026-12-07 16:46:02 | INFO | payments: reading rows changed since 2026-11-23 05:27:23
2026-12-07 16:46:03 | INFO | Incremental load: 10 new/changed records into staging.payments
2026-12-07 16:46:03 | INFO | ===== Pipeline completed successfully =====
```

### When a run fails, and how to recover

Example: a wrong password in `.env`.

1. The connection is tried 3 times and logged as `attempt 1 of 3`, `2 of 3`, `3 of 3`.
2. The run stops with `Pipeline FAILED` and the full error in `logs/pipeline.log`.
3. Nothing is half-loaded: each table loads in one transaction, so staging and the watermark stay as they were.
4. **To recover**, fix the cause and run `python src/main.py` again. It continues from the last saved watermark.

## Data model

Star schema in `public_analytics`, built by dbt:

- **Facts:** `fact_order_items` (incremental), `fact_orders`, `fact_payments`
- **Dimensions:** `dim_customers`, `dim_products`, `dim_categories`, `dim_addresses`, `dim_date`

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
```

Full ERD with columns: [docs/warehouse_erd.md](docs/warehouse_erd.md)

**Grain:** one row in `fact_order_items` = one product line on one order.

**Design decision:** surrogate keys are `MD5(id)`, so the same customer or product always gets the same key, even though the incremental fact table is never fully rebuilt.

## dbt

- **Sources:** the 7 tables in the `staging` schema (`models/staging/sources.yml`)
- **Staging models** (`stg_*`): clean the data, e.g. order status spelled 3 ways, a negative order total, a quantity of -1, messy emails
- **Marts:** the facts and dimensions above
- **Incremental model:** `fact_order_items`, which only processes rows changed since the last run
- **Seed:** `seeds/state_region.csv` maps each state to its region (used in `dim_addresses`)
- **Tests:** 40 tests (`unique`, `not_null`, `relationships`, `accepted_values`)

Lineage graph (from `dbt docs generate`, then `dbt docs serve`):

![dbt lineage graph](docs/Lineage.png)

## SQL analysis

[sql/analysis_queries.sql](sql/analysis_queries.sql) answers:

1. Monthly revenue compared with the previous month
2. Top 5 products by revenue in each category
3. Customer lifetime value and tier (Gold, Silver, Bronze)
4. Payment success rate by payment method
5. New versus returning customers each month

## Data quality

The problems found in the source and how each one is handled: [docs/data_quality.md](docs/data_quality.md)

## Project structure

```
retail-data-platform/
├── README.md
├── .env.example
├── requirements.txt
├── docs/                  ERD, data quality report, lineage screenshot
├── sql/                   analysis queries
├── src/                   Python extract and load
├── dbt_project/           dbt models, seed, tests
└── logs/                  pipeline.log (git-ignored)
```
