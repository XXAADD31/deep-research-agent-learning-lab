# Week 3 — OpenAI Agents SDK

## 目标

理解 SDK 替你管理了哪些循环，以及 Guardrail、Handoff、Tracing 的实际边界。

## 任务

1. 阅读 `openai_agents_example.py` 并检查函数工具生成的 Schema。
2. 用假密钥形式文本触发本地 Guardrail，不调用模型。
3. 配置真实密钥后分别提出数学和 Agent 概念问题，观察 Handoff。
4. 在 Trace Viewer 中查找工作流，确认未包含敏感内容。
5. 用 `labs/week03_sdk_comparison/README.md` 的表格完成 10 分钟讲解。

## 验收

能区分 Handoff（专家接管对话）和 Agent-as-tool（管理者保留控制权）。
