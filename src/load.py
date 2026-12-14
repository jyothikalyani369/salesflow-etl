"""LOAD: create the tables and insert data. Safe to re-run (idempotent)."""
import logging

import pandas as pd
from sqlalchemy import (Column, Date, Float, ForeignKey, Integer, MetaData, String,
                        Table, create_engine)

from src.config import DATABASE_URL

log = logging.getLogger(__name__)

metadata = MetaData()

dim_date = Table(
    "dim_date", metadata,
    Column("date_key", Integer, primary_key=True),
    Column("full_date", Date, nullable=False),
    Column("day", Integer), Column("month", Integer), Column("month_name", String(20)),
    Column("quarter", Integer), Column("year", Integer),
)
dim_product = Table(
    "dim_product", metadata,
    Column("product_key", Integer, primary_key=True),
    Column("product_name", String(100)), Column("category", String(50)),
)
dim_customer = Table(
    "dim_customer", metadata,
    Column("customer_key", Integer, primary_key=True),
    Column("customer_name", String(100)), Column("city", String(50)), Column("region", String(50)),
)
fact_sales = Table(
    "fact_sales", metadata,
    Column("order_id", Integer, primary_key=True),
    Column("product_key", Integer, ForeignKey("dim_product.product_key"), primary_key=True),
    Column("date_key", Integer, ForeignKey("dim_date.date_key"), nullable=False),
    Column("customer_key", Integer, ForeignKey("dim_customer.customer_key"), nullable=False),
    Column("quantity", Integer, nullable=False),
    Column("sales_amount", Float, nullable=False),
)

# Order matters: dimensions before facts when inserting, reverse when deleting
LOAD_ORDER = [("dim_date", dim_date), ("dim_product", dim_product),
              ("dim_customer", dim_customer), ("fact_sales", fact_sales)]


def load(tables: dict[str, pd.DataFrame], database_url: str = DATABASE_URL) -> dict[str, int]:
    """Full refresh inside one transaction: delete old rows, insert new rows.

    Running the pipeline twice gives the same result (no duplicates).
    If anything fails, the transaction rolls back and the old data stays.
    """
    engine = create_engine(database_url)
    metadata.create_all(engine)
    counts = {}
    with engine.begin() as conn:
        for _, table in reversed(LOAD_ORDER):
            conn.execute(table.delete())
        for name, table in LOAD_ORDER:
            records = tables[name].to_dict("records")
            if records:
                conn.execute(table.insert(), records)
            counts[name] = len(records)
    log.info("Loaded rows: %s", counts)
    return counts
