import json
import os
from pathlib import Path
from datetime import datetime, timezone


def report_dir():
    path = Path(os.getenv("REPORT_DIR", "reports"))
    path.mkdir(parents=True, exist_ok=True)
    return path


def save_report(report):
    path = report_dir() / "latest_scan.json"
    path.write_text(json.dumps(report, indent=2, default=str))
    return path


def load_report():
    path = report_dir() / "latest_scan.json"
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text())
    except json.JSONDecodeError:
        return {}


def create_recommendations(report):
    result = []
    for item in report.get("ebs_findings", []):
        result.append({
            **item,
            "risk": "Review required",
            "suggested_action": "Check attachment history, tags, snapshots and data owner. Do not delete until approved."
        })
    for item in report.get("cpu_findings", []):
        result.append({
            **item,
            "risk": "Review required",
            "suggested_action": "Review a representative workload period and other metrics before rightsizing."
        })
    return result
