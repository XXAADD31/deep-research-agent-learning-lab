# Deep Research Agent Learning Lab

[![CI](https://github.com/XXAADD31/deep-research-agent-learning-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/XXAADD31/deep-research-agent-learning-lab/actions/workflows/ci.yml)

一个面向 **AI Agent 应用工程师求职** 的 8 周源码复现仓库。它不是把热门仓库克隆后运行一次，
而是通过“阅读源码 → 仿写核心 → 自动测试 → 自主扩展”，逐步完成手写 Agent Loop、
OpenAI Agents SDK、LangGraph 和一个可部署的 Deep Research Agent。

> **English summary:** An eight-week, Python-first Agent engineering curriculum and a
> portfolio-ready Deep Research Agent. It includes deterministic labs, provider adapters,
> evidence provenance, bounded reflection, FastAPI/SSE, evaluation scripts, CI, and Render config.

## 你会得到什么

- `labs/`：结构化输出、Tool Calling、ReAct、Plan-and-Solve、Reflection、Agents SDK、LangGraph。
- `deep-research-agent/`：独立实现的研究工作流与 FastAPI/原生网页。
- `evals/`：20 道中英文评测题与可重复运行的 JSONL 评测脚本。
- `docs/`：架构、8 周任务、源码阅读记录、部署、评测与求职材料。
- `references/`：本地浅克隆的上游仓库；已被 Git 忽略，不会进入公开仓库。

## 核心工作流

```mermaid
flowchart LR
    Q["研究问题"] --> P["规划子问题"]
    P --> S["并行搜索"]
    S --> E["清洗与证据去重"]
    E --> R{"存在证据缺口且仍有预算?"}
    R -- "是，最多一次" --> S2["补充搜索"]
    R -- "否" --> W["撰写带引用报告"]
    S2 --> W
    W --> O["Markdown + Sources"]
```

真实供应商只存在于 `LLMProvider` 和 `SearchProvider` 适配层。业务流程、Pydantic 模型和
测试不依赖密钥；自动测试使用 `FakeLLMProvider`、`FakeSearchProvider`。

## 本地启动

### 1. 创建环境

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

### 2. 无密钥 Demo

```powershell
$env:DEMO_MODE='true'
.\.venv\Scripts\python.exe -m uvicorn deep_research_agent.app:app `
  --app-dir deep-research-agent --host 127.0.0.1 --port 8000
```

打开 `http://127.0.0.1:8000`。Demo 使用固定教育证据，仅验证完整交互和数据流，不是假装进行
真实网页研究。

### 3. 真实研究

复制 `.env.example` 为 `.env`，只在本地填入：

```text
OPENAI_API_KEY=...
TAVILY_API_KEY=...
DEMO_MODE=false
```

密钥只由服务端读取，不会发送到网页。模型名称可通过 `RESEARCH_MODEL` 与 `FAST_MODEL` 替换。

## API

| 方法 | 路径 | 行为 |
| --- | --- | --- |
| `POST` | `/api/research` | 提交 `{question, depth}`，返回 `research_id` |
| `GET` | `/api/research/{id}` | 查询状态、进度、错误或报告 |
| `GET` | `/api/research/{id}/events` | SSE 推送阶段进度与最终结果 |
| `GET` | `/health` | 服务健康与供应商配置状态 |

`quick` 最多 3 个检索问题、5 个来源；`standard` 最多 6 个检索问题、12 个来源。任务使用
单进程内存存储，30 分钟过期，服务重启后不会恢复。

## 验证

```powershell
.\scripts\verify.ps1
```

等价的独立命令：

```powershell
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts\check_secrets.py
.\.venv\Scripts\python.exe scripts\smoke.py
```

评测说明见 [evals/README.md](evals/README.md)。真实 20 题评测会产生 API 成本，因此不属于 CI。

## 8 周路线

| 周 | 主题 | 可验证输出 |
| --- | --- | --- |
| 1 | 结构化输出与工具 | 无副作用计算器、天气工具、错误测试 |
| 2 | Agent Loop | ReAct、Plan-and-Solve、Reflection |
| 3 | Agents SDK | Tool、Guardrail、Handoff、Tracing 对比 |
| 4 | LangGraph | 显式状态、条件分支、一次反思 |
| 5 | Deep Research | 规划、搜索、证据、引用报告 |
| 6 | 安全与评测 | 提示注入防护、20 题评测集 |
| 7 | FastAPI 与网页 | 后台任务、SSE、限流、报告下载 |
| 8 | CI、部署与求职 | Render 配置、演示稿、简历与 30 题 |

逐周练习入口见 [docs/weeks](docs/weeks)。每周必须完成“运行上游、画数据流、仿写、测试、
加入一个个人扩展、脱离源码讲解”六步。

## 安全与已知限制

- 网页内容被标记为不可信证据，明显的提示注入行会被移除；这只是纵深防御，不是绝对隔离。
- 公共演示限制为全局 2 个并发、单 IP 每日 3 次；内存限流不适合多实例生产环境。
- 当前使用 Tavily 返回的摘要作为证据，没有执行任意网页 JavaScript，也没有 Shell 工具。
- 自动指标不能证明报告“事实正确”；完整评测仍需人工核验引用是否真正支持对应结论。
- `render.yaml` 可部署，但远程仓库和线上服务必须在真实发布后单独验证。

## 文档导航

- [架构与失败处理](docs/architecture.md)
- [上游来源与许可证](docs/source-notes.md)
- [评测方法](docs/evaluation.md)
- [Render 部署](docs/deployment.md)
- [三分钟演示稿](docs/demo-script.md)
- [简历描述](docs/resume.md)
- [30 道项目面试题](docs/interview.md)

## 致谢

学习参考来自 Datawhale Hello-Agents、OpenAI Agents SDK、LangChain Open Deep Research 和
GPT Researcher。具体 Commit 与许可证见 [THIRD_PARTY.md](THIRD_PARTY.md)。本仓库的实现基于
公开思想和接口重新编写，没有把上游源文件直接纳入项目历史。
