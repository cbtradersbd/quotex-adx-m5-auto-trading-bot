"""
Zero-Copy Binary Envelope Framing Codec.

Defines the fixed 16-byte network-byte-order header used to encapsulate
control telemetry, heartbeat frames, and signed envelope digests between
Dedicated Quotex Server workers and the remote orchestrator.
"""

from __future__ import annotations

import struct
from typing import Final, Tuple

from .wire_types import WireFrameHeader

WIRE_MAGIC: Final[int] = 0x41445835  # ASCII 'ADX5'
WIRE_VERSION: Final[int] = 0x02
_HEADER_STRUCT: Final[struct.Struct] = struct.Struct("!IBBHQI")  # 20 bytes


class FrameHeaderError(ValueError):
    """Raised when a binary envelope fails magic or bounds validation."""


class BinaryEnvelopeCodec:
    """Stateless encoder/decoder for ADX5 framed envelopes."""

    MAX_PAYLOAD_BYTES: Final[int] = 65_536

    @classmethod
    def encode(cls, opcode: int, sequence: int, payload: bytes) -> bytes:
        if len(payload) > cls.MAX_PAYLOAD_BYTES:
            raise FrameHeaderError(f"Payload exceeds {cls.MAX_PAYLOAD_BYTES} bytes")
        header = _HEADER_STRUCT.pack(
            WIRE_MAGIC,
            WIRE_VERSION,
            opcode & 0xFF,
            0,
            sequence,
            len(payload),
        )
        return header + payload

    @classmethod
    def decode(cls, raw: bytes) -> Tuple[WireFrameHeader, bytes]:
        if len(raw) < _HEADER_STRUCT.size:
            raise FrameHeaderError("Truncated frame header")
        magic, version, opcode, _reserved, seq, length = _HEADER_STRUCT.unpack_from(raw, 0)
        if magic != WIRE_MAGIC:
            raise FrameHeaderError(f"Invalid frame magic: 0x{magic:08x}")
        if version != WIRE_VERSION:
            raise FrameHeaderError(f"Unsupported wire version: {version}")
        body = raw[_HEADER_STRUCT.size : _HEADER_STRUCT.size + length]
        if len(body) != length:
            raise FrameHeaderError("Incomplete frame body")
        return WireFrameHeader(magic, version, opcode, seq, length), body
