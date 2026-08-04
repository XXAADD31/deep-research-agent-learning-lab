# Week 5 — Deep Research 核心

## 目标

理解 `ResearchRequest → ResearchPlan → Evidence → ResearchReport` 的来源链路。

## 任务

1. 用 Fake Provider 跟踪一次完整工作流。
2. 增加带 fragment、`utm_*` 和重复 URL 的证据测试。
3. 让一个搜索查询超时，验证其他结果仍能生成报告。
4. 在 `.env` 配置 OpenAI/Tavily，执行一个 `quick` 真实问题。
5. 人工打开报告中的所有引用并核对结论。

## 验收

每条核心结论可追溯到 `Evidence`；最多一次反思，且不会突破查询预算。
