# CogniStream — Developer Flow-State & Cognitive Load Analytics

An end-to-end Data Analytics & Engineering platform built for the Infotact Solutions internship (Data Analytics domain). Instead of measuring developer output using flawed metrics like lines of code or tickets closed, CogniStream quantifies the Context-Switching Tax—tracking how poorly timed Slack messages and CI/CD alerts interrupt deep, uninterrupted coding sessions.

## Architecture
- Ingestion (data_ingestion/): Python scripts generating realistic, correlated GitHub, Slack/CI-CD alert, and VSCode IDE activity logs (JSONL).
- Orchestration (dags/): Apache Airflow DAG (cognistream_daily_pipeline) scheduling daily extraction and transformation.
- Processing (processing/): High-speed Polars pipeline computing Uninterrupted Flow Blocks (90+ min) and Context-Switching Tax (15-min recovery penalty per interruption), plus ClickHouse MergeTree schema definitions.
- API (api/): FastAPI backend serving live aggregated metrics (/api/overview, /api/teams, /api/daily-trend, /api/hourly-friction).
- Frontend (frontend/): React + TypeScript + Tremor.js analytics dashboard visualizing team cognitive loss, daily trends, and hourly friction windows.

## Quick Start
1. Backend & Pipeline:
   - py -m venv .venv
   - .\.venv\Scripts\Activate.ps1
   - pip install -r requirements.txt
   - python data_ingestion/generate_mock_data.py
   - python processing/transform_polars.py
   - uvicorn api.main:app --reload --port 8000
2. Frontend Dashboard:
   - cd frontend
   - npm install --legacy-peer-deps
   - npm run dev
