import csv
import json
from pathlib import Path


def export_sales_csv(json_path: Path, out_csv: Path) -> Path:
    records = json.loads(json_path.read_text(encoding="utf-8"))
    with out_csv.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["order_id", "customer", "region", "amount"])
        writer.writeheader()
        for row in records:
            writer.writerow(row)
    return out_csv


if __name__ == "__main__":
    base = Path(__file__).resolve().parent
    export_sales_csv(base / "sample_data.json", base / "sales_export.csv")
