# Week 4 — LangGraph 与显式研究状态

`research_graph.py` 把最小研究过程拆成 `plan → search → reflect → supplement? → report`。
它不调用网络和模型，因此可以反复观察状态变化。

Deep Research 更适合显式图的原因：

1. 每个节点有清晰输入、输出和失败位置。
2. 条件分支、重试上限、并行检索和人工审批能够被测试。
3. 状态可以持久化或恢复，而无限 Agent Loop 容易隐藏停止条件。
4. 成本预算与最多一次反思可以成为图的不变量，而不是 Prompt 中的愿望。

最终项目使用同样的显式阶段设计，但核心工作流保持轻量 Python，以便学习者先理解控制流；
本实验用于掌握如何迁移到 LangGraph，而不是为了框架而框架。
