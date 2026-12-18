from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

default_args = {
    "owner": "cognistream",
    "depends_on_past": False,
    "email_on_failure": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="cognistream_daily_pipeline",
    default_args=default_args,
    description="Daily extraction of GitHub, Slack, and IDE logs into Flow-State metrics",
    schedule="@daily",
    start_date=datetime(2026, 12, 14),
    catchup=False,
    tags=["cognistream", "developer-analytics"],
) as dag:

    extract_events = BashOperator(
        task_id="extract_mock_events",
        bash_command="python data_ingestion/generate_mock_data.py",
    )

    transform_flow_metrics = BashOperator(
        task_id="compute_polars_flow_metrics",
        bash_command="python processing/transform_polars.py",
    )

    extract_events >> transform_flow_metrics
