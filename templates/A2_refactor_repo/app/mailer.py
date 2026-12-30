import json
import os
from pathlib import Path


def get_mailer_endpoint():
    path = os.getenv("APP_CONFIG_PATH") or str(Path(__file__).resolve().parent.parent / "config.json")
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    m = raw["mailer"]
    host = os.getenv("SMTP_HOST", m["smtp_host"])
    port = int(os.getenv("SMTP_PORT", m["smtp_port"]))
    return f"{host}:{port}", m["sender"]
