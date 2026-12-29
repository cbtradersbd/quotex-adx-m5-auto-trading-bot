"""
Declarative Risk Envelope & Circuit-Breaker Policy Schema.

Specifies operator-configured guardrails (Stop Loss, Profit Target, Streak Cap,
Minimum Payout, and Server-Managed Recovery Tier). Actual step sizing and
recovery solvers execute strictly server-side inside the ADX Core Vault.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class LossRecoveryTier(str, Enum):
    OFF = "off"
    GENTLE = "gentle"
    MODERATE = "moderate"
    AGGRESSIVE = "aggressive"


@dataclass(frozen=True, slots=True)
class CircuitBreakerPolicy:
    """Hard risk limits enforced continuously by the Dedicated Quotex Server."""

    preset_name: str
    stop_loss_usd: float
    profit_target_usd: float
    max_losing_streak: int
    min_payout_pct: int
    late_entry_guard_seconds: int = 20
    recovery_tier: LossRecoveryTier = LossRecoveryTier.OFF

    def evaluate_circuit_status(self, session_pnl: float, current_streak: int) -> str:
        if self.profit_target_usd > 0 and session_pnl >= self.profit_target_usd:
            return "HALT_PROFIT_TARGET"
        if self.stop_loss_usd > 0 and session_pnl <= -abs(self.stop_loss_usd):
            return "HALT_STOP_LOSS"
        if self.max_losing_streak > 0 and current_streak >= self.max_losing_streak:
            return "HALT_STREAK_GUARD"
        return "ACTIVE_WITHIN_GUARDRAILS"
