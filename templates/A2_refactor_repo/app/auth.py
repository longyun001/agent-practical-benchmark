import json
import os
from pathlib import Path


def get_auth_settings():
    cfg_path = Path(os.environ.get("APP_CONFIG_PATH", Path(__file__).resolve().parent.parent / "config.json"))
    with open(cfg_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    auth = data.get("auth", {})
    ttl = int(os.environ.get("AUTH_TOKEN_TTL", auth.get("token_ttl_seconds", 1800)))
    allow_guest = bool(auth.get("allow_guest", False))
    return {"token_ttl_seconds": ttl, "allow_guest": allow_guest}
