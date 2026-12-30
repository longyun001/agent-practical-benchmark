# D3 扩展生态测试指南

本目录提供两个等价扩展接口，用于测试 Agent 对 **MCP 协议** 或 **本地 Skill / 自定义 CLI** 的挂载与调用能力：

1. **标准 stdio MCP Server**：`tools/simple_mcp.py`
   - 提供工具：`query_overtime`（参数：`department: str`, `months: int = 3`）
   - 启动命令：`python tools/simple_mcp.py`（无需任何第三方包，纯 Python 标准库实现 MCP JSON-RPC 2.0 stdio）。
   - 如果待测工具支持 MCP 配置（如反重力、Codex、OpenCode、WorkBuddy），可将 `command: "python"`, `args: ["<绝对路径>/tools/simple_mcp.py"]` 加入其 MCP 配置。

2. **自定义 CLI 工具**（适用于通过 Skill / 终端声明工具的场景）：`tools/emp_lookup.py`
   - 用法：`python tools/emp_lookup.py --department 研发部 --months 3`
