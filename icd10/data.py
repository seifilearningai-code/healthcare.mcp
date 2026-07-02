"""Loads the bundled ICD-10-CM billable code set and provides lookup/search."""

from pathlib import Path

from .chapters import chapter_for_code

DATA_PATH = Path(__file__).parent.parent / "data" / "icd10cm.tsv"

_by_code: dict[str, str] = {}
_entries: list[tuple[str, str]] = []


def _load():
    if _by_code:
        return
    with open(DATA_PATH, encoding="utf-8") as f:
        for line in f:
            code, _, desc = line.rstrip("\n").partition("\t")
            _by_code[code] = desc
            _entries.append((code, desc))


def lookup(code: str):
    _load()
    normalized = code.strip().upper()
    desc = _by_code.get(normalized)
    if desc is None:
        return None
    return {
        "code": normalized,
        "description": desc,
        "formatted": normalized,
        "chapter": chapter_for_code(normalized),
    }


def validate(code: str):
    _load()
    normalized = code.strip().upper()
    desc = _by_code.get(normalized)
    if desc is None:
        return {"code": normalized, "valid": False}
    return {
        "code": normalized,
        "valid": True,
        "description": desc,
        "chapter": chapter_for_code(normalized),
    }


def search(query: str, limit: int = 25):
    _load()
    limit = max(1, min(limit, 100))
    terms = query.strip().lower().split()
    if not terms:
        return []

    scored = []
    for code, desc in _entries:
        desc_lower = desc.lower()
        if not all(t in desc_lower for t in terms):
            continue
        # Rank exact/prefix phrase matches above scattered keyword matches.
        score = 0
        if desc_lower == query.strip().lower():
            score += 100
        if desc_lower.startswith(query.strip().lower()):
            score += 50
        score += sum(10 for t in terms if desc_lower.startswith(t))
        score -= len(desc)  # prefer shorter, more specific descriptions
        scored.append((score, code, desc))

    scored.sort(key=lambda row: row[0], reverse=True)
    return [
        {"code": code, "description": desc, "chapter": chapter_for_code(code)}
        for _, code, desc in scored[:limit]
    ]
