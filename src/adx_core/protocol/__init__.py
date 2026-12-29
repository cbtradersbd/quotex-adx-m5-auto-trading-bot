"""Wire contracts, binary envelope framing, and multiplexed transport interfaces."""

from .frame_codec import BinaryEnvelopeCodec, FrameHeaderError
from .transport import SignalStreamTransport
from .wire_types import (
    Direction,
    ExecutionChannel,
    GradedOutcome,
    MarketScope,
    SignalEnvelope,
    WireFrameHeader,
)

__all__ = [
    "BinaryEnvelopeCodec",
    "Direction",
    "ExecutionChannel",
    "FrameHeaderError",
    "GradedOutcome",
    "MarketScope",
    "SignalEnvelope",
    "SignalStreamTransport",
    "WireFrameHeader",
]
