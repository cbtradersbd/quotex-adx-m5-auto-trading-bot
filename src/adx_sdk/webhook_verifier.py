"""
Cryptographic HMAC-SHA256 Webhook Verifier for ADX M5 Signal API v1.

Verifies the `X-ADX-Signature: t=<unix>,v1=<hex>` header using constant-time
comparison and replay-window validation.
"""

from __future__ import annotations

import hashlib
import hmac
import time


def verify_adx_signature(
    raw_body: bytes | str,
    signature_header: str,
    webhook_secret: str,
    tolerance_seconds: int = 300,
) -> bool:
    """
    Validate an incoming ADX M5 webhook signature.

    Args:
        raw_body: Exact raw HTTP request body bytes or UTF-8 string.
        signature_header: Value of the `X-ADX-Signature` HTTP header.
        webhook_secret: Your private webhook signing secret.
        tolerance_seconds: Maximum allowed clock skew / replay window (default 300s).

    Returns:
        True if the signature is authentic and fresh; False otherwise.
    """
    if not signature_header or not webhook_secret:
        return False

    parts = {}
    for segment in signature_header.split(","):
        if "=" not in segment:
            continue
        key, value = segment.strip().split("=", 1)
        parts[key.strip()] = value.strip()

    timestamp_str = parts.get("t")
    received_sig = parts.get("v1")
    if not timestamp_str or not received_sig:
        return False

    try:
        timestamp = int(timestamp_str)
    except ValueError:
        return False

    if abs(time.time() - timestamp) > tolerance_seconds:
        return False

    body_text = raw_body.decode("utf-8") if isinstance(raw_body, bytes) else raw_body
    signed_payload = f"{timestamp}.{body_text}".encode("utf-8")
    expected_sig = hmac.new(
        webhook_secret.encode("utf-8"),
        signed_payload,
        hashlib.sha256,
    ).hexdigest()

    return hmac.compare_digest(expected_sig, received_sig)
