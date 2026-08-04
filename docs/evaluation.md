# Evaluation methodology

## Two gates

- **Quick regression:** first 5 questions after meaningful workflow or prompt changes.
- **Release candidate:** all 20 questions before a public demo update.

Every result records question ID, category, language, model IDs, timestamp, success, duration,
query count, sources, report, and automatic metrics.

## Metrics

- **Task success rate:** the workflow completed and produced a report.
- **Citation validity:** cited numeric IDs exist in the attached source list.
- **Source coverage:** how many attached sources are referenced in the report.
- **Source diversity:** count of distinct source domains.
- **Latency:** wall-clock workflow time.
- **Cost:** intentionally `null` until provider token accounting and current prices are configured.
- **Core-claim coverage:** intentionally manual; a reviewer checks whether each important claim is
  supported by the cited source, not merely whether a citation marker exists.

## Manual review rubric

Score each dimension 0–2: question coverage, factual support, citation alignment, source quality,
uncertainty disclosure, and readability. Record the reviewer and date. Do not use the same model as
the only judge of its own answer.

## Current baseline

No real-provider baseline is committed yet because no API credentials were supplied in this run.
The credential-free demo is suitable only for pipeline verification. Run `scripts/run_eval.py --full`
after configuring providers, then summarize the reviewed results here without committing secrets or
raw sensitive prompts.
