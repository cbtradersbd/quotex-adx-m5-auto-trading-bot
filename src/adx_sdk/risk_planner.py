"""
Client-side Risk Guard & Stake Plan Preview Utility.

Helps traders preview their worst-case exposure, MTG-1 step progression,
Stop Loss, and Profit Target thresholds before starting an automated
24/7 Dedicated Quotex Server session.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class RiskProfile:
    """Configurable user-side risk guard settings for ADX M5 sessions."""

    name: str
    base_stake_usd: float
    mtg_steps: int = 1
    mtg_multiplier: float = 2.2
    stop_loss_usd: float = 10.0
    profit_target_usd: float = 10.0
    max_loss_streak: int = 3
    min_payout_pct: int = 80
    loss_recovery_mode: str = "off"  # off | gentle | moderate | aggressive


def _ceil_usd(amount: float) -> int:
    return max(1, math.ceil(amount - 1e-9))


def calculate_stake_plan(profile: RiskProfile) -> Dict[str, object]:
    """Preview step stakes and worst-case single-signal drawdown."""
    steps: List[int] = []
    for idx in range(profile.mtg_steps + 1):
        if idx == 0:
            steps.append(_ceil_usd(profile.base_stake_usd))
        else:
            steps.append(_ceil_usd(steps[-1] * profile.mtg_multiplier))

    max_signal_exposure = sum(steps)
    return {
        "profile": profile.name,
        "step_stakes_usd": steps,
        "max_single_signal_risk_usd": max_signal_exposure,
        "stop_loss_usd": profile.stop_loss_usd,
        "profit_target_usd": profile.profit_target_usd,
        "stop_loss_sufficient_for_full_cycle": profile.stop_loss_usd >= max_signal_exposure,
        "loss_recovery_mode": profile.loss_recovery_mode,
    }
