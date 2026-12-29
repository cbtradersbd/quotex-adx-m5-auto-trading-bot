"""Strict typed wire contracts for ADX M5 envelopes, epochs, and execution telemetry."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, Tuple


class Direction(str, Enum):
    CALL = "CALL"
    PUT = "PUT"


class MarketScope(str, Enum):
    OTC = "otc"
    LIVE = "live"


class ExecutionChannel(str, Enum):
    DEDICATED_QUOTEX_SERVER = "dedicated_quotex_server"
    LIQUID_GLASS_MANUAL = "liquid_glass_manual"
    SIGNAL_API_V1 = "signal_api_v1"


class GradedOutcome(str, Enum):
    PENDING = "PENDING"
    WIN_DIRECT = "WIN (direct)"
    WIN_MTG1 = "WIN (MTG-1)"
    LOSS = "LOSS"
    DRAW = "DRAW"
    UNVERIFIED = "UNVERIFIED"


@dataclass(frozen=True, slots=True)
class WireFrameHeader:
    """Fixed-width wire header for multiplexed control & telemetry frames."""

    magic: int
    version: int
    opcode: int
    sequence: int
    payload_len: int


@dataclass(frozen=True, slots=True)
class SignalEnvelope:
    """Immutable remote signal payload emitted by the vaulted ADX M5 Core."""

    signal_id: str
    market: MarketScope
    pair: str
    symbol: str
    direction: Direction
    timeframe_seconds: int
    entry_unix: int
    payout_pct: int
    recovery_timestamps: Tuple[int, ...] = field(default_factory=tuple)
    outcome: GradedOutcome = GradedOutcome.PENDING
    signature_digest: Optional[str] = None
