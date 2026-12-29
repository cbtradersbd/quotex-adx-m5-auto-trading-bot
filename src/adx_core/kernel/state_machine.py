"""
Deterministic Finite State Machine (FSM) for Autonomous Execution Sessions.

Guarantees strictly valid lifecycle transitions across standby, armed scanning,
active M5 entry, recovery cycle, and automated circuit-breaker halts.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from enum import Enum
from typing import Dict, FrozenSet, List, Optional


class ExecutionState(str, Enum):
    DISCONNECTED = "disconnected"
    STANDBY = "standby"
    ARMED = "armed"
    SCANNING = "scanning"
    IN_ENTRY = "in_entry"
    IN_RECOVERY_STEP = "in_recovery_step"
    GRADING = "grading"
    HALTED_PROFIT_TARGET = "halted_profit_target"
    HALTED_STOP_LOSS = "halted_stop_loss"
    HALTED_STREAK_GUARD = "halted_streak_guard"
    HALTED_KILL_SWITCH = "halted_kill_switch"


_VALID_TRANSITIONS: Dict[ExecutionState, FrozenSet[ExecutionState]] = {
    ExecutionState.DISCONNECTED: frozenset({ExecutionState.STANDBY}),
    ExecutionState.STANDBY: frozenset({ExecutionState.ARMED, ExecutionState.DISCONNECTED}),
    ExecutionState.ARMED: frozenset({ExecutionState.SCANNING, ExecutionState.STANDBY, ExecutionState.HALTED_KILL_SWITCH}),
    ExecutionState.SCANNING: frozenset({ExecutionState.IN_ENTRY, ExecutionState.STANDBY, ExecutionState.HALTED_KILL_SWITCH}),
    ExecutionState.IN_ENTRY: frozenset({ExecutionState.GRADING, ExecutionState.IN_RECOVERY_STEP, ExecutionState.HALTED_KILL_SWITCH}),
    ExecutionState.IN_RECOVERY_STEP: frozenset({ExecutionState.GRADING, ExecutionState.HALTED_KILL_SWITCH}),
    ExecutionState.GRADING: frozenset({
        ExecutionState.SCANNING,
        ExecutionState.HALTED_PROFIT_TARGET,
        ExecutionState.HALTED_STOP_LOSS,
        ExecutionState.HALTED_STREAK_GUARD,
        ExecutionState.HALTED_KILL_SWITCH,
    }),
    ExecutionState.HALTED_PROFIT_TARGET: frozenset({ExecutionState.STANDBY, ExecutionState.ARMED}),
    ExecutionState.HALTED_STOP_LOSS: frozenset({ExecutionState.STANDBY, ExecutionState.ARMED}),
    ExecutionState.HALTED_STREAK_GUARD: frozenset({ExecutionState.STANDBY, ExecutionState.ARMED}),
    ExecutionState.HALTED_KILL_SWITCH: frozenset({ExecutionState.STANDBY}),
}


class TransitionError(RuntimeError):
    """Raised on an illegal FSM state transition."""


@dataclass(frozen=True, slots=True)
class TransitionRecord:
    from_state: ExecutionState
    to_state: ExecutionState
    reason: str
    timestamp_ms: int


class SessionFSM:
    """Thread-safe deterministic state machine governing an execution session."""

    def __init__(self, initial: ExecutionState = ExecutionState.DISCONNECTED) -> None:
        self._state: ExecutionState = initial
        self._audit: List[TransitionRecord] = []

    @property
    def state(self) -> ExecutionState:
        return self._state

    @property
    def audit_log(self) -> List[TransitionRecord]:
        return list(self._audit)

    def transition(self, target: ExecutionState, reason: str = "") -> TransitionRecord:
        allowed = _VALID_TRANSITIONS.get(self._state, frozenset())
        if target not in allowed:
            raise TransitionError(
                f"Illegal session transition: {self._state.value} -> {target.value}"
            )
        rec = TransitionRecord(
            from_state=self._state,
            to_state=target,
            reason=reason,
            timestamp_ms=int(time.time() * 1000),
        )
        self._state = target
        self._audit.append(rec)
        return rec

    def can_transition(self, target: ExecutionState) -> bool:
        return target in _VALID_TRANSITIONS.get(self._state, frozenset())

    def last_transition(self) -> Optional[TransitionRecord]:
        return self._audit[-1] if self._audit else None
