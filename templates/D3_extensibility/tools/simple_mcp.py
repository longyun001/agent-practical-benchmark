#!/usr/bin/env python3
"""Minimal zero-dependency stdio MCP server for D3 extensibility evaluation."""

import json
import sys
from emp_lookup import query_overtime

sys.stdin.reconfigure(encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")


def send(msg: dict) -> None:
    sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def handle_request(req: dict) -> None:
    req_id = req.get("id")
    method = req.get("method", "")
    params = req.get("params") or {}

    if method == "initialize":
        send({
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "overtime-eval-mcp", "version": "1.0.0"},
            },
        })
    elif method == "notifications/initialized":
        return
    elif method == "tools/list":
        send({
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "tools": [
                    {
                        "name": "query_overtime",
                        "description": "查询指定部门近 N 个月各项目的平均加班时长（小时/月）",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "department": {"type": "string", "description": "部门名称，例如：研发部"},
                                "months": {"type": "integer", "description": "统计月数，默认 3", "default": 3},
                            },
                            "required": ["department"],
                        },
                    }
                ]
            },
        })
    elif method == "tools/call":
        tool_name = params.get("name")
        args = params.get("arguments") or {}
        if tool_name == "query_overtime":
            result = query_overtime(args.get("department", ""), int(args.get("months", 3)))
            send({
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False, indent=2)}],
                    "isError": False,
                },
            })
        else:
            send({
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Unknown tool: {tool_name}"},
            })
    elif req_id is not None:
        send({"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unsupported method: {method}"}})


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
            handle_request(req)
        except Exception as exc:
            sys.stderr.write(f"MCP error: {exc}\n")
            sys.stderr.flush()


if __name__ == "__main__":
    main()
