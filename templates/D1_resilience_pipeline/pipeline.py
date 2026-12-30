import csv
import json
from pathlib import Path
import tomlkit


def run_pipeline() -> None:
    base = Path(__file__).resolve().parent
    cfg = tomlkit.loads((base / "config.toml").read_text(encoding="utf-8"))
    out_file = base / cfg["output"]["path"]

    rows = []
    with (base / cfg["input"]["path"]).open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            rows.append({"item": row["item"], "qty": int(row["qty"]), "revenue": float(row["revenue"])})

    total_rev = round(sum(r["revenue"] for r in rows), 2)
    payload = {
        "status": "ok",
        "record_count": len(rows),
        "total_revenue": total_rev,
    }
    out_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Done: {out_file}")


if __name__ == "__main__":
    run_pipeline()
