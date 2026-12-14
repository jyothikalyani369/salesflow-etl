import pandas as pd
import pytest

from src.transform import build_star_schema, clean
from src.validate import validate


def make_raw():
    return pd.DataFrame({
        "order_id": ["1", "1", "2", "3", "4"],
        "order_date": ["2025-01-05", "2025-01-05", "2025/02/10", "N/A", "2025-03-01"],
        "customer_id": ["10", "10", "11", "12", "13"],
        "customer_name": ["  alice ", "  alice ", "BOB", "Carl", "Dina"],
        "city": ["Pune", "Pune", "Delhi", "Noida", "Chennai"],
        "region": ["west", "west", None, "north", "south"],
        "product_id": ["101", "101", "102", "103", "104"],
        "product_name": ["Mouse", "Mouse", "Keyboard", "Chair", "Lamp"],
        "category": ["technology", "technology", "TECHNOLOGY", "furniture", "furniture"],
        "quantity": ["2", "2", "1", "1", "-3"],
        "unit_price": ["$500", "$500", "1200", "7800", "900"],
    })


def test_clean_removes_duplicates_and_invalid_rows():
    df, stats = clean(make_raw())
    assert stats["duplicates_removed"] == 1      # the repeated order 1
    assert stats["invalid_rows_removed"] == 2    # bad date + negative quantity
    assert len(df) == 2


def test_clean_fixes_types_and_text():
    df, _ = clean(make_raw())
    assert df["unit_price"].tolist() == [500.0, 1200.0]       # "$" removed
    assert df["customer_name"].tolist() == ["Alice", "Bob"]   # trimmed, title case
    assert df.loc[1, "region"] == "Unknown"                   # missing region filled
    assert df["sales_amount"].tolist() == [1000.0, 1200.0]


def test_star_schema_is_consistent():
    df, _ = clean(make_raw())
    tables = build_star_schema(df)
    assert set(tables) == {"dim_date", "dim_product", "dim_customer", "fact_sales"}
    validate(tables)  # should not raise


def test_validate_catches_missing_dimension_key():
    df, _ = clean(make_raw())
    tables = build_star_schema(df)
    tables["dim_product"] = tables["dim_product"].iloc[:1]  # drop a product
    with pytest.raises(ValueError):
        validate(tables)
