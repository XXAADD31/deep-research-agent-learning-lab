# Project guidance

- Communicate learning explanations in Chinese while preserving code and technical identifiers.
- Keep original learning code in `labs/` and the product in `deep-research-agent/`.
- Treat `references/` as read-only upstream material; never commit it or copy large source blocks.
- Put provider-specific behavior behind interfaces and keep tests deterministic with fakes.
- Never print, commit, or place API keys in browser-delivered files.
- Run focused tests while iterating; before completion run `python -m pytest`,
  `python -m ruff check .`, `python scripts/check_secrets.py`, and the demo smoke test.
- Do not claim GitHub publication or Render deployment without checking the real remote URL.
