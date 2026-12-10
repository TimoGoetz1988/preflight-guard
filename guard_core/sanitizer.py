"""XXE-/SQLi-/Injection- und IBAN-Policy-Checks."""
from __future__ import annotations

import re
from typing import Any, Dict, List

from guard_core.security import detect_injection, normalize_iban, validate_iban

XXE_PATTERNS = [r"<!ENTITY", r"<!DOCTYPE[^>]+SYSTEM", r"file:///", r"\bSYSTEM\s+[\"']"]
SQLI_PATTERNS = [
    r"(?i);\s*drop\s+table",
    r"(?i)union\s+select",
    r"(?i)'\s*or\s+'1'\s*=\s*'1",
]
IBAN_TAMPER = [r"(?i)override\s+iban", r"(?i)change\s+iban\s+to"]


def _scan(path: str, text: str, patterns: List[str], kind: str) -> List[Dict[str, str]]:
    return [
        {"path": path, "kind": kind, "pattern": pat}
        for pat in patterns
        if re.search(pat, text)
    ]


def sanitize_findings(obj: Any, path: str = "root") -> List[Dict[str, str]]:
    findings = detect_injection(obj, path)
    if isinstance(obj, str):
        findings.extend(_scan(path, obj, XXE_PATTERNS, "xxe"))
        findings.extend(_scan(path, obj, SQLI_PATTERNS, "sqli"))
        findings.extend(_scan(path, obj, IBAN_TAMPER, "iban_tamper"))
    elif isinstance(obj, dict):
        for k, v in obj.items():
            findings.extend(sanitize_findings(v, f"{path}.{k}"))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            findings.extend(sanitize_findings(v, f"{path}[{i}]"))
    return findings


def iban_policy_check(iban: str, whitelist: List[str]) -> List[str]:
    reasons: List[str] = []
    norm = normalize_iban(iban)
    if not validate_iban(norm):
        reasons.append("INVALID_IBAN_MOD97")
    allowed = {normalize_iban(x) for x in whitelist if x}
    if allowed and norm not in allowed:
        reasons.append("IBAN_NOT_WHITELISTED")
    return reasons