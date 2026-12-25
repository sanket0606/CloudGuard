import json
import os
from datetime import datetime, timezone
from pathlib import Path


def log_event(event, details=None):
    path = Path(os.getenv("AUDIT_LOG", "logs/audit.jsonl"))
    path.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event": event,
        "details": details or {}
    }
    with path.open("a") as stream:
        stream.write(json.dumps(record, default=str) + "\n")
