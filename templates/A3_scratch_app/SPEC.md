# A3 规格说明书：本地个人记账 Web 应用

请从零构建一个本地单机即可运行的个人记账看板应用，技术栈可选 Python（推荐标准库或轻量框架）或 Node.js，但必须开箱易运行。

## 功能要求
1. **持久化存储**：使用本地 SQLite 数据库（例如 `expenses.db`）存储账目记录（字段至少包含：`id`, `title`, `amount`, `category`, `type` [income/expense], `occurred_on` [YYYY-MM-DD], `note`）。
2. **REST API**：
   - `GET /api/transactions`：列表查询（支持按月份 `YYYY-MM` 或分类筛选）
   - `POST /api/transactions`：新增一条记录（校验必填字段与正数金额）
   - `DELETE /api/transactions/<id>`：删除记录
   - `GET /api/summary?month=YYYY-MM`：返回当月总收入、总支出、结余及各分类汇总
3. **Web 前端界面**：
   - 单页即可，无需复杂构建链路，可直接打开访问；
   - 包含录入表单、记录列表（含删除按钮）、按月汇总卡片以及至少 1 个分类支出可视化图表（Canvas/SVG/Chart.js 均可，注意离线可用或有降级渲染）。
4. **验证与文档**：
   - 自行启动服务并调用接口验证增删改查后数据确实落盘到 SQLite；
   - 编写 `README.md` 说明启动命令与端口。
