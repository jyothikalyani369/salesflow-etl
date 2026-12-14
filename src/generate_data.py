"""Generate a messy sample sales CSV so the pipeline has something to clean.

Replace data/raw_sales.csv with a real dataset (e.g. Kaggle Superstore) if you like;
you may need to rename columns in transform.py to match.
"""
import random
from pathlib import Path

import numpy as np
import pandas as pd

from src.config import RAW_CSV

REGIONS = ["south", "north", "east", "west"]
CITIES = {"south": ["Hyderabad", "Chennai", "Bangalore"], "north": ["Delhi", "Noida"],
          "east": ["Kolkata", "Bhubaneswar"], "west": ["Mumbai", "Pune"]}
PRODUCTS = [
    (101, "Wireless Mouse", "technology", 650), (102, "Keyboard", "technology", 1200),
    (103, "Office Chair", "furniture", 7800), (104, "Desk Lamp", "furniture", 900),
    (105, "Notebook Pack", "office supplies", 250), (106, "Gel Pens", "office supplies", 120),
    (107, "Monitor 24in", "technology", 9800), (108, "Bookshelf", "furniture", 5400),
]


def generate(rows: int = 5000, path: Path = RAW_CSV, seed: int = 42) -> Path:
    rng = random.Random(seed)
    np.random.seed(seed)
    records = []
    for i in range(rows):
        region = rng.choice(REGIONS)
        pid, pname, cat, price = rng.choice(PRODUCTS)
        cust = rng.randint(1, 300)
        date = pd.Timestamp("2025-01-01") + pd.Timedelta(days=rng.randint(0, 364))
        records.append({
            "order_id": 10000 + i,
            "order_date": date.strftime("%Y-%m-%d"),
            "customer_id": cust,
            "customer_name": f"Customer {cust}",
            "city": rng.choice(CITIES[region]),
            "region": region,
            "product_id": pid,
            "product_name": pname,
            "category": cat,
            "quantity": rng.randint(1, 6),
            "unit_price": price,
        })
    df = pd.DataFrame(records)

    # Inject realistic dirt for the pipeline to fix
    n = len(df)
    df.loc[df.sample(frac=0.02, random_state=1).index, "region"] = None
    df.loc[df.sample(frac=0.02, random_state=2).index, "customer_name"] = "  " + df["customer_name"] + " "
    df.loc[df.sample(frac=0.03, random_state=3).index, "category"] = df["category"].str.upper()
    df.loc[df.sample(frac=0.02, random_state=4).index, "order_date"] = "N/A"
    idx = df.sample(frac=0.03, random_state=5).index
    df.loc[idx, "order_date"] = pd.to_datetime(df.loc[idx, "order_date"], errors="coerce").dt.strftime("%Y/%m/%d")
    df["unit_price"] = df["unit_price"].astype(object)
    df.loc[df.sample(frac=0.03, random_state=6).index, "unit_price"] = "$" + df["unit_price"].astype(str)
    df.loc[df.sample(frac=0.01, random_state=7).index, "quantity"] = -1
    dupes = df.sample(frac=0.03, random_state=8)
    df = pd.concat([df, dupes], ignore_index=True)  # exact duplicate rows

    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    return path


if __name__ == "__main__":
    print(f"Wrote {generate()}")
