"""Central settings for the pipeline."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_CSV = DATA_DIR / "raw_sales.csv"
LOG_FILE = BASE_DIR / "pipeline.log"

# SQLite by default (zero setup). Set DATABASE_URL to use MySQL.
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'salesflow.db'}")
