"""OPTIONAL Airflow DAG (daily). NOT tested in this repo.

Only claim Airflow on your resume after you have run this in your own Airflow
(e.g. in Docker) and seen the DAG succeed. Set PROJECT_DIR to this repo's path.
"""
from datetime import datetime

from airflow import DAG
from airflow.operators.bash import BashOperator

PROJECT_DIR = "/opt/airflow/salesflow-etl"   # change to where you mount this repo

with DAG(
    dag_id="salesflow_etl_daily",
    start_date=datetime(2026, 1, 1),
    schedule="@daily",
    catchup=False,
    tags=["etl", "salesflow"],
) as dag:
    run_pipeline = BashOperator(
        task_id="run_pipeline",
        bash_command=f"cd {PROJECT_DIR} && ./run_pipeline.sh",
    )
