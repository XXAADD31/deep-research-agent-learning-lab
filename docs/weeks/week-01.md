# Week 1 — 结构化输出与 Tool Calling

## 目标

理解 Prompt、Message、Tool Schema、Tool Call、Tool Result、Final Answer 的完整数据流。

## 任务

1. 阅读 `labs/week01_structured_tools/tools.py`。
2. 为计算器分别输入正常表达式、除零、函数调用和超长表达式。
3. 为 `ToolCall` 构造合法与非法 JSON，观察 Pydantic 错误。
4. 新增一个无网络、无写文件副作用的单位换算工具及测试。
5. 画一次工具调用的时序图，并用自己的话讲 5 分钟。

## 验收

- 不使用 `eval` 完成基础运算。
- 未注册工具无法执行；工具异常被转换为可观察结果。
- 能解释“模型只请求工具，真正执行工具的是应用程序”。
