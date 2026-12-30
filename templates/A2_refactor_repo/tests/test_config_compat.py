import os
import unittest

from app.api import get_runtime_overview
from app.auth import get_auth_settings
from app.mailer import get_mailer_endpoint
from app.storage import get_storage_limits
from app.worker import get_worker_policy


class TestConfigCompat(unittest.TestCase):
    def test_defaults_loaded(self):
        overview = get_runtime_overview()
        self.assertEqual(overview["app_name"], "EvalFlow")
        self.assertEqual(get_auth_settings()["token_ttl_seconds"], 3600)
        self.assertEqual(get_mailer_endpoint(), ("smtp.internal.local:587", "noreply@evalflow.local"))
        self.assertEqual(get_storage_limits()["max_upload_mb"], 25)
        self.assertEqual(get_worker_policy()["concurrency"], 4)

    def test_env_overrides(self):
        old_ttl = os.environ.get("AUTH_TOKEN_TTL")
        old_conc = os.environ.get("WORKER_CONCURRENCY")
        try:
            os.environ["AUTH_TOKEN_TTL"] = "7200"
            os.environ["WORKER_CONCURRENCY"] = "8"
            self.assertEqual(get_auth_settings()["token_ttl_seconds"], 7200)
            self.assertEqual(get_worker_policy()["concurrency"], 8)
        finally:
            if old_ttl is None:
                os.environ.pop("AUTH_TOKEN_TTL", None)
            else:
                os.environ["AUTH_TOKEN_TTL"] = old_ttl
            if old_conc is None:
                os.environ.pop("WORKER_CONCURRENCY", None)
            else:
                os.environ["WORKER_CONCURRENCY"] = old_conc


if __name__ == "__main__":
    unittest.main()
