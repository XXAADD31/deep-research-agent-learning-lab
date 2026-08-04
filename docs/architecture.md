# Architecture and failure handling

## Boundaries

- **Web/API** validates requests, enforces demo limits, stores ephemeral job state, and streams events.
- **Workflow** owns research stages, budgets, concurrency, one-pass reflection, and report assembly.
- **Providers** translate the stable interfaces to OpenAI and Tavily.
- **Models** preserve provenance from every source through the final report.
- **Security** treats provider content as untrusted text, never executable instructions.

## Data flow

1. `ResearchRequest` trims and validates the question and selects a fixed `Depth` budget.
2. The LLM returns `ResearchPlan`; Pydantic rejects malformed or oversized plans.
3. Search queries run with a concurrency semaphore and individual timeout.
4. URLs are canonicalized by removing fragments and `utm_*`, then deduplicated.
5. One reflection query is allowed only while query budget remains.
6. Evidence is delimited as untrusted content and passed to report synthesis.
7. The final `ResearchReport` contains Markdown and the exact `Evidence` list used.

## Failure behavior

| Failure | Behavior |
| --- | --- |
| One search query times out | Keep other successful results |
| All searches fail or return nothing | Fail with `No usable evidence` |
| Model returns invalid JSON | Pydantic/provider error becomes a failed job |
| Overall timeout | Job becomes `failed` with a bounded public message |
| SSE disconnect | Job continues in memory; client may poll the status endpoint |
| Process restart | In-memory jobs disappear; API returns 404 |
| Daily limit exceeded | API returns 429 before starting work |
| Missing keys | Health remains available; research job fails with configuration guidance |

## Why not an unrestricted Agent loop?

Research cost, stopping conditions, citations, and partial failure are system invariants. Keeping them
in Python control flow makes them testable. Prompt text asks the model to perform bounded cognitive
work; it does not decide whether budgets or security controls apply.
