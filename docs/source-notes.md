# Source reading notes

## Reproduction method

For every upstream module:

1. Run the smallest upstream example.
2. Draw its input, state, tools, loop, output, and failure path.
3. Re-type the behavior in a smaller local module; do not copy whole files.
4. Add deterministic tests before connecting a paid model.
5. Add one personal extension and record why it exists.
6. Close the source and explain the design from memory.

## Observations

### Hello-Agents

Useful for the progression from LLM calls to ReAct, Plan-and-Solve, Reflection, memory, protocols and
complete cases. Because its checkout uses CC BY-NC-SA 4.0, treat it as teaching material and avoid
copying chapter text or code into a commercial portfolio.

### OpenAI Agents SDK

The SDK turns tools, guardrails, handoffs and traces into explicit framework concepts. Week 3 keeps
the SDK at the example layer; the capstone retains independent provider and business interfaces.

### Open Deep Research

The valuable ideas are separate model roles, structured outputs, configurable search and an actual
evaluation set. The complete upstream system is intentionally not reproduced in eight weeks.

### GPT Researcher

Its planner → execution agents → publisher split is easy to explain in interviews. The capstone uses
the same responsibility split without importing its application or frontend.

Exact commits and licenses are recorded in `THIRD_PARTY.md`.
