"""EXTRACT: read the raw CSV exactly as it is (everything as text)."""
import logging
from pathlib import Path

import pandas as pd

from src.config import RAW_CSV

log = logging.getLogger(__name__)


def extract(path: Path = RAW_CSV) -> pd.DataFrame:
    if not Path(path).exists():
        raise FileNotFoundError(f"Raw file not found: {path}")
    df = pd.read_csv(path, dtype=str)
    log.info("Extracted %d raw rows from %s", len(df), path)
    return df
