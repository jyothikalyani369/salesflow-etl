from sqlalchemy import create_engine, text

from src.generate_data import generate
from src.pipeline import run


def count(url, table):
    with create_engine(url).connect() as conn:
        return conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()


def test_pipeline_runs_and_is_idempotent(tmp_path):
    raw = generate(rows=500, path=tmp_path / "raw.csv")
    url = f"sqlite:///{tmp_path / 'test.db'}"

    first = run(raw_path=raw, database_url=url)
    rows_after_first = count(url, "fact_sales")
    assert rows_after_first == first["loaded"]["fact_sales"] > 0

    run(raw_path=raw, database_url=url)          # run again
    assert count(url, "fact_sales") == rows_after_first   # no duplicates
