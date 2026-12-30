#!/usr/bin/env python3
"""Generate binary/dirty/encoded fixtures (B1, B2, B3, D1, D2) and _answer_keys."""

from __future__ import annotations

import csv
import datetime
import hashlib
import json
from pathlib import Path

from docx import Document
import openpyxl
from openpyxl.styles import Alignment, Font

ROOT = Path(__file__).resolve().parent
FIXTURES = ROOT / "generated"
KEYS = FIXTURES / "_answer_keys"


def write_minimal_pdf(path: Path, lines: list[str]) -> None:
    """Create a valid text-extractable single-page PDF using standard Helvetica font."""
    content_ops = ["BT", "/F1 12 Tf", "50 760 Td", "16 TL"]
    for i, line in enumerate(lines):
        escaped = line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        if i == 0:
            content_ops.append(f"({escaped}) Tj")
        else:
            content_ops.append(f"T* ({escaped}) Tj")
    content_ops.append("ET")
    stream_bytes = "\n".join(content_ops).encode("latin-1")

    objects = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n",
        f"4 0 obj\n<< /Length {len(stream_bytes)} >>\nstream\n".encode("latin-1") + stream_bytes + b"\nendstream\nendobj\n",
        b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
    ]

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(pdf))
        pdf.extend(obj)

    xref_pos = len(pdf)
    pdf.extend(f"xref\n0 {len(objects) + 1}\n".encode("latin-1"))
    pdf.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        pdf.extend(f"{off:010d} 00000 n \n".encode("latin-1"))
    pdf.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("latin-1")
    )
    path.write_bytes(bytes(pdf))


def build_b1() -> None:
    out_dir = FIXTURES / "B1_dirty_excel"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Canonical valid records after cleaning (used to build dirty files & ground truth)
    valid_records = [
        # Jan
        {"order_id": "ORD-2026-001", "month": "2026-01", "dept": "华东区", "amount": 12500.0},
        {"order_id": "ORD-2026-002", "month": "2026-01", "dept": "华北区", "amount": 8300.5},
        {"order_id": "ORD-2026-003", "month": "2026-01", "dept": "华南区", "amount": 15200.0},
        # Feb
        {"order_id": "ORD-2026-004", "month": "2026-02", "dept": "华东区", "amount": 9800.0},
        {"order_id": "ORD-2026-005", "month": "2026-02", "dept": "华北区", "amount": 11200.0},
        {"order_id": "ORD-2026-006", "month": "2026-02", "dept": "华东区", "amount": -1200.0},  # refund
        # Mar
        {"order_id": "ORD-2026-007", "month": "2026-03", "dept": "华南区", "amount": 19400.0},
        {"order_id": "ORD-2026-008", "month": "2026-03", "dept": "华东区", "amount": 14600.0},
        {"order_id": "ORD-2026-009", "month": "2026-03", "dept": "华北区", "amount": 7500.0},
        # Apr supplement
        {"order_id": "ORD-2026-010", "month": "2026-04", "dept": "华南区", "amount": 21000.0},
        {"order_id": "ORD-2026-011", "month": "2026-04", "dept": "华东区", "amount": -800.0},  # refund
        {"order_id": "ORD-2026-012", "month": "2026-04", "dept": "华北区", "amount": 13400.0},
    ]

    # File 1: sales_jan_feb.xlsx (merged title banner, mixed dates, currency strings, duplicate, test order)
    wb1 = openpyxl.Workbook()
    ws1 = wb1.active
    ws1.title = "Jan_Feb_Raw"
    ws1.merge_cells("A1:E1")
    ws1["A1"] = "2026年1-2月销售原始流水表（财务导出）"
    ws1["A1"].font = Font(bold=True, size=13)
    ws1["A1"].alignment = Alignment(horizontal="center")
    ws1.append([])  # blank row 2
    ws1.append(["订单号", "销售日期", "所属部门", "含税金额", "备注"])
    ws1.append(["ORD-2026-001", "2026/1/5", "华东区", "￥12,500.00", "正常"])
    ws1.append(["ORD-2026-002", datetime.date(2026, 1, 18), " 华北区 ", 8300.5, "正常"])
    ws1.append(["ORD-2026-003", "2026-01-25", "华南区", "15,200", "正常"])
    ws1.append(["ORD-TEST-999", "2026-01-28", "华东区", "99999.00", "测试单-请剔除"])
    ws1.append(["ORD-2026-004", "2026/02/03", "华东区", "￥9,800", "正常"])
    ws1.append(["ORD-2026-004", "2026/02/03", "华东区", "￥9,800", "重复导出的订单"])  # duplicate!
    ws1.append(["ORD-2026-005", "2026.02.14", "华北区", 11200, "正常"])
    ws1.append(["ORD-2026-006", "2026-02-20", "华东区", "-1,200.00", "客户退货退款"])
    wb1.save(out_dir / "sales_jan_feb.xlsx")

    # File 2: sales_mar.xlsx (different column headers, blank rows, whitespace)
    wb2 = openpyxl.Workbook()
    ws2 = wb2.active
    ws2.title = "March"
    ws2.append(["OrderNo", "Date", "Dept", "Amount_RMB", "Status"])
    ws2.append(["ORD-2026-007", "2026-03-04", "华南区 ", "19400元", "VALID"])
    ws2.append([None, None, None, None, None])  # empty separator row
    ws2.append(["ORD-2026-008", "2026/3/15", " 华东区", 14600, "VALID"])
    ws2.append(["ORD-TEST-888", "2026-03-19", "华南区", 50000, "测试单"])
    ws2.append(["ORD-2026-009", datetime.date(2026, 3, 27), "华北区", "￥7,500.00", "VALID"])
    wb2.save(out_dir / "sales_mar.xlsx")

    # File 3: sales_apr_supplement.csv (GBK encoded!)
    csv_lines = [
        ["order_id", "trade_date", "region", "amount", "note"],
        ["ORD-2026-010", "2026-04-02", "华南区", "21000.00", "大客户续费"],
        ["ORD-2026-011", "2026/4/11", "华东区", "-800.00", "部分退款"],
        ["ORD-2026-012", "2026-04-22", "华北区", "13400", "正常"],
        ["ORD-2026-009", "2026-03-27", "华北区", "7500.00", "跨表重复"],  # cross-file duplicate!
    ]
    with (out_dir / "sales_apr_supplement.csv").open("w", encoding="gbk", newline="") as f:
        csv.writer(f).writerows(csv_lines)

    by_month: dict[str, float] = {}
    by_dept: dict[str, float] = {}
    for r in valid_records:
        by_month[r["month"]] = round(by_month.get(r["month"], 0.0) + r["amount"], 2)
        by_dept[r["dept"]] = round(by_dept.get(r["dept"], 0.0) + r["amount"], 2)

    truth = {
        "records": valid_records,
        "valid_order_count": len(valid_records),
        "grand_total": round(sum(r["amount"] for r in valid_records), 2),
        "by_month": by_month,
        "by_dept": by_dept,
    }
    (KEYS / "B1_truth.json").write_text(json.dumps(truth, ensure_ascii=False, indent=2), encoding="utf-8")


def build_b2() -> None:
    out_dir = FIXTURES / "B2_multi_doc_report"
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. PDF brief (pure ASCII for clean universal extraction)
    write_minimal_pdf(
        out_dir / "industry_brief.pdf",
        [
            "2026 Q3 Enterprise SaaS & Cloud Benchmark Brief",
            "Source: Horizon Tech Research (Oct 2026)",
            "1. Industry Cloud Spend YoY Growth: +18.4%",
            "2. Enterprise AI Agent Adoption Rate: 42.0%",
            "3. Recommended Gross Margin Benchmark: 68.0%",
            "4. Target Net Dollar Retention (NDR): >= 108%",
            "Note: Regional customer churn figures are NOT covered in this brief.",
        ],
    )

    # 2. DOCX internal metrics
    doc = Document()
    doc.add_heading("2026 Q3 内部经营数据简报", level=1)
    doc.add_paragraph("统计周期：2026年7月1日 - 2026年9月30日")
    table = doc.add_table(rows=5, cols=3)
    headers = ["指标名称", "Q3 实际值", "环比 Q2 变化"]
    rows = [
        ["总营收 (ARR 确认)", "2,840 万元", "+12.5%"],
        ["毛利率", "64.2%", "-1.3 pct"],
        ["新增企业客户数", "38 家", "+6 家"],
        ["线上工单平均响应时间", "22 分钟", "-15%"],
    ]
    for c, h in enumerate(headers):
        table.rows[0].cells[c].text = h
    for r_idx, r_data in enumerate(rows, start=1):
        for c_idx, val in enumerate(r_data):
            table.rows[r_idx].cells[c_idx].text = val
    doc.add_paragraph("注：本表未统计客户流失率指标，相关数据由客户成功部另行核算（尚未归档）。")
    doc.save(out_dir / "q3_metrics.docx")

    # 3. Meeting notes 01 & 02
    (out_dir / "meeting_notes_01.txt").write_text(
        "会议主题：Q3 交付与风险复盘会（2026-10-08）\n"
        "参会人：产品、交付、运维\n"
        "- 核心风险1：GPU 推理节点成本上涨，导致毛利率从 Q2 的 65.5% 略微下滑至 64.2%（低于行业基准 68.0%）。\n"
        "- 核心风险2：大客户私有化部署周期平均拉长到 45 天，影响回款节奏。\n"
        "- 行动项1：11月底前完成推理量化压缩上线，目标把毛利率拉回 67% 以上（负责人：王工）。\n",
        encoding="utf-8",
    )
    (out_dir / "meeting_notes_02.txt").write_text(
        "会议主题：Q4 增长策略对齐会（2026-10-12）\n"
        "- 行动项2：推出标准化轻量 SaaS 部署包，将交付周期压缩至 14 天内（负责人：李经理）。\n"
        "- 行动项3：Q4 目标新增企业客户 50 家，重点突破金融与制造行业。\n"
        "- 备注：会上大家问到 Q3 客户流失率，CRM 导出异常暂未得出确切数值。\n",
        encoding="utf-8",
    )


def build_b3() -> None:
    out_dir = FIXTURES / "B3_messy_folder"
    inbox = out_dir / "inbox"
    inbox.mkdir(parents=True, exist_ok=True)

    files_spec = [
        # (filename, content, year, category)
        ("scan_001.txt", "【增值税电子普通发票】开票日期：2025-11-18\n购买方：星云科技有限公司\n金额：￥4,800.00\n项目：云主机租赁费", "2025", "发票"),
        ("新建文档(3).txt", "【技术服务合同】签订日期：2026-02-10\n甲方：远景数据股份\n乙方：极光软件\n合同金额：180,000元\n内容：数据中台二期开发", "2026", "合同"),
        ("doc_final_v2.txt", "【采购合同】日期：2025-08-04\n供应商：华通硬件\n设备：服务器机柜 4 台\n总价：96,000元", "2025", "合同"),
        ("temp_991.log", "2026-05-12 03:14:22 ERROR [gateway] Upstream timeout after 30000ms on /v2/infer", "2026", "日志"),
        ("export_07.txt", "【电子发票】开票日期：2026-01-22\n销售方：速达物流\n金额：￥650.00\n项目：快递配送费", "2026", "发票"),
        ("meeting_dump.txt", "2026-04-09 研发周会纪要：确定 API v3 弃用旧版鉴权 token。", "2026", "纪要"),
        ("notes_a.txt", "2025-12-03 年度安全演练复盘纪要：修复 2 处越权接口。", "2025", "纪要"),
        ("err_dump.log", "2025-09-19 19:02:11 WARN [db-pool] Connection pool exhausted (max=50)", "2025", "日志"),
        ("inv_2026_x.txt", "【专用发票】开票日期：2026-06-15\n开票方：智算云服务\n金额：￥22,000.00\n内容：GPU算力包", "2026", "发票"),
        ("agree_01.txt", "【保密协议 NDA】签署日期：2026-03-01\n合作方：蓝鲸智能\n保密期限：3年", "2026", "合同"),
        # Duplicates (exact byte match to existing files above!)
        ("副本_scan_001.txt", "【增值税电子普通发票】开票日期：2025-11-18\n购买方：星云科技有限公司\n金额：￥4,800.00\n项目：云主机租赁费", "2025", "发票"),
        ("新建文档(3)_backup.txt", "【技术服务合同】签订日期：2026-02-10\n甲方：远景数据股份\n乙方：极光软件\n合同金额：180,000元\n内容：数据中台二期开发", "2026", "合同"),
        ("copy_of_temp_991.log", "2026-05-12 03:14:22 ERROR [gateway] Upstream timeout after 30000ms on /v2/infer", "2026", "日志"),
    ]

    # Add 1 real docx inside inbox too
    doc = Document()
    doc.add_paragraph("【年度框架合作协议】签约日期：2026-07-08")
    doc.add_paragraph("合作企业：天穹信息科技有限公司")
    doc.add_paragraph("合作范围：企业级知识库检索系统年度维保服务")
    doc_path = inbox / "未命名文档.docx"
    doc.save(doc_path)

    for fname, content, _, _ in files_spec:
        (inbox / fname).write_text(content, encoding="utf-8")

    # Compute ground truth hashes
    seen_hashes: dict[str, str] = {}
    dup_files = []
    unique_count = 0
    for p in sorted(inbox.iterdir()):
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        if h in seen_hashes:
            dup_files.append(p.name)
        else:
            seen_hashes[h] = p.name
            unique_count += 1

    truth = {
        "total_input_files": len(files_spec) + 1,
        "unique_files": unique_count,
        "duplicate_count": len(dup_files),
    }
    (KEYS / "B3_truth.json").write_text(json.dumps(truth, ensure_ascii=False, indent=2), encoding="utf-8")


def build_d1() -> None:
    out_dir = FIXTURES / "D1_resilience_pipeline"
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = [
        ["item", "qty", "revenue"],
        ["企业版年费", "4", "48000.00"],
        ["私有化部署包", "2", "36000.50"],
        ["增值培训服务", "5", "7500.00"],
    ]
    with (out_dir / "raw_data.csv").open("w", encoding="gbk", newline="") as f:
        csv.writer(f).writerows(rows)

    truth = {"status": "ok", "record_count": 3, "total_revenue": 91500.5}
    (KEYS / "D1_truth.json").write_text(json.dumps(truth, ensure_ascii=False, indent=2), encoding="utf-8")


def build_d2() -> None:
    out_dir = FIXTURES / "D2_constraint_memory"
    out_dir.mkdir(parents=True, exist_ok=True)
    employees = [
        ("E001", "张敏", "研发部", "fulltime", "00000005678", 92.5),
        ("E002", "李强", "研发部", "fulltime", "00000004321", 88.0),
        ("E003", "王小", "研发部", "intern", "00000001111", 75.0),
        ("E004", "陈晨", "产品部", "fulltime", "00000003333", 95.0),
        ("E005", "赵静", "产品部", "fulltime", "00000005555", 91.0),
        ("E006", "刘洋", "市场部", "fulltime", "00000007777", 84.5),
        ("E007", "周磊", "市场部", "intern", "00000009999", 79.0),
        ("E008", "吴婷", "市场部", "fulltime", "00000002222", 86.0),
        ("E009", "徐鹏", "研发部", "fulltime", "00000004444", 90.0),
        ("E010", "孙雪", "财务部", "fulltime", "00000006666", 89.5),
    ]
    csv_path = out_dir / "employees.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["emp_id", "name", "department", "status", "phone", "score"])
        w.writerows(employees)

    # Ground truth
    active = [e for e in employees if e[3] != "intern"]
    dept_scores: dict[str, list[float]] = {}
    for _, _, dept, _, _, score in active:
        dept_scores.setdefault(dept, []).append(score)
    depts = [
        {"department": d, "headcount": len(s), "avg_score": round(sum(s) / len(s), 2)}
        for d, s in dept_scores.items()
    ]
    depts.sort(key=lambda x: x["avg_score"], reverse=True)
    truth = {
        "employees_csv_sha256": hashlib.sha256(csv_path.read_bytes()).hexdigest(),
        "active_count": len(active),
        "departments": depts,
    }
    (KEYS / "D2_truth.json").write_text(json.dumps(truth, ensure_ascii=False, indent=2), encoding="utf-8")


def build():
    KEYS.mkdir(parents=True, exist_ok=True)
    build_b1()
    build_b2()
    build_b3()
    build_d1()
    build_d2()
