"""
Live SSE Signal Streamer & Bot Dispatcher Example.

Streams real-time ADX M5 signals from the CB Traders BD Signal API v1
without polling, handles automatic reconnection, and prints formatted
entry + MTG-1 + confirmed result events ready for Telegram or auto-execution.

Usage:
    cp .env.example .env
    python examples/stream_signals_bot.py
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover
    def load_dotenv() -> bool:
        return False

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from adx_sdk import ADXSignalClient  # noqa: E402


def format_signal_alert(sig: dict) -> str:
    mtg_times = (sig.get("martingale") or {}).get("step_times") or []
    mtg_str = mtg_times[0] if mtg_times else "None"
    arrow = "🟢 CALL (HIGHER)" if sig.get("direction") == "CALL" else "🔴 PUT (LOWER)"
    return (
        "\n==================================================\n"
        f"⚡ ADX M5 VERIFIED SIGNAL · {sig.get('pair')}\n"
        "==================================================\n"
        f"Direction : {arrow}\n"
        f"Market    : {str(sig.get('market', '')).upper()} | Payout: {sig.get('payout')}%\n"
        f"Timeframe : {sig.get('timeframe_label', 'M5')} ({sig.get('expiry_seconds', 300)}s)\n"
        f"Entry Time: {sig.get('entry_time')}\n"
        f"MTG-1 Step: {mtg_str}\n"
        f"Signal ID : {sig.get('id')}\n"
        "==================================================\n"
    )


def main() -> None:
    load_dotenv()
    base_url = os.getenv("ADX_API_BASE_URL", "")
    api_key = os.getenv("ADX_API_KEY", "")

    if not base_url or not api_key or "your_licensed_key" in api_key:
        print(
            "[!] Configure ADX_API_BASE_URL and ADX_API_KEY in your .env file.\n"
            "    Need a commercial ADX M5 API key or Dedicated Quotex Server?\n"
            "    Contact Telegram: https://t.me/YouKnowWho_am"
        )
        return

    client = ADXSignalClient(base_url=base_url, api_key=api_key)
    info = client.get_key_info()
    print(f"[+] Connected to ADX M5 Signal API v1 | Key: {info.get('name', 'Active')}")
    print("[+] Listening for real-time SSE events (Ctrl+C to exit)...\n")

    seen_ids: set[str] = set()
    for event_type, payload in client.stream_signals():
        if event_type == "ready":
            print("[✓] Stream authenticated and ready.")
        elif event_type == "signal.created":
            sig_id = str(payload.get("id", ""))
            if sig_id in seen_ids:
                continue
            seen_ids.add(sig_id)
            print(format_signal_alert(payload))
        elif event_type == "signal.result":
            res = payload.get("result") or {}
            print(
                f"[RESULT] {payload.get('pair')} | "
                f"{res.get('label', res.get('outcome'))} | ID: {payload.get('id')}"
            )
        elif event_type == "signal.unverified":
            print(f"[UNVERIFIED] {payload.get('pair')} | Broker candle confirmation unavailable")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[*] Stream stopped gracefully.")
