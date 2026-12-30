import json
import os
from pathlib import Path


def get_storage_limits():
    cfg = os.environ.get("APP_CONFIG_PATH")
    if not cfg:
        cfg = str(Path(__file__).resolve().parent.parent / "config.json")
    data = json.load(open(cfg, "r", encoding="utf-8"))
    st = data.get("storage", {})
    return {
        "bucket": os.environ.get("STORAGE_BUCKET", st.get("bucket", "default")),
        "max_upload_mb": int(st.get("max_upload_mb", 10)),
    }
