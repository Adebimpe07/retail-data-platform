# Data Quality Report

Problems found in the source data (`shop` schema) and how each one is handled.

| # | Table | Problem | Rows | How it is handled | Where |
|---|---|---|---|---|---|
| 1 | orders | Status written 3 ways: `completed`, `Completed`, `COMPLETE` | 137 | All mapped to `completed`, and every status lowercased | `stg_orders` |
| 2 | orders | Negative order total (-5500) | 1 | Set to NULL so it doesn't lower revenue | `stg_orders` |
| 3 | orders | Order date in the future | 6 | Kept, and listed here as a known issue | — |
| 4 | order_items | Quantity of -1 | 5 | Rows left out. Nothing says they are returns | `stg_order_items` |
| 5 | order_items | `updated_at` in the future | 15 | The pipeline never moves the watermark past the current time, so changes aren't skipped | `src/load.py` |
| 6 | customers | Email with capitals or extra spaces | 18 | `LOWER(TRIM(email))` | `stg_customers` |
| 7 | customers | Email missing | 15 | Kept as NULL | — |
| 8 | customers | The same person under 2 IDs (same email) | 25 | Kept as separate rows, because each ID has its own orders. Known issue | — |
| 9 | customers | Names with wrong capitals or spaces | 10 | `INITCAP(TRIM(...))` | `stg_customers` |
| 10 | customers | Phone missing | 12 | Kept as NULL | — |
| 11 | products | Cost price missing | 5 | Kept as NULL, so the margin can't be calculated for these | — |
| 12 | payments | Transaction reference missing | 85 | Kept as NULL | — |
| 13 | payments | Same transaction reference used twice | 6 | Kept, and listed here as a known issue | — |
| 14 | all | Money stored as floating point after loading | — | Cast to `NUMERIC` | all `stg_*` models |

## How these are checked

`dbt build` runs 40 tests on every build: `unique`, `not_null`, `relationships` and `accepted_values` (order status, payment method, payment status, address type). If a new bad value appears in the source, a test fails.

## Impact on the analysis

Before the fix in row 1, `LOWER(status) = 'completed'` missed the 68 `COMPLETE` orders. After it, completed orders went from 891 to 959, so the revenue and customer numbers in `sql/analysis_queries.sql` are now complete.
