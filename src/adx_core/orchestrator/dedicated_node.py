"""
24/7 Dedicated Quotex Server Node Orchestrator Interface.

Models the persistent server-side Quotex browser session that remains online
continuously — independent of the operator's personal PC, smartphone, or
local Wi-Fi state — enforcing Stop Loss, Profit Target, and session health.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True, slots=True)
class DedicatedNodeDescriptor:
    """Identity and runtime telemetry of an isolated Dedicated Quotex Server node."""

    node_label: str
    account_mode: str  # "demo" | "real"
    offline_continuity: bool = True
    persistent_browser_session: bool = True
    heartbeat_interval_ms: int = 2000


class DedicatedNodeMonitor:
    """Tracks heartbeat liveness and session failover readiness for a remote node."""

    def __init__(self, descriptor: DedicatedNodeDescriptor) -> None:
        self.descriptor = descriptor
        self._last_heartbeat_ms: Optional[int] = None

    def record_heartbeat(self) -> int:
        now = int(time.time() * 1000)
        self._last_heartbeat_ms = now
        return now

    def is_healthy(self, max_silence_ms: int = 10_000) -> bool:
        if self._last_heartbeat_ms is None:
            return False
        return (int(time.time() * 1000) - self._last_heartbeat_ms) <= max_silence_ms
