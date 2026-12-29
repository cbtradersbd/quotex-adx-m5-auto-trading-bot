"""
Asynchronous Directed Acyclic Graph (DAG) Stage Pipeline.

Provides composable, backpressure-aware pipeline execution for routing
verified signal envelopes across Dedicated Quotex Server workers,
Liquid Glass terminal relays, and external webhook dispatchers.
"""

from __future__ import annotations

import asyncio
import time
import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, Generic, List, Sequence, TypeVar

T = TypeVar("T")


@dataclass(slots=True)
class StageContext:
    """Mutable per-dispatch trace context propagated through DAG nodes."""

    trace_id: str = field(default_factory=lambda: uuid.uuid4().hex[:16])
    started_ns: int = field(default_factory=time.perf_counter_ns)
    metadata: Dict[str, Any] = field(default_factory=dict)
    stage_timings_us: Dict[str, float] = field(default_factory=dict)

    def record_stage(self, name: str, elapsed_ns: int) -> None:
        self.stage_timings_us[name] = round(elapsed_ns / 1_000.0, 2)


class PipelineStage(ABC, Generic[T]):
    """Abstract processing node in an asynchronous execution DAG."""

    name: str = "unnamed_stage"

    @abstractmethod
    async def process(self, payload: T, ctx: StageContext) -> T | None:
        """Transform or gate a payload; return None to short-circuit cleanly."""


class AsyncDAGPipeline(Generic[T]):
    """Deterministic sequential + fan-out async stage runner with timing telemetry."""

    def __init__(self, stages: Sequence[PipelineStage[T]]) -> None:
        self._stages: List[PipelineStage[T]] = list(stages)

    async def execute(self, payload: T, ctx: StageContext | None = None) -> tuple[T | None, StageContext]:
        context = ctx or StageContext()
        current: T | None = payload
        for stage in self._stages:
            if current is None:
                break
            t0 = time.perf_counter_ns()
            current = await stage.process(current, context)
            context.record_stage(stage.name, time.perf_counter_ns() - t0)
        return current, context

    async def execute_batch(self, payloads: Sequence[T]) -> List[tuple[T | None, StageContext]]:
        return list(await asyncio.gather(*(self.execute(item) for item in payloads)))
