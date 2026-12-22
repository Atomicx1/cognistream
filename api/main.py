from pathlib import Path
import polars as pl
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

DATA_PATH = Path("data_processed/flow_state_metrics.parquet")
GITHUB_PATH = Path("data_raw/github_events.jsonl")

app = FastAPI(title="CogniStream Analytics API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def load_metrics() -> pl.DataFrame:
    if not DATA_PATH.exists():
        raise HTTPException(status_code=404, detail="Processed metrics not found. Run transform_polars.py first.")
    return pl.read_parquet(DATA_PATH)


@app.get("/api/health")
def health_check():
    return {"status": "ok", "service": "CogniStream API"}


@app.get("/api/overview")
def get_overview():
    df = load_metrics()
    total_commits = 0
    if GITHUB_PATH.exists():
        gh_df = pl.read_ndjson(GITHUB_PATH)
        total_commits = gh_df.filter(pl.col("event_type") == "commit").height

    return {
        "total_sessions": df.height,
        "total_coding_hours": round(df["duration_minutes"].sum() / 60.0, 1),
        "total_commits": total_commits,
        "total_interruptions": int(df["interruptions_count"].sum()),
        "ci_cd_interruptions": int(df["ci_cd_interruptions"].sum()),
        "avg_cognitive_loss_pct": round(df["cognitive_loss_pct"].mean(), 1),
        "deep_flow_pct": round(df["is_deep_flow"].mean() * 100.0, 1),
    }


@app.get("/api/teams")
def get_team_summary():
    df = load_metrics()
    summary = (
        df.group_by("team")
        .agg([
            pl.len().alias("sessions"),
            (pl.col("duration_minutes").sum() / 60.0).round(1).alias("coding_hours"),
            pl.col("interruptions_count").sum().alias("total_interruptions"),
            pl.col("ci_cd_interruptions").sum().alias("ci_cd_interruptions"),
            pl.col("context_switching_tax_mins").sum().round(1).alias("tax_mins"),
            pl.col("cognitive_loss_pct").mean().round(1).alias("avg_cognitive_loss_pct"),
            (pl.col("is_deep_flow").mean() * 100.0).round(1).alias("deep_flow_pct"),
        ])
        .sort("avg_cognitive_loss_pct", descending=True)
    )
    return summary.to_dicts()


@app.get("/api/daily-trend")
def get_daily_trend():
    df = load_metrics()
    trend = (
        df.group_by("session_date")
        .agg([
            pl.col("cognitive_loss_pct").mean().round(1).alias("avg_cognitive_loss_pct"),
            pl.col("interruptions_count").sum().alias("interruptions"),
            pl.col("ci_cd_interruptions").sum().alias("ci_cd_alerts"),
            (pl.col("is_deep_flow").mean() * 100.0).round(1).alias("deep_flow_pct"),
        ])
        .sort("session_date")
    )
    return trend.to_dicts()


@app.get("/api/hourly-friction")
def get_hourly_friction():
    df = load_metrics()
    hourly = (
        df.group_by("start_hour")
        .agg([
            pl.len().alias("sessions"),
            pl.col("interruptions_count").sum().alias("interruptions"),
            pl.col("cognitive_loss_pct").mean().round(1).alias("avg_cognitive_loss_pct"),
        ])
        .sort("start_hour")
    )
    return hourly.to_dicts()


@app.get("/api/developers")
def get_developer_summary():
    df = load_metrics()
    dev_summary = (
        df.group_by(["developer_id", "team"])
        .agg([
            pl.len().alias("sessions"),
            (pl.col("duration_minutes").sum() / 60.0).round(1).alias("coding_hours"),
            pl.col("interruptions_count").sum().alias("total_interruptions"),
            pl.col("ci_cd_interruptions").sum().alias("ci_cd_interruptions"),
            pl.col("cognitive_loss_pct").mean().round(1).alias("avg_cognitive_loss_pct"),
            (pl.col("is_deep_flow").mean() * 100.0).round(1).alias("deep_flow_pct"),
        ])
        .sort("avg_cognitive_loss_pct", descending=True)
    )
    return dev_summary.to_dicts()


@app.get("/api/repos")
def get_repo_summary():
    df = load_metrics()
    repo_summary = (
        df.group_by("repo")
        .agg([
            pl.len().alias("sessions"),
            (pl.col("duration_minutes").sum() / 60.0).round(1).alias("coding_hours"),
            pl.col("interruptions_count").sum().alias("total_interruptions"),
            pl.col("ci_cd_interruptions").sum().alias("ci_cd_interruptions"),
            pl.col("cognitive_loss_pct").mean().round(1).alias("avg_cognitive_loss_pct"),
            (pl.col("is_deep_flow").mean() * 100.0).round(1).alias("deep_flow_pct"),
        ])
        .sort("avg_cognitive_loss_pct", descending=True)
    )
    return repo_summary.to_dicts()
