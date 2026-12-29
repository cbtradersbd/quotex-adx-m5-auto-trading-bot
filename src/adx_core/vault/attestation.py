"""
Zero-Trust Hardware & Single-Device Attestation Envelope.

Models the non-transferable device fingerprint digest exchanged during
one-key-one-device activation and single-browser auto-trade pairing.
"""

from __future__ import annotations

import hashlib
import platform
import time
import uuid
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DeviceAttestationToken:
    """Opaque cryptographic binding descriptor for an authorized execution node."""

    node_id: str
    fingerprint_sha256: str
    issued_unix: int
    platform_sig: str


class ZeroTrustAttestor:
    """Generates deterministic, non-reversible local hardware attestation digests."""

    @staticmethod
    def build_attestation(license_salt: str) -> DeviceAttestationToken:
        raw_profile = "|".join(
            [
                platform.system(),
                platform.machine(),
                platform.python_version(),
                str(uuid.getnode()),
                license_salt,
            ]
        )
        digest = hashlib.sha256(raw_profile.encode("utf-8")).hexdigest()
        return DeviceAttestationToken(
            node_id=f"adx-node-{digest[:12]}",
            fingerprint_sha256=digest,
            issued_unix=int(time.time()),
            platform_sig=f"{platform.system()}/{platform.machine()}",
        )
