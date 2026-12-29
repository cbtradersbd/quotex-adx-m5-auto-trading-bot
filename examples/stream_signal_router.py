"""
Event-Driven ADX M5 Signal API v1 Stream Router.

Connects to the licensed `/api/v1/signals/stream` SSE channel and routes
incoming `signal.created` and `signal.result` envelopes through an async
DAG pipeline for Telegram VIP rooms, custom web apps, or custom bots.
"""

from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path
from typing import Any, Dict

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover
    def load_dotenv() -> bool:
        return False

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from adx_core.kernel import AsyncDAGPipeline, PipelineStage, StageContext
from adx_core.protocol import SignalStreamTransport


class DeduplicationStage(PipelineStage[Dict[str, Any]]):
    name = "deduplication_gate"

    def __init__(self) -> None:
        self._seen: set[str] = set()

    async def process(self, payload: Dict[str, Any], ctx: StageContext) -> Dict[str, Any] | None:
        sig_id = f"{payload.get('_event')}:{payload.get('id', '')}"
        if sig_id in self._seen:
            return None
        self._seen.add(sig_id)
        return payload


class DispatchStage(PipelineStage[Dict[str, Any]]):
    name = "downstream_dispatcher"

    async def process(self, payload: Dict[str, Any], ctx: StageContext) -> Dict[str, Any] | None:
        ev = payload.get("_event")
        if ev == "signal.created":
            print(
                f"[{ctx.trace_id}] NEW M5 SIGNAL | {payload.get('pair')} "
                f"{payload.get('direction')} @ {payload.get('entry_time')} "
                f"(Payout {payload.get('payout')}%)"
            )
        elif ev == "signal.result":
            res = payload.get("result") or {}
            print(
                f"[{ctx.trace_id}] BROKER GRADED | {payload.get('pair')} -> "
                f"{res.get('label', res.get('outcome'))}"
            )
        return payload


def main() -> None:
    load_dotenv()
    endpoint = os.getenv("ADX_API_BASE_URL", "")
    api_key = os.getenv("ADX_API_KEY", "")

    if not endpoint or not api_key or "your_licensed_key" in api_key:
        print(
            "[!] Configure ADX_API_BASE_URL and ADX_API_KEY (adx_live_*) in .env.\n"
            "    Request commercial API access via Telegram: https://t.me/YouKnowWho_am"
        )
        return

    pipeline = AsyncDAGPipeline([DeduplicationStage(), DispatchStage()])
    transport = SignalStreamTransport(endpoint=endpoint, api_key=api_key)

    print("[+] Subscribed to ADX M5 Signal API v1 live stream...")
    for event_name, data in transport.subscribe_sse():
        if isinstance(data, dict):
            data["_event"] = event_name
            asyncio.run(pipeline.execute(data))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[*] Signal router shut down cleanly.")
