"""HMAC-SHA256 und 60s Replay-Fenster."""
from __future__ import annotations

import hashlib
import hmac
import time
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class HmacVerdict:
    ok: bool
    reason: Optional[str] = None


def verify_hmac(
    secret: bytes,
    timestamp_header: str,
    signature_header: str,
    raw_body: bytes,
    *,
    max_skew_seconds: int = 60,
    now: Optional[float] = None,
) -> HmacVerdict:
    if not secret:
        return HmacVerdict(False, "MISSING_SECRET")
    try:
        ts = int(timestamp_header.strip())
    except (TypeError, ValueError):
        return HmacVerdict(False, "INVALID_TIMESTAMP")
    clock = now if now is not None else time.time()
    if abs(clock - ts) > max_skew_seconds:
        return HmacVerdict(False, "TIMESTAMP_OUT_OF_WINDOW")
    message = f"{ts}.".encode("ascii") + raw_body
    expected = hmac.new(secret, message, hashlib.sha256).hexdigest()
    provided = (signature_header or "").strip().lower()
    if not provided:
        return HmacVerdict(False, "MISSING_SIGNATURE")
    if not hmac.compare_digest(expected, provided):
        return HmacVerdict(False, "SIGNATURE_MISMATCH")
    return HmacVerdict(True)