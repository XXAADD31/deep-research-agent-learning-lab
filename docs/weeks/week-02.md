# Week 2 — 手写 Agent Loop

## 目标

掌握 ReAct、Plan-and-Solve 与 Reflection 的状态、停止条件和成本差异。

## 任务

1. 跟踪 `ReActAgent.run()` 中每一次 decision 和 observation。
2. 删除最大步数保护并用 Fake Model 复现无限循环，然后恢复保护。
3. 为工具超时增加一个失败测试与最小实现。
4. 使用同一问题运行三种 Agent，记录步骤、工具调用和结果。
5. 不看源码重画 `LLM → Action → Tool → Observation → LLM`。

## 验收

全部确定性测试通过；能解释为什么 Reflection 不是“答案一定更好”的保证。
