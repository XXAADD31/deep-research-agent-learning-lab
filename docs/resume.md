# Resume material

## 中文项目描述

**Deep Research Agent｜个人项目｜Python / FastAPI / OpenAI / Tavily / LangGraph**

- 从零实现带预算约束的研究工作流：问题规划、并行检索、URL 规范化去重、一次缺口反思与带引用报告，使用 Pydantic 保持证据来源链路。
- 通过供应商接口和 Fake Provider 建立确定性单元/集成测试，覆盖无结果、超时、非法结构化输出、限流、任务过期和提示注入文本。
- 使用 FastAPI、后台任务与 SSE 实现实时进度网页；为公共 Demo 增加并发、单 IP 次数、超时和输出上限，并配置 GitHub Actions 与 Render。
- 建立 20 题中英文评测集，跟踪成功率、引用有效性、来源覆盖/多样性、延迟，并以人工审查验证引用是否支持核心结论。

## English project summary

Built an evidence-grounded Deep Research Agent with bounded planning, concurrent retrieval,
canonical URL deduplication, one-pass reflection, and citation-preserving reports. Added deterministic
provider fakes, FastAPI/SSE delivery, public-demo limits, CI, Render configuration, and a bilingual
20-question evaluation set with both automatic and manual review criteria.

## 面试讲述结构

按“问题 → 约束 → 架构 → 最难失败 → 验证证据 → 已知限制 → 下一步”讲述，避免把框架名称
当成项目价值。真实评测数字完成后，再把量化结果补进简历；不要填写未经验证的提升百分比。
