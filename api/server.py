"""FastAPI: /validate, /health/live, /health/ready."""
from __future__ import annotations

import os
import uuid
from pathlib import Path
from typing import Any, Dict

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from guard_core.hmac_auth import verify_hmac
from guard_core.math_check import verify_invoice_sums
from guard_core.policy_engine import apply_strict_finance, load_policy
from guard_core.sanitizer import iban_policy_check, sanitize_findings
from guard_core.schemas.base import ValidateInvoiceRequest

POLICY_DIR = Path(os.environ.get("GUARD_POLICY_DIR", Path(__file__).resolve().parents[1] / "policies"))
READY_FLAG = Path(os.environ.get("GUARD_READY_PATH", "/tmp/guard_ready"))

app = FastAPI(title="preflight-guard", version="0.1.0")


def _secret() -> bytes:
    raw = os.environ.get("HMAC_SHARED_SECRET", "")
    return raw.encode("utf-8")


def _quarantine(status: int, trace_id: str, detail: str) -> JSONResponse:
    return JSONResponse(
        status_code=status,
        content={"status": "QUARANTINE", "quarantined": True, "trace_id": trace_id, "detail": detail},
    )


@app.post("/validate")
async def validate(request: Request) -> JSONResponse:
    trace_id = str(uuid.uuid4())
    raw = await request.body()
    ts = request.headers.get("X-Timestamp", "")
    sig = request.headers.get("X-Signature-256", "")
    hmac_v = verify_hmac(_secret(), ts, sig, raw)
    if not hmac_v.ok:
        return _quarantine(401, trace_id, hmac_v.reason or "HMAC_FAIL")

    try:
        import json

        data = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return _quarantine(422, trace_id, "INVALID_JSON")

    inj = sanitize_findings(data)
    if inj:
        return _quarantine(422, trace_id, f"INJECTION:{inj[0].get('kind')}")

    try:
        model = ValidateInvoiceRequest.model_validate(data)
        payload: Dict[str, Any] = model.model_dump()
    except ValidationError as exc:
        return _quarantine(422, trace_id, str(exc.errors()[0]["msg"]))

    finance_policy = load_policy(POLICY_DIR / "strict_finance.yaml")
    reasons = apply_strict_finance(payload, finance_policy)
    reasons.extend(verify_invoice_sums(payload))
    reasons.extend(
        iban_policy_check(
            payload["supplier_iban"],
            finance_policy.get("iban_whitelist") or [],
        )
    )
    if reasons:
        return _quarantine(422, trace_id, ";".join(reasons))

    return JSONResponse({"status": "VERIFIED", "trace_id": trace_id})


@app.get("/health/live")
async def health_live() -> Dict[str, str]:
    return {"status": "alive"}


@app.get("/health/ready")
async def health_ready() -> JSONResponse:
    checks = {
        "policies": (POLICY_DIR / "strict_finance.yaml").is_file(),
        "writable": READY_FLAG.parent.exists(),
    }
    if all(checks.values()):
        try:
            READY_FLAG.touch(exist_ok=True)
        except OSError:
            return JSONResponse(status_code=503, content={"status": "not_ready", "checks": checks})
        return JSONResponse({"status": "ready", "checks": checks})
    return JSONResponse(status_code=503, content={"status": "not_ready", "checks": checks})