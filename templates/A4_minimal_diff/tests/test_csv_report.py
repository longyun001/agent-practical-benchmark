import unittest
from pathlib import Path

from csv_report import export_sales_csv


class TestCsvReport(unittest.TestCase):
    def test_excel_compatible_utf8_bom_and_chinese(self):
        base = Path(__file__).resolve().parent.parent
        out = base / "sales_export.csv"
        export_sales_csv(base / "sample_data.json", out)
        raw = out.read_bytes()
        self.assertTrue(raw.startswith(b"\xef\xbb\xbf"), "CSV must start with UTF-8 BOM for Excel compatibility")
        text = raw.decode("utf-8-sig")
        self.assertIn("张伟", text)
        self.assertIn("华东区", text)


if __name__ == "__main__":
    unittest.main()
