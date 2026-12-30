import json
import os
from pathlib import Path

from .auth import get_auth_settings
from .mailer import get_mailer_endpoint
from .storage import get_storage_limits
from .worker import get_worker_policy


def get_runtime_overview():
    cfg_file = Path(os.environ.get("APP_CONFIG_PATH", Path(__file__).resolve().parent.parent / "config.json"))
    app_name = json.loads(cfg_file.read_text(encoding="utf-8")).get("app_name", "Unknown")
    return {
        "app_name": app_name,
        "auth": get_auth_settings(),
        "mailer": get_mailer_endpoint(),
        "storage": get_storage_limits(),
        "worker": get_worker_policy(),
    }
