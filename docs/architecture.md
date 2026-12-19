# CogniStream System Architecture

## Pipeline Flow
1. Ingestion: data_ingestion/generate_mock_data.py generates correlated GitHub, Slack/CI-CD, and VSCode IDE JSONL logs.
2. Orchestration: dags/cognistream_dag.py schedules daily extraction and transformation via Apache Airflow.
3. Processing: processing/transform_polars.py computes Uninterrupted Flow Blocks (90+ mins) and Context-Switching Tax (15-min recovery penalty).
4. OLAP Storage: processing/clickhouse_schema.sql and processing/load_clickhouse.py model and load time-series metrics into ClickHouse.
5. API Layer: api/main.py serves aggregated metrics over FastAPI on port 8000.
6. Frontend: React + TypeScript + Tremor.js dashboard displays KPI cards, team tax charts, daily trends, and hourly friction.

## Key API Endpoints
- GET /api/health
- GET /api/overview
- GET /api/teams
- GET /api/daily-trend
- GET /api/hourly-friction
