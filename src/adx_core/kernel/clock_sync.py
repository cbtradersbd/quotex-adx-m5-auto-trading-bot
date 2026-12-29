"""
Monotonic Drift-Compensated M5 Epoch Scheduler.

Aligns local execution nodes and Dedicated Quotex Server workers to the
canonical 300-second (M5) boundary using monotonic clock offsets derived
from server_time telemetry.
"""

from __future__ import annotations

import math
import time
from dataclasses import dataclass
from typing import Final

M5_EPOCH_SECONDS: Final[int] = 300


@dataclass(frozen=True, slots=True)
class EpochWindow:
    """Immutable boundary descriptors for a synchronized M5 execution slot."""

    epoch_index: int
    open_unix_ms: int
    close_unix_ms: int
    pre_scan_unix_ms: int
    remaining_ms: int


class MonotonicEpochScheduler:
    """Tracks skew between local monotonic clocks and remote engine time."""

    __slots__ = ("_epoch_ms", "_lead_ms", "_offset_ms", "_last_sync_mono")

    def __init__(self, epoch_seconds: int = M5_EPOCH_SECONDS, pre_scan_lead_s: int = 45) -> None:
        self._epoch_ms: int = epoch_seconds * 1000
        self._lead_ms: int = pre_scan_lead_s * 1000
        self._offset_ms: float = 0.0
        self._last_sync_mono: float = time.monotonic()

    def calibrate(self, server_unix_ms: int, rtt_ms: float = 0.0) -> float:
        """Apply half-RTT drift compensation against canonical server clock."""
        local_unix_ms = time.time() * 1000.0
        estimated_server_now = server_unix_ms + (rtt_ms * 0.5)
        self._offset_ms = estimated_server_now - local_unix_ms
        self._last_sync_mono = time.monotonic()
        return self._offset_ms

    @property
    def drift_ms(self) -> float:
        return self._offset_ms

    def canonical_now_ms(self) -> int:
        return int(round((time.time() * 1000.0) + self._offset_ms))

    def current_window(self) -> EpochWindow:
        """Compute exact M5 open/close/pre-scan timestamps in canonical time."""
        now_ms = self.canonical_now_ms()
        epoch_index = int(math.floor(now_ms / self._epoch_ms))
        open_ms = epoch_index * self._epoch_ms
        close_ms = open_ms + self._epoch_ms
        pre_scan_ms = close_ms - self._lead_ms
        return EpochWindow(
            epoch_index=epoch_index,
            open_unix_ms=open_ms,
            close_unix_ms=close_ms,
            pre_scan_unix_ms=pre_scan_ms,
            remaining_ms=max(0, close_ms - now_ms),
        )
