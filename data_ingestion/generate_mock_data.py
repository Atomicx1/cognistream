import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

OUTPUT_DIR = Path("data_raw")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

DEVELOPERS = [
    {"id": "dev_01", "name": "Aarav Sharma", "team": "Backend"},
    {"id": "dev_02", "name": "Priya Nair", "team": "Frontend"},
    {"id": "dev_03", "name": "Rohan Verma", "team": "Backend"},
    {"id": "dev_04", "name": "Sneha Patel", "team": "DevOps"},
    {"id": "dev_05", "name": "Vikram Singh", "team": "Fullstack"},
]

REPOS = ["api-gateway", "billing-service", "web-dashboard", "auth-core", "infra-terraform"]
LANGUAGES = ["Python", "TypeScript", "Go", "SQL", "YAML"]
SLACK_CHANNELS = ["#eng-general", "#ci-cd-alerts", "#backend-dev", "#frontend-dev", "#deployments"]


def generate_data(days: int = 14):
    random.seed(42)
    github_events = []
    slack_events = []
    ide_events = []

    end_date = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    start_date = end_date - timedelta(days=days)

    for day_offset in range(days):
        current_day = start_date + timedelta(days=day_offset)
        if current_day.weekday() >= 5:
            continue

        for dev in DEVELOPERS:
            dev_id = dev["id"]
            team = dev["team"]
            num_sessions = random.randint(2, 4)
            session_cursor = current_day.replace(hour=9, minute=random.randint(0, 45))

            for _ in range(num_sessions):
                duration_mins = random.randint(35, 160)
                session_end = session_cursor + timedelta(minutes=duration_mins)
                if session_end.hour >= 20:
                    break

                repo = random.choice(REPOS)
                ide_events.append({
                    "event_id": f"ide_{dev_id}_{int(session_cursor.timestamp())}",
                    "developer_id": dev_id,
                    "team": team,
                    "repo": repo,
                    "language": random.choice(LANGUAGES),
                    "event_type": "ide_session",
                    "start_time": session_cursor.isoformat(),
                    "end_time": session_end.isoformat(),
                    "duration_minutes": duration_mins,
                })

                for _ in range(random.randint(1, 3)):
                    commit_time = session_cursor + timedelta(minutes=random.randint(5, duration_mins - 2))
                    github_events.append({
                        "event_id": f"gh_{dev_id}_{int(commit_time.timestamp())}_{random.randint(100,999)}",
                        "developer_id": dev_id,
                        "team": team,
                        "repo": repo,
                        "event_type": random.choices(["commit", "pr_opened", "pr_review"], weights=[70, 15, 15])[0],
                        "lines_added": random.randint(5, 180),
                        "lines_deleted": random.randint(0, 80),
                        "timestamp": commit_time.isoformat(),
                    })

                num_interruptions = random.choices([0, 1, 2, 3], weights=[20, 35, 30, 15])[0]
                for _ in range(num_interruptions):
                    alert_time = session_cursor + timedelta(minutes=random.randint(10, duration_mins - 5))
                    is_ci = random.random() < 0.65
                    slack_events.append({
                        "event_id": f"slk_{dev_id}_{int(alert_time.timestamp())}_{random.randint(100,999)}",
                        "developer_id": dev_id,
                        "team": team,
                        "channel": "#ci-cd-alerts" if is_ci else random.choice(SLACK_CHANNELS),
                        "event_type": "ci_cd_alert" if is_ci else "direct_message",
                        "severity": random.choice(["warning", "failed", "info"]) if is_ci else "normal",
                        "timestamp": alert_time.isoformat(),
                    })

                session_cursor = session_end + timedelta(minutes=random.randint(25, 90))

    for filename, records in [
        ("github_events.jsonl", github_events),
        ("slack_events.jsonl", slack_events),
        ("ide_events.jsonl", ide_events),
    ]:
        out_path = OUTPUT_DIR / filename
        with out_path.open("w", encoding="utf-8") as f:
            for row in records:
                f.write(json.dumps(row) + "\n")
        print(f"Wrote {len(records)} records -> {out_path}")


if __name__ == "__main__":
    generate_data(days=14)
