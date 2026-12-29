"""
Manual Signal Copy & Risk Guard Preview CLI.

Demonstrates:
  1. Previewing Safe, Balanced, and Recovery stake plans before launching
     a 24/7 Dedicated Quotex Server auto-trade session.
  2. Querying the latest verified ADX M5 signal and 7-day win-rate stats.

Usage:
    python examples/manual_signal_monitor.py
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover
    def load_dotenv() -> bool:
        return False

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from adx_sdk.risk_planner import RiskProfile, calculate_stake_plan  # noqa: E402


def preview_risk_profiles() -> None:
    presets = [
        RiskProfile(
            name="Safe",
            base_stake_usd=5,
            mtg_steps=0,
            stop_loss_usd=25,
            profit_target_usd=25,
            min_payout_pct=85,
            loss_recovery_mode="off",
        ),
        RiskProfile(
            name="Balanced",
            base_stake_usd=5,
            mtg_steps=1,
            mtg_multiplier=2.2,
            stop_loss_usd=50,
            profit_target_usd=50,
            min_payout_pct=80,
            loss_recovery_mode="off",
        ),
        RiskProfile(
            name="Recovery",
            base_stake_usd=5,
            mtg_steps=1,
            mtg_multiplier=2.2,
            stop_loss_usd=100,
            profit_target_usd=50,
            min_payout_pct=82,
            loss_recovery_mode="moderate",
        ),
    ]

    print("=== ADX M5 RISK GUARD & STAKE PLAN PREVIEW ===")
    for preset in presets:
        plan = calculate_stake_plan(preset)
        print(json.dumps(plan, indent=2))


def main() -> None:
    load_dotenv()
    preview_risk_profiles()

    base_url = os.getenv("ADX_API_BASE_URL", "")
    api_key = os.getenv("ADX_API_KEY", "")
    if not base_url or not api_key or "your_licensed_key" in api_key:
        print(
            "\n[*] Set ADX_API_BASE_URL and ADX_API_KEY in .env to fetch live M5 signals.\n"
            "[*] Request access or Dedicated Quotex Server: https://t.me/YouKnowWho_am"
        )
        return

    from adx_sdk import ADXSignalClient

    client = ADXSignalClient(base_url=base_url, api_key=api_key)
    latest = client.get_latest_signal()
    stats = client.get_stats(days=7)

    print("\n=== LATEST VERIFIED ADX M5 SIGNAL ===")
    print(json.dumps(latest, indent=2))
    print("\n=== 7-DAY BROKER-CONFIRMED STATS ===")
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
