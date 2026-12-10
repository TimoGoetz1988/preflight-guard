import hashlib
import hmac
import json
import time

from guard_core.hmac_auth import verify_hmac

SECRET = b"test-secret"


def _sign(body: bytes, ts: int) -> str:
    msg = f"{ts}.".encode() + body
    return hmac.new(SECRET, msg, hashlib.sha256).hexdigest()


def test_valid_hmac():
    body = b"{}"
    ts = int(time.time())
    sig = _sign(body, ts)
    assert verify_hmac(SECRET, str(ts), sig, body, now=float(ts)).ok


def test_replay_old_timestamp():
    body = b"{}"
    ts = int(time.time()) - 120
    sig = _sign(body, ts)
    assert not verify_hmac(SECRET, str(ts), sig, body, now=float(time.time())).ok


def test_tampered_body():
    body = json.dumps({"a": 1}).encode()
    ts = int(time.time())
    sig = _sign(body, ts)
    assert not verify_hmac(SECRET, str(ts), sig, body + b"x", now=float(ts)).ok