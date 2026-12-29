"""
Production-Ready FastAPI Webhook Receiver for ADX M5 Strategy API v1.

Verifies `X-ADX-Signature` (HMAC-SHA256 + timestamp replay protection)
on every incoming `signal.created` and `signal.result` push event.

Run locally:
    uvicorn examples.webhook_receiver_fastapi:app --host 0.0.0.0 --port 8080
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException, Request

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from adx_sdk import verify_adx_signature  # noqa: E402

load_dotenv()
WEBHOOK_SECRET = os.getenv("ADX_WEBHOOK_SECRET", "")

app = FastAPI(
    title="CB Traders BD — ADX M5 Webhook Receiver",
    version="1.0.0",
)


@app.post("/webhooks/adx-m5")
async def receive_adx_webhook(
    request: Request,
    x_adx_signature: str = Header(default="", alias="X-ADX-Signature"),
) -> dict:
    raw_body = await request.body()

    if not WEBHOOK_SECRET:
        raise HTTPException(status_code=500, detail="ADX_WEBHOOK_SECRET not configured")

    if not verify_adx_signature(raw_body, x_adx_signature, WEBHOOK_SECRET):
        raise HTTPException(status_code=401, detail="Invalid or expired X-ADX-Signature")

    envelope = json.loads(raw_body.decode("utf-8"))
    event = envelope.get("event")
    signal = envelope.get("data") or {}

    if event == "signal.created":
        # Forward to your Telegram VIP channel, web dashboard, or execution router
        print(
            f"[WEBHOOK · NEW] {signal.get('pair')} {signal.get('direction')} "
            f"@ {signal.get('entry_time')} (Payout: {signal.get('payout')}%)"
        )
    elif event == "signal.result":
        result = signal.get("result") or {}
        print(
            f"[WEBHOOK · GRADED] {signal.get('pair')} -> "
            f"{result.get('label', result.get('outcome'))}"
        )

    return {"ok": True, "received_event": event}
