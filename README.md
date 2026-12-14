# SalesFlow ETL Pipeline

A small, end-to-end ETL (Extract, Transform, Load) pipeline in Python. It takes a messy
sales CSV, cleans it with Pandas, checks data quality, and loads it into a **star schema**
(one fact table + three dimension tables) in SQLite or MySQL, ready for reporting with SQL.

## Pipeline

```
raw_sales.csv --> extract --> transform (clean + star schema) --> validate --> load (SQL database)
```

| Step | File | What it does |
|---|---|---|
| Extract | `src/extract.py` | Reads the raw CSV as text |
| Transform | `src/transform.py` | Trims text, fixes dates/prices, removes duplicates and invalid rows, builds fact and dimension tables |
| Validate | `src/validate.py` | Checks for null keys, bad amounts, duplicates and broken foreign keys |
| Load | `src/load.py` | Creates tables and loads data in one transaction (re-runs create no duplicates) |
| Orchestrate | `src/pipeline.py`, `run_pipeline.sh` | Runs all steps with logging to `pipeline.log` |

## Star schema

- `fact_sales`: order_id, product_key, date_key, customer_key, quantity, sales_amount
- `dim_date`: date_key, full_date, day, month, month_name, quarter, year
- `dim_product`: product_key, product_name, category
- `dim_customer`: customer_key, customer_name, city, region

## Data quality problems the pipeline handles

Exact duplicate rows, missing regions, extra spaces and inconsistent text case, mixed date
formats (`2025-03-05` and `2025/03/05`), invalid dates (`N/A`), prices with a `$` sign,
and negative quantities. A run prints how many rows each step removed.

## How to run

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
./run_pipeline.sh                  # or: python -m src.pipeline
python -m pytest                   # run the tests
```

The first run generates a sample dataset (`data/raw_sales.csv`) automatically. To use your
own data, replace that file (keep the same column names, or edit `transform.py`).

**Use MySQL instead of SQLite:**
```bash
export DATABASE_URL="mysql+pymysql://user:password@localhost:3306/salesflow"
./run_pipeline.sh
```

## Example reports

`sql/reports.sql` has five queries: sales by month, top products, sales by region,
revenue by category and quarter, and top customers.

## Tests

`pytest` covers the cleaning rules, the star schema, validation failures, and a full
pipeline run that is executed twice to prove it is idempotent.

## Scheduling (optional)

`dags/salesflow_dag.py` is an example Airflow DAG that runs the pipeline daily.
It is provided as a starting point and has not been run in this repo.

## Design choices

- **Idempotent load:** each run deletes and re-inserts inside one transaction, so a re-run
  never duplicates data and a failure rolls back to the previous good data.
- **Validation before load:** bad data stops the pipeline instead of reaching the database.
- **Separate steps:** extract, transform, validate and load are separate modules, so each
  can be tested and changed on its own.

## What I would add next

Incremental loads (only new rows), a real-world dataset, data profiling reports,
and Airflow running in Docker.
