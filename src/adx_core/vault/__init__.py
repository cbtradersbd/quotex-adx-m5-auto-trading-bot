"""Zero-Trust cryptographic attestation, signature verification, and opaque vault proxy."""

from .attestation import DeviceAttestationToken, ZeroTrustAttestor
from .signature import verify_webhook_envelope
from .strategy_gate import OpaqueVaultError, RemoteVaultProxy

__all__ = [
    "DeviceAttestationToken",
    "OpaqueVaultError",
    "RemoteVaultProxy",
    "ZeroTrustAttestor",
    "verify_webhook_envelope",
]
