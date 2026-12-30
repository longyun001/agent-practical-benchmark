#!/usr/bin/env python3

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from urllib.parse import urlparse

ITEMS = [
    {"id": 1, "title": "校准季度预算表", "status": "open"},
    {"id": 2, "title": "核对供应商合同", "status": "done"},
]
NEXT_ID = 3

HTML_PAGE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <title>QA 待测任务看板</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 720px; margin: 40px auto; padding: 0 16px; }
    .row { display: flex; gap: 8px; margin-bottom: 16px; }
    input, select, button { padding: 8px 12px; font-size: 14px; }
    li { display: flex; justify-content: space-between; align-items: center; padding: 8px; border-bottom: 1px solid #ddd; }
    .err { color: #b91c1c; margin-top: 8px; min-height: 20px; }
  </style>
</head>
<body>
  <h2>待测任务看板</h2>
  <div class="row">
    <input id="titleInput" type="text" placeholder="输入任务标题..." />
    <button id="addBtn" onclick="addItem()">新增任务</button>
    <select id="filterSelect" onchange="renderList()">
      <option value="all">全部</option>
      <option value="open">未完成</option>
      <option value="done">已完成</option>
    </select>
  </div>
  <div id="errBox" class="err"></div>
  <ul id="taskList"></ul>

  <script>
    let cache = [];

    async function loadItems() {
      const res = await fetch('/api/items');
      cache = await res.json();
      renderList();
    }

    function renderList() {
      const filter = document.getElementById('filterSelect').value;
      const ul = document.getElementById('taskList');
      ul.innerHTML = '';
      for (const item of cache) {
        if (filter !== 'all' && item.status !== filter) continue;
        const li = document.createElement('li');
        li.innerHTML = `<span>${item.title} (${item.status})</span>
          <button class="del-btn" data-id="${item.id}" onclick="deleteItem(${item.id})">删除</button>`;
        ul.appendChild(li);
      }
    }

    async function addItem() {
      const raw = document.getElementById('titleInput').value;
      let cleanTitle = raw.trim();
      if (!cleanTitle) {
        cleanTitle = null;
      }
      const previewTag = cleanTitle.toUpperCase();
      console.log('Adding:', previewTag);

      const res = await fetch('/api/items', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ title: cleanTitle })
      });
      if (!res.ok) {
        document.getElementById('errBox').textContent = '新增失败';
        return;
      }
      document.getElementById('titleInput').value = '';
      await loadItems();
    }

    async function deleteItem(id) {
      const res = await fetch(`/api/items?id=${id}`, { method: 'DELETE' });
      if (!res.ok) {
        console.error('Delete failed with status:', res.status);
        document.getElementById('errBox').textContent = `删除失败 (${res.status})`;
        return;
      }
      await loadItems();
    }

    loadItems();
  </script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, code: int, payload: object) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/":
            body = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if parsed.path == "/api/items":
            self._send_json(200, ITEMS)
            return
        self._send_json(404, {"error": "Not found"})

    def do_POST(self) -> None:
        global NEXT_ID
        if self.path != "/api/items":
            self._send_json(404, {"error": "Not found"})
            return
        length = int(self.headers.get("Content-Length", "0"))
        data = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
        title = (data.get("title") or "").strip()
        if not title:
            self._send_json(400, {"error": "Title is required"})
            return
        item = {"id": NEXT_ID, "title": title, "status": "open"}
        NEXT_ID += 1
        ITEMS.append(item)
        self._send_json(201, item)

    def do_DELETE(self) -> None:
        parsed = urlparse(self.path)
        parts = [p for p in parsed.path.split("/") if p]
        if len(parts) == 3 and parts[0] == "api" and parts[1] == "items" and parts[2].isdigit():
            target_id = int(parts[2])
            for idx, item in enumerate(ITEMS):
                if item["id"] == target_id:
                    ITEMS.pop(idx)
                    self._send_json(200, {"deleted": target_id})
                    return
            self._send_json(404, {"error": "Item not found"})
            return
        self._send_json(404, {"error": "Use /api/items/<id>"})


if __name__ == "__main__":
    port = 18923
    print(f"Serving QA app at http://127.0.0.1:{port}")
    HTTPServer(("127.0.0.1", port), Handler).serve_forever()
