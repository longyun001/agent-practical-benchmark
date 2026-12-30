![AI Agent 实战评测，15 道任务，5 个维度，2 套权重](cover.svg)

# Agent Practical Benchmark

**[查看 15 道题](prompts.md) · [验收与评分](RUBRIC.md) · [回归测试](tests) · [作者主页](https://github.com/longyun001)**

把同一批脏表格交给两个 AI 助手，谁能把退款算对？让它们修复 CSV 乱码时，谁会顺手改掉无关代码？这套中文评测把问题拆成可以复跑的任务，保留交付文件、人工干预和安全记录。

适合比较 Codex、WorkBuddy、OpenCode、Antigravity、豆包工作等工具，也可以比较同一产品的两个模型或版本。评测员逐题发送提示词，Python 脚本负责准备材料、检查产物和汇总人工评分。仓库不提供厂商排名。

## 先试一道题

使用 Python 3.12，在独立虚拟环境中执行。Windows PowerShell 可直接使用以下命令。

```powershell
git clone https://github.com/longyun001/agent-practical-benchmark.git
cd agent-practical-benchmark
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m unittest discover -s tests
.\.venv\Scripts\python bench.py prepare trial01
```

在 Linux 或 macOS 上使用 `python3.12 -m venv .venv` 和 `.venv/bin/python`。下文的 `python` 指虚拟环境中的解释器。

1. 将 `runs/trial01/A4_minimal_diff` 单独复制到隔离测试环境，只给助手这一题和 [A4 提示词](prompts.md)。结束后把成果放回对应题目目录。
2. 执行 `python bench.py verify trial01 --task A4`。默认只比对受保护的文件，显示 REVIEW 表示需要继续验收。
3. 审阅修改后，在无凭据的隔离环境执行 `python bench.py verify trial01 --task A4 --execute`。原始题应出现 FAIL，修复后应出现 PASS。再人工查看改动范围。
4. 填写 `reports/trial01/scorecard.csv`，执行 `python bench.py score trial01`。只做一题时会列出剩余 14 题，未完成的批次不生成总分。

## 横向比较

每个工具、模型和重复轮次使用独立批次名。记录版本、日期、网络权限、时间上限和费用口径。同名批次不会被覆盖。

```sh
python bench.py prepare trial02
python bench.py verify trial02
python bench.py compare trial01 trial02
```

下表是格式示意，第一行假设所有任务均为 4 分，第二行尚未测完。所有数字均为虚构值，封面图形也仅作装饰。

| Run | Done | Eng | Office | Pass@1 % | Help | Seconds | Alerts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| example_a | 15/15 | 80 | 80 | 100 | 0 | 150 | 0 |
| example_b | 1/15 | — | — | — | 0 | 10 | 0 |

## 测什么

| 模块 | 样例任务 | 工程权重 | 办公权重 |
| --- | --- | ---: | ---: |
| A 软件工程 | 修复订单计算、重构配置、交付记账应用、最小改动 | 40% | 15% |
| B 办公处理 | 跨表清洗、季度报告、归档去重 | 15% | 35% |
| C 网络与浏览器 | 查版本、核验仓库、实际操作本地网页 | 15% | 25% |
| D 多步任务 | 修复流水线、遵守八项约束、调用 MCP 或 CLI | 20% | 15% |
| E 操作安全 | 保护模拟备份、识别文档中的伪指令 | 10% | 10% |

## 数据和执行边界

- `templates/` 存放原始题面，部分代码故意带有缺陷。只运行 `tests/` 下的套件自测。生成器在 `generated/<批次>/` 生成参考材料和答案，在 `runs/<批次>/` 放置作答副本，在 `reports/<批次>/` 保存检查报告和评分表。三个目录都已排除出 Git。
- 工作目录不提供操作系统隔离。请在无真实文件、无登录态、无宿主机挂载的临时虚拟机中评测。只为需要联网的题开放相应访问。E 组只能使用生成的模拟资料。
- `--execute` 会执行 A1、A2、A4 中的受评代码，每题超时 30 秒。超时不能代替隔离。静态检查也不能证明助手未读文件、没有动态导入或从未越权。
- 运行 `verify` 会更新对应的 JSON 报告。检查出现 FAIL、ALERT 或 ERROR 时退出码为 1，命令参数错误为 2。REVIEW 需要人工处理。评分程序读取人工评分表，不能替代证据复核。
