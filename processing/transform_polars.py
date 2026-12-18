from pathlib import Path
import polars as pl

RAW_DIR = Path("data_raw")
PROCESSED_DIR = Path("data_processed")
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

RECOVERY_PENALTY_MINS = 15
DEEP_FLOW_THRESHOLD_MINS = 90


def compute_flow_metrics():
    ide_df = pl.read_ndjson(RAW_DIR / "ide_events.jsonl").with_columns([
        pl.col("start_time").str.to_datetime(time_zone="UTC"),
        pl.col("end_time").str.to_datetime(time_zone="UTC"),
    ])

    slack_df = pl.read_ndjson(RAW_DIR / "slack_events.jsonl").with_columns([
        pl.col("timestamp").str.to_datetime(time_zone="UTC"),
    ])

    slack_by_dev: dict[str, list[dict]] = {}
    for row in slack_df.iter_rows(named=True):
        slack_by_dev.setdefault(row["developer_id"], []).append({
            "timestamp": row["timestamp"],
            "event_type": row["event_type"],
        })

    results = []
    for session in ide_df.iter_rows(named=True):
        dev_id = session["developer_id"]
        start = session["start_time"]
        end = session["end_time"]
        duration = float(session["duration_minutes"])

        dev_alerts = [
            a for a in slack_by_dev.get(dev_id, [])
            if start <= a["timestamp"] <= end
        ]
        dev_alerts.sort(key=lambda x: x["timestamp"])

        breakpoints = [start] + [a["timestamp"] for a in dev_alerts] + [end]
        gaps_mins = [
            (breakpoints[i + 1] - breakpoints[i]).total_seconds() / 60.0
            for i in range(len(breakpoints) - 1)
        ]

        longest_block = max(gaps_mins) if gaps_mins else duration
        num_interruptions = len(dev_alerts)
        ci_interruptions = sum(1 for a in dev_alerts if a["event_type"] == "ci_cd_alert")

        tax_mins = min(duration, num_interruptions * RECOVERY_PENALTY_MINS)
        cognitive_loss_pct = round((tax_mins / duration) * 100.0, 2) if duration > 0 else 0.0

        results.append({
            "event_id": session["event_id"],
            "developer_id": dev_id,
            "team": session["team"],
            "repo": session["repo"],
            "language": session["language"],
            "session_date": start.date().isoformat(),
            "start_hour": start.hour,
            "duration_minutes": int(duration),
            "interruptions_count": num_interruptions,
            "ci_cd_interruptions": ci_interruptions,
            "longest_uninterrupted_mins": round(longest_block, 1),
            "is_deep_flow": 1 if longest_block >= DEEP_FLOW_THRESHOLD_MINS else 0,
            "context_switching_tax_mins": round(tax_mins, 1),
            "cognitive_loss_pct": cognitive_loss_pct,
        })

    metrics_df = pl.DataFrame(results)
    out_path = PROCESSED_DIR / "flow_state_metrics.parquet"
    metrics_df.write_parquet(out_path)
    metrics_df.write_csv(PROCESSED_DIR / "flow_state_metrics.csv")

    print(f"Processed {metrics_df.height} IDE sessions -> {out_path}")
    print("\n--- Team Summary ---")
    summary = (
        metrics_df.group_by("team")
        .agg([
            pl.len().alias("sessions"),
            pl.col("duration_minutes").sum().alias("total_coding_mins"),
            pl.col("interruptions_count").sum().alias("total_interruptions"),
            pl.col("cognitive_loss_pct").mean().round(1).alias("avg_cognitive_loss_pct"),
            (pl.col("is_deep_flow").mean() * 100).round(1).alias("deep_flow_pct"),
        ])
        .sort("avg_cognitive_loss_pct", descending=True)
    )
    print(summary)


if __name__ == "__main__":
    compute_flow_metrics()
