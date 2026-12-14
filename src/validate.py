"""VALIDATE: data quality checks. Raises ValueError if any check fails."""
import logging

import pandas as pd

log = logging.getLogger(__name__)


def validate(tables: dict[str, pd.DataFrame]) -> None:
    fact = tables["fact_sales"]
    problems = []

    if fact.empty:
        problems.append("fact_sales is empty")
    if fact[["order_id", "date_key", "product_key", "customer_key"]].isna().any().any():
        problems.append("null keys found in fact_sales")
    if (fact["sales_amount"] <= 0).any():
        problems.append("non-positive sales_amount found")
    if fact.duplicated(subset=["order_id", "product_key"]).any():
        problems.append("duplicate (order_id, product_key) in fact_sales")

    # Foreign-key integrity: every fact key must exist in its dimension
    checks = [("date_key", "dim_date"), ("product_key", "dim_product"), ("customer_key", "dim_customer")]
    for key, dim in checks:
        missing = set(fact[key]) - set(tables[dim][key])
        if missing:
            problems.append(f"{len(missing)} {key} values missing from {dim}")

    if problems:
        for p in problems:
            log.error("Validation failed: %s", p)
        raise ValueError("Data validation failed: " + "; ".join(problems))
    log.info("All validation checks passed (%d fact rows)", len(fact))
