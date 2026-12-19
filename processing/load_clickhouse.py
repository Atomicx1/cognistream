import os
from pathlib import Path
import polars as pl
import clickhouse_connect
from dotenv import load_dotenv

load_dotenv()

DATA_PATH = Path("data_processed/flow_state_metrics.parquet")


def load_to_clickhouse():
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Missing {DATA_PATH}. Run processing/transform_polars.py first.")

    client = clickhouse_connect.get_client(
        host=os.getenv("CLICKHOUSE_HOST", "localhost"),
        port=int(os.getenv("CLICKHOUSE_PORT", "8123")),
        username=os.getenv("CLICKHOUSE_USER", "default"),
        password=os.getenv("CLICKHOUSE_PASSWORD", ""),
    )

    df = pl.read_parquet(DATA_PATH).select([
        "event_id",
        "developer_id",
        "team",
        "repo",
        "session_date",
        "duration_minutes",
        "interruptions_count",
        "longest_uninterrupted_mins",
        "is_deep_flow",
        "context_switching_tax_mins",
        "cognitive_loss_pct",
    ])

    client.insert(
        table="cognistream.flow_state_metrics",
        data=df.rows(),
        column_names=df.columns,
    )
    print(f"Inserted {df.height} rows into cognistream.flow_state_metrics")


if __name__ == "__main__":
    load_to_clickhouse()
