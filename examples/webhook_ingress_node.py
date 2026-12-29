"""
Cryptographic FastAPI Webhook Ingress Node for ADX M5 Signal API v1.

Verifies `X-ADX-Signature` (`HMAC-SHA256` with timestamp replay guard) on every
outbound push event from the CB Traders BD ADX M5 Signal Engine.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException, Request

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover
    def load_dotenv() -> bool:
        return False

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from adx_core.vault import verify_webhook_envelope

load_dotenv()
SIGNING_SECRET = os.getenv("ADX_WEBHOOK_SECRET", "")

app = FastAPI(title="CB Traders BD · ADX M5 Webhook Ingress Node", version="2.4.0")


@app.post("/ingress/adx-m5")
async def handle_signed_webhook(
    request: Request,
    x_adx_signature: str = Header(default="", alias="X-ADX-Signature"),
) -> dict:
    raw = await request.body()
    if not SIGNING_SECRET:
        raise HTTPException(status_code=500, detail="ADX_WEBHOOK_SECRET is not configured")
    if not verify_webhook_envelope(raw, x_adx_signature, SIGNING_SECRET):
        raise HTTPException(status_code=401, detail="Invalid or expired cryptographic signature")

    envelope = json.loads(raw.decode("utf-8"))
    return {"ok": True, "event": envelope.get("event"), "verified": True}
