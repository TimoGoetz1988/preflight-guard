"""Lädt YAML-Policies aus policies/ (Mount oder Paketpfad)."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

import yaml

FORBIDDEN_PROFILES = {"MINIMUM", "BASIC WL"}


def load_policy(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def apply_strict_finance(payload: Dict[str, Any], policy: Dict[str, Any]) -> List[str]:
    reasons: List[str] = []
    profile = str(payload.get("profile", "")).strip().upper()
    for forbidden in policy.get("forbidden_profiles", list(FORBIDDEN_PROFILES)):
        if profile == str(forbidden).upper():
            reasons.append(f"PROFILE_FORBIDDEN:{profile}")
    return reasons