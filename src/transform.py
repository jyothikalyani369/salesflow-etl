"""TRANSFORM: clean the raw data and build the star-schema tables."""
import logging

import pandas as pd

log = logging.getLogger(__name__)

TEXT_COLS = ["customer_name", "city", "region", "product_name", "category"]


def clean(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Return (clean_df, stats). Stats say how many rows each step removed."""
    df = raw.copy()
    stats = {"raw_rows": len(df)}

    # 1. Trim whitespace and standardise text case
    for col in TEXT_COLS:
        df[col] = df[col].astype("string").str.strip()
    for col in ["customer_name", "city", "region", "category"]:
        df[col] = df[col].str.title()   # product names keep their original case
    df["region"] = df["region"].fillna("Unknown")

    # 2. Fix data types (bad values become NaN instead of crashing)
    df["order_date"] = pd.to_datetime(df["order_date"], format="mixed", errors="coerce")
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["unit_price"] = pd.to_numeric(
        df["unit_price"].astype("string").str.replace("$", "", regex=False), errors="coerce"
    )
    for col in ["order_id", "customer_id", "product_id"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # 3. Remove exact duplicates
    before = len(df)
    df = df.drop_duplicates()
    stats["duplicates_removed"] = before - len(df)

    # 4. Reject rows that cannot be trusted
    before = len(df)
    valid = (
        df[["order_id", "customer_id", "product_id", "order_date", "quantity", "unit_price"]]
        .notna().all(axis=1)
        & (df["quantity"] > 0)
        & (df["unit_price"] > 0)
    )
    df = df[valid].copy()
    stats["invalid_rows_removed"] = before - len(df)

    # 5. Keep one row per (order, product)
    before = len(df)
    df = df.drop_duplicates(subset=["order_id", "product_id"], keep="first")
    stats["key_duplicates_removed"] = before - len(df)

    for col in ["order_id", "customer_id", "product_id", "quantity"]:
        df[col] = df[col].astype("int64")

    df["sales_amount"] = (df["quantity"] * df["unit_price"]).round(2)
    stats["clean_rows"] = len(df)
    log.info("Cleaning stats: %s", stats)
    return df.reset_index(drop=True), stats


def build_star_schema(clean_df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Split the clean data into one fact table and three dimension tables."""
    dim_date = (
        clean_df[["order_date"]].drop_duplicates().rename(columns={"order_date": "full_date"})
    )
    dim_date["date_key"] = dim_date["full_date"].dt.strftime("%Y%m%d").astype(int)
    dim_date["day"] = dim_date["full_date"].dt.day
    dim_date["month"] = dim_date["full_date"].dt.month
    dim_date["month_name"] = dim_date["full_date"].dt.month_name()
    dim_date["quarter"] = dim_date["full_date"].dt.quarter
    dim_date["year"] = dim_date["full_date"].dt.year
    dim_date["full_date"] = dim_date["full_date"].dt.date
    dim_date = dim_date[["date_key", "full_date", "day", "month", "month_name", "quarter", "year"]]

    dim_product = (
        clean_df[["product_id", "product_name", "category"]]
        .drop_duplicates(subset="product_id", keep="last")
        .rename(columns={"product_id": "product_key"})
    )
    dim_customer = (
        clean_df[["customer_id", "customer_name", "city", "region"]]
        .drop_duplicates(subset="customer_id", keep="last")
        .rename(columns={"customer_id": "customer_key"})
    )
    fact = pd.DataFrame({
        "order_id": clean_df["order_id"],
        "date_key": clean_df["order_date"].dt.strftime("%Y%m%d").astype(int),
        "product_key": clean_df["product_id"],
        "customer_key": clean_df["customer_id"],
        "quantity": clean_df["quantity"],
        "sales_amount": clean_df["sales_amount"],
    })
    return {
        "dim_date": dim_date.reset_index(drop=True),
        "dim_product": dim_product.reset_index(drop=True),
        "dim_customer": dim_customer.reset_index(drop=True),
        "fact_sales": fact.reset_index(drop=True),
    }
