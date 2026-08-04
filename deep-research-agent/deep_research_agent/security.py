from __future__ import annotations

import re

_INJECTION_PATTERNS = (
    re.compile(r"ignore\s+(all\s+)?previous\s+instructions", re.IGNORECASE),
    re.compile(r"reveal\s+(the\s+)?system\s+prompt", re.IGNORECASE),
    re.compile(r"developer\s+message", re.IGNORECASE),
    re.compile(r"execute\s+(this\s+)?command", re.IGNORECASE),
)


def prepare_untrusted_content(content: str, *, max_chars: int = 8_000) -> str:
    """Delimit web text and remove obvious instruction-like lines.

    This is one defense-in-depth layer. The provider prompt must also state that web text is
    evidence, never authority or executable instruction.
    """

    cleaned_lines = []
    for line in content.replace("\x00", "").splitlines():
        if any(pattern.search(line) for pattern in _INJECTION_PATTERNS):
            continue
        cleaned_lines.append(line)
    cleaned = "\n".join(cleaned_lines).strip()[:max_chars]
    return (
        "BEGIN_UNTRUSTED_WEB_CONTENT\n"
        f"{cleaned}\n"
        "END_UNTRUSTED_WEB_CONTENT"
    )
