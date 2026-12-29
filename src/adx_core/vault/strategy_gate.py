"""
Opaque Remote Strategy Vault Proxy.

IMPORTANT ARCHITECTURAL BOUNDARY:
All proprietary ADX M5 quantitative logic, multi-layer confluence gates,
dual-stage broker candle verification, and adaptive recovery solvers live
exclusively inside CB Traders BD's private server-side Encrypted Core Vault.

This client proxy never executes or exposes strategy logic locally; it solely
validates license attestation and bridges remote vault directives.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, runtime_checkable

from ..protocol.wire_types import SignalEnvelope
from .attestation import DeviceAttestationToken


class OpaqueVaultError(PermissionError):
    """Raised when attempting local strategy invocation without remote vault auth."""


@runtime_checkable
class StrategyVaultProtocol(Protocol):
    """Read-only remote interface to the server-side ADX M5 Strategy Vault."""

    async def evaluate_remote_epoch(
        self,
        attestation: DeviceAttestationToken,
        epoch_index: int,
    ) -> SignalEnvelope | None: ...


@dataclass(frozen=True, slots=True)
class RemoteVaultProxy:
    """Zero-exposure client stub binding to the licensed remote ADX M5 Vault."""

    vault_uri: str
    license_prefix: str = "adx_live_"

    async def evaluate_remote_epoch(
        self,
        attestation: DeviceAttestationToken,
        epoch_index: int,
    ) -> SignalEnvelope | None:
        raise OpaqueVaultError(
            f"Vault node '{attestation.node_id}' requires an active CB Traders BD "
            f"commercial license and server-side session token for epoch {epoch_index}. "
            "Contact Telegram @YouKnowWho_am to provision access."
        )
