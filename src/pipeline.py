"""Run the whole pipeline: extract -> transform -> validate -> load."""
import logging
import sys

from src.config import DATABASE_URL, LOG_FILE, RAW_CSV
from src.extract import extract
from src.generate_data import generate
from src.load import load
from src.transform import build_star_schema, clean
from src.validate import validate

log = logging.getLogger("pipeline")


def setup_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[logging.FileHandler(LOG_FILE), logging.StreamHandler(sys.stdout)],
        force=True,
    )


def run(raw_path=RAW_CSV, database_url: str = DATABASE_URL) -> dict:
    if not raw_path.exists():
        log.info("No raw file found, generating sample data")
        generate(path=raw_path)
    raw = extract(raw_path)
    clean_df, stats = clean(raw)
    tables = build_star_schema(clean_df)
    validate(tables)
    counts = load(tables, database_url)
    return {"cleaning": stats, "loaded": counts}


if __name__ == "__main__":
    setup_logging()
    try:
        summary = run()
        log.info("Pipeline finished successfully: %s", summary)
    except Exception:
        log.exception("Pipeline FAILED")
        sys.exit(1)
