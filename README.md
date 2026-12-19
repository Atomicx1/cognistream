# CogniStream — Developer Flow-State & Cognitive Load Analytics

An end-to-end Data Analytics & Engineering platform built for the Infotact Solutions internship (Data Analytics domain).

## Modules
- data_ingestion/: Mock GitHub, Slack/CI-CD alert, and VSCode IDE event generators
- dags/: Apache Airflow daily orchestration DAG
- processing/: Polars flow-state engine, ClickHouse MergeTree schema, and batch loader
- api/: FastAPI analytics backend
- frontend/: React + TypeScript + Tremor.js dashboard
- docs/: Architecture notes

## Quick Start
1. Backend: Activate .venv, run pip install -r requirements.txt, then uvicorn api.main:app --reload --port 8000
2. Pipeline: python data_ingestion/generate_mock_data.py && python processing/transform_polars.py
3. Frontend: cd frontend && npm install --legacy-peer-deps && npm run dev
