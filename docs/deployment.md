# Render deployment runbook

## Preconditions

- Local `scripts/verify.ps1` passes.
- A public GitHub repository exists and contains no secrets.
- OpenAI and Tavily accounts have explicit usage/budget limits.
- `render.yaml` model names are confirmed available for the target account.

## Deploy

1. Push the verified `main` branch to GitHub.
2. In Render, create a Blueprint/Web Service from the repository.
3. Keep `OPENAI_API_KEY` and `TAVILY_API_KEY` as Render Secrets (`sync: false`).
4. Confirm build command `pip install -r requirements.txt`.
5. Confirm start command uses `--app-dir deep-research-agent` and `$PORT`.
6. Deploy the exact verified commit; record its SHA and Render deployment ID.

## Independent post-deploy checks

1. `GET /health` returns `status=ok` and `provider_ready=true`.
2. Submit one `quick` research job and follow SSE to completion.
3. Open every citation in the returned report.
4. Verify a fourth request from the same client receives 429.
5. Test a 390px viewport and a provider-failure path.
6. Inspect logs for accidental prompts, keys or provider payloads.

Do not call the application deployed until these checks pass against the real `onrender.com` URL.
