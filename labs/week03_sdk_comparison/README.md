# Week 3 — OpenAI Agents SDK 对比

本周把 Week 2 的手写循环与 SDK 提供的运行器进行对比。示例覆盖：

- `Agent`：指令、工具、Guardrail 和 Handoff 的组合边界。
- `@function_tool`：从 Python 签名生成工具 Schema。
- `@input_guardrail`：在工作流入口阻止疑似密钥文本。
- `handoffs`：把对话控制权交给数学或 Agent 概念专家。
- `trace()` 与 `RunConfig`：为一次工作流设置名称，并关闭敏感内容追踪。

运行真实示例前设置 `OPENAI_API_KEY`，然后调用 `run_example()`。单元测试只构造
Agent 并验证本地 Schema，不产生模型费用。

## 与手写循环的结论

| 维度 | 手写框架 | Agents SDK |
| --- | --- | --- |
| 控制流 | 完全显式，适合学习 | Runner 负责循环与工具调用 |
| 工具 Schema | 自己维护 | 从类型注解和 docstring 生成 |
| Guardrail | 必须自行约定时机 | 入口、出口、工具边界均有扩展点 |
| Handoff | 自己传递上下文 | SDK 把 Handoff 暴露为模型工具 |
| Tracing | 自行记录 | 内建 Trace/Span |
| 可替换性 | 高 | 业务代码若直接依赖 SDK，迁移成本更高 |

因此，最终项目只在供应商适配层依赖 OpenAI SDK；研究状态、证据模型和业务流程保持独立。
