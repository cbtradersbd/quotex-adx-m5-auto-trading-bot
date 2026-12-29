"""
CB Traders BD — ADX M5 Autonomous Execution Kernel & Distributed Protocol Suite.

This package exposes the public-facing type contracts, asynchronous DAG pipeline
abstractions, deterministic session finite-state machine, zero-trust attestation
envelopes, and remote Signal API v1 transport interfaces.

All proprietary ADX M5 quantitative models, dual-stage broker confirmation gates,
and adaptive recovery solvers remain strictly isolated inside the server-side
CB Traders BD Encrypted Core Vault.
"""

from .kernel.clock_sync import EpochWindow, MonotonicEpochScheduler
from .kernel.pipeline import AsyncDAGPipeline, PipelineStage, StageContext
from .kernel.state_machine import ExecutionState, SessionFSM, TransitionError
from .protocol.wire_types import (
    Direction,
    ExecutionChannel,
    GradedOutcome,
    MarketScope,
    SignalEnvelope,
    WireFrameHeader,
)
from .vault.attestation import DeviceAttestationToken, ZeroTrustAttestor
from .vault.strategy_gate import OpaqueVaultError, RemoteVaultProxy

__all__ = [
    "AsyncDAGPipeline",
    "DeviceAttestationToken",
    "Direction",
    "EpochWindow",
    "ExecutionChannel",
    "ExecutionState",
    "GradedOutcome",
    "MarketScope",
    "MonotonicEpochScheduler",
    "OpaqueVaultError",
    "PipelineStage",
    "RemoteVaultProxy",
    "SessionFSM",
    "SignalEnvelope",
    "StageContext",
    "TransitionError",
    "WireFrameHeader",
    "ZeroTrustAttestor",
]
__version__ = "2.4.0-enterprise"
