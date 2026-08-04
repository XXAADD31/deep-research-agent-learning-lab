# Project Memory

## Goal

Build an eight-week, Chinese-first AI Agent reproduction curriculum and a portfolio-ready
Deep Research Agent in this repository.

## Stable boundaries

- Python 3.13.5, `venv + pip`; no Docker or `uv` in the first iteration.
- Original work lives in `labs/` and `deep-research-agent/`.
- Upstream repositories live only in ignored `references/`; record URL, commit, and license.
- The capstone uses FastAPI plus native HTML/CSS/JavaScript and deploys to Render.
- External model/search providers sit behind interfaces so tests use deterministic fakes.
- Real secrets belong only in `.env` or deployment secrets and must never enter Git or logs.
- Public demo limits: two concurrent jobs, three requests per IP per day, 30-minute job TTL.

## Architecture

The research workflow is:

`plan -> parallel search -> evidence normalization -> optional one-pass reflection -> report`

Pydantic models define requests, plans, evidence, state, reports, and job status. FastAPI exposes
job submission, polling, SSE progress, and health endpoints. Jobs are intentionally in-memory.

## Verification contract

- `python -m pytest`
- `python -m ruff check .`
- Local HTTP smoke through the FastAPI application
- Five-question quick evaluation before a full 20-question evaluation
