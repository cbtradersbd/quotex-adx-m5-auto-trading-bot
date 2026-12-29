"""
Constant-Time Cryptographic Webhook Envelope Verifier.

Validates `X-ADX-Signature: t=<unix>,v1=<hex>` headers with replay-window
enforcement to prevent forged or replayed signal injection.
"""

from __future__ import annotations

import hashlib
import hmac
import time


def verify_webhook_envelope(
    raw_payload: bytes,
    signature_header: str,
    signing_secret: str,
    max_skew_seconds: int = 300,
) -> bool:
    """Return True iff the envelope HMAC-SHA256 matches within the replay window."""
    if not signature_header or not signing_secret:
        return False

    kv = {}
    for token in signature_header.split(","):
        if "=" in token:
            k, v = token.strip().split("=", 1)
            kv[k.strip()] = v.strip()

    ts_raw, sig_hex = kv.get("t"), kv.get("v1")
    if not ts_raw or not sig_hex:
        return False

    try:
        ts_int = int(ts_raw)
    except ValueError:
        return False

    if abs(time.time() - ts_int) > max_skew_seconds:
        return False

    canonical = f"{ts_int}.".encode("utf-8") + raw_payload
    expected = hmac.new(signing_secret.encode("utf-8"), canonical, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, sig_hex)
