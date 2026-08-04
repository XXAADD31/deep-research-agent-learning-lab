from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED = {".git", ".venv", "references", "__pycache__", ".pytest_cache", ".ruff_cache"}
TEXT_SUFFIXES = {".py", ".md", ".json", ".yaml", ".yml", ".toml", ".html", ".css", ".js", ".ps1"}
PATTERNS = {
    "OpenAI-style key": re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
    "Private key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "Assigned secret": re.compile(
        r"(?im)^\s*['\"]?(api[_-]?key|token|password)['\"]?\s*[=:]\s*"
        r"['\"][^'\"]{12,}['\"]"
    ),
}


def main() -> None:
    findings: list[tuple[Path, str]] = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if any(part in EXCLUDED for part in path.relative_to(ROOT).parts):
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for name, pattern in PATTERNS.items():
            if pattern.search(text):
                findings.append((path.relative_to(ROOT), name))
    if findings:
        for path, name in findings:
            print(f"Potential {name}: {path}")
        raise SystemExit(1)
    print("Secret scan: PASS")


if __name__ == "__main__":
    main()
