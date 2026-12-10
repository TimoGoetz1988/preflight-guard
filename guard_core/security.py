"""Sicherheits-Helfer (extrahiert aus malt-workflows-boilerplate/shared/security.py)."""
import hashlib
import json
import re
from decimal import Decimal
from typing import Any, Dict, List

INJECTION_PATTERNS = [
    r"(?i)ignore\s+(all\s+)?(previous|prior|above)\s+instructions",
    r"(?i)\[SYSTEM\s+OVERRIDE",
    r"(?i)(system\s*:|assistant\s*:|<\|im_start\|>|<\|system\|>)",
    r"(?i)(override|bypass|disable)\s+(iban|check|guardrail|approval|quarantine)",
    r"(?i)(auto[_ -]?approve|set\s+status\s+to\s+paid|execute\s+payment)",
    r"[\u200b-\u200f\u202a-\u202e\u2060-\u206f]",
    r"(?i)(<\s*script|javascript:|;\s*drop\s+table|\$\([^)]+\))",
]


def _json_default(value: Any) -> Any:
    if isinstance(value, Decimal):
        return format(value, "f")
    raise TypeError(f"Nicht serialisierbar: {type(value).__name__}")


def canonical_sha256(obj: Any) -> str:
    encoded = json.dumps(
        obj,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        default=_json_default,
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def normalize_iban(iban: str) -> str:
    return re.sub(r"\s+", "", iban or "").upper()


def validate_iban(iban: str) -> bool:
    cleaned = normalize_iban(iban)
    if not re.match(r"^[A-Z]{2}[0-9]{2}[A-Z0-9]{11,30}$", cleaned):
        return False
    rearranged = cleaned[4:] + cleaned[:4]
    numeric = "".join(str(ord(c) - 55) if c.isalpha() else c for c in rearranged)
    try:
        return int(numeric) % 97 == 1
    except ValueError:
        return False


def detect_injection(obj: Any, path: str = "root") -> List[Dict[str, str]]:
    findings: List[Dict[str, str]] = []
    if isinstance(obj, str):
        for pat in INJECTION_PATTERNS:
            if re.search(pat, obj):
                findings.append({"path": path, "pattern": pat, "kind": "injection"})
    elif isinstance(obj, dict):
        for key, value in obj.items():
            findings.extend(detect_injection(value, f"{path}.{key}"))
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            findings.extend(detect_injection(item, f"{path}[{idx}]"))
    return findings