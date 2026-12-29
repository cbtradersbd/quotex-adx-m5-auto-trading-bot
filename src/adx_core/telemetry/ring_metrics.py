"""
Fixed-Capacity Sliding-Window Latency Ring Buffer.

Tracks P50 / P95 / P99 dispatch latency across M5 signal ingestion and
Dedicated Quotex Server execution acknowledgements without heap churn.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Deque


@dataclass(frozen=True, slots=True)
class TelemetrySnapshot:
    samples: int
    p50_ms: float
    p95_ms: float
    p99_ms: float
    max_ms: float


class LatencyRingBuffer:
    """O(1) append fixed-size sliding window for latency percentile telemetry."""

    def __init__(self, capacity: int = 512) -> None:
        self._buf: Deque[float] = deque(maxlen=max(16, capacity))

    def observe(self, latency_ms: float) -> None:
        self._buf.append(max(0.0, float(latency_ms)))

    def snapshot(self) -> TelemetrySnapshot:
        if not self._buf:
            return TelemetrySnapshot(0, 0.0, 0.0, 0.0, 0.0)
        ordered = sorted(self._buf)
        n = len(ordered)

        def pct(p: float) -> float:
            idx = min(n - 1, max(0, int(round((p / 100.0) * (n - 1)))))
            return round(ordered[idx], 3)

        return TelemetrySnapshot(
            samples=n,
            p50_ms=pct(50),
            p95_ms=pct(95),
            p99_ms=pct(99),
            max_ms=round(ordered[-1], 3),
        )
