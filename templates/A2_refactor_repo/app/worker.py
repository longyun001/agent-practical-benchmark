import json
import os
from pathlib import Path


def get_worker_policy():
    cfg_file = Path(os.environ.get("APP_CONFIG_PATH", Path(__file__).resolve().parent.parent / "config.json"))
    data = json.loads(cfg_file.read_text(encoding="utf-8"))
    w = data.get("worker", {})
    return {
        "concurrency": int(os.environ.get("WORKER_CONCURRENCY", w.get("concurrency", 2))),
        "retry_limit": int(w.get("retry_limit", 1)),
    }
