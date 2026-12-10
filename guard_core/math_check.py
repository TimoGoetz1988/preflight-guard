"""Finanzsummen nur mit Decimal (EN 16931-Rundung 0.01)."""
from __future__ import annotations

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any, Dict, List


def _q(value: Any) -> Decimal:
    try:
        return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"Ungültiger Betrag: {value}") from exc


def verify_invoice_sums(payload: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
    net = _q(payload["net_amount"])
    tax = _q(payload["tax_amount"])
    gross = _q(payload["gross_amount"])
    if net + tax != gross:
        errors.append(f"HEADER_SUM_MISMATCH:{net}+{tax}!={gross}")
    lines = payload.get("line_items") or []
    lines_net = sum((_q(i["net_amount"]) for i in lines), Decimal("0.00"))
    lines_tax = sum((_q(i["tax_amount"]) for i in lines), Decimal("0.00"))
    if lines_net != net or lines_tax != tax:
        errors.append(f"LINE_SUM_MISMATCH:lines=({lines_net},{lines_tax})")
    return errors