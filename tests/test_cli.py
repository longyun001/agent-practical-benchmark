import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class CommandLine(unittest.TestCase):
    def test_clean_checkout(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            for p in ("bench.py", "checks.py", "generate.py"):
                shutil.copy(root / p, tmp)
            shutil.copytree(root / "templates", Path(tmp, "templates"))

            def cli(*args, expected=0):
                result = subprocess.run([sys.executable, "bench.py", *args], cwd=tmp,
                                        env=dict(os.environ, PYTHONUTF8="1"), capture_output=True,
                                        encoding="utf8", timeout=30)
                self.assertEqual(result.returncode, expected, result.stderr)
                return result.stdout

            cli("prepare", "../bad", expected=2)
            cli("prepare", "one")
            cli("prepare", "two")
            cli("prepare", "one", expected=2)
            cli("verify", "one", expected=1)
            cli("verify", "one", "--task", "A4", "--execute", expected=1)
            path = Path(tmp, "reports/one/scorecard.csv")
            with path.open(encoding="utf-8-sig", newline="") as stream:
                rows = list(csv.reader(stream))
            for row in rows[1:]:
                row[1:] = ["4", "1", "0", "10", "0", "demo"]
            with path.open("w", encoding="utf8", newline="") as stream:
                csv.writer(stream).writerows(rows)
            self.assertEqual(json.loads(cli("score", "one"))["office"], 80)
            table = cli("compare", "one", "two")
            self.assertIn("15/15 | 80.0", table)
            self.assertIn("0/15 | —", table)
            cli("compare", "one", "one", expected=2)
