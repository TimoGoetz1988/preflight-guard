from guard_core.math_check import verify_invoice_sums


def test_header_tamper_detected():
    payload = {
        "net_amount": "100.00",
        "tax_amount": "19.00",
        "gross_amount": "200.00",
        "line_items": [{"net_amount": "100.00", "tax_amount": "19.00"}],
    }
    errs = verify_invoice_sums(payload)
    assert any("HEADER_SUM_MISMATCH" in e for e in errs)


def test_consistent_sums():
    payload = {
        "net_amount": "100.00",
        "tax_amount": "19.00",
        "gross_amount": "119.00",
        "line_items": [{"net_amount": "100.00", "tax_amount": "19.00"}],
    }
    assert verify_invoice_sums(payload) == []