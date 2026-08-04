# Evaluation set

`questions.json` contains 20 Chinese and English questions across five categories. The first five
items form the low-cost quick regression; all 20 are the release-candidate evaluation.

Run in credential-free demo mode:

```powershell
$env:DEMO_MODE='true'
.\.venv\Scripts\python.exe scripts\run_eval.py --quick
```

Run against real providers only after setting `OPENAI_API_KEY` and `TAVILY_API_KEY` in `.env`:

```powershell
.\.venv\Scripts\python.exe scripts\run_eval.py --full
```

Generated JSONL files go to ignored `evals/results/`. Commit only reviewed aggregate reports, not
raw prompts or provider payloads that may contain sensitive information.
