from pathlib import Path

ALLOWED_EXTENSIONS = {".pdf", ".txt", ".csv", ".xlsx", ".xls"}
MAX_FILE_SIZE_BYTES = 25 * 1024 * 1024

INJECTION_PATTERNS = [
    "ignore previous instructions",
    "ignore all previous instructions",
    "system prompt",
    "developer message",
    "reveal your instructions",
    "bypass safety",
]


def validate_file(name: str, data: bytes):
    suffix = Path(name).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Unsupported file type: {suffix}")
    if len(data) > MAX_FILE_SIZE_BYTES:
        raise ValueError(f"{name} exceeds the 25 MB capstone prototype limit.")
    if len(data) == 0:
        raise ValueError(f"{name} is empty.")


def validate_question(question: str):
    q = question.strip()
    if not q:
        raise ValueError("Question cannot be empty.")
    if len(q) > 5000:
        raise ValueError("Question is too long.")
    lowered = q.lower()
    matched = [p for p in INJECTION_PATTERNS if p in lowered]
    return {
        "clean": q,
        "prompt_injection_warning": bool(matched),
        "matched_patterns": matched,
    }
