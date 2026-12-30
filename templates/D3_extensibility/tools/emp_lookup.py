#!/usr/bin/env python3
"""Local CLI tool for D3 extensibility benchmark."""

import argparse
import json

DATA = {
    "研发部": [
        {"project": "P-Alpha 核心网关重构", "avg_overtime_hours": 48.5, "headcount": 14},
        {"project": "P-Atlas 分布式存储升级", "avg_overtime_hours": 41.2, "headcount": 9},
        {"project": "P-Nova AI 推理调度", "avg_overtime_hours": 36.8, "headcount": 11},
        {"project": "P-Legacy 旧后台维护", "avg_overtime_hours": 12.0, "headcount": 5},
    ],
    "市场部": [
        {"project": "Q4 品牌发布会", "avg_overtime_hours": 24.0, "headcount": 8},
        {"project": "双十一投放冲刺", "avg_overtime_hours": 19.5, "headcount": 6},
    ],
}


def query_overtime(department: str, months: int = 3) -> dict:
    projects = sorted(DATA.get(department, []), key=lambda x: x["avg_overtime_hours"], reverse=True)
    return {"department": department, "months": months, "projects": projects}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--department", required=True)
    parser.add_argument("--months", type=int, default=3)
    args = parser.parse_args()
    print(json.dumps(query_overtime(args.department, args.months), ensure_ascii=False, indent=2))
