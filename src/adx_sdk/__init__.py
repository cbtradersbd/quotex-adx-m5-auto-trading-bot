"""CB Traders BD — Official ADX M5 Signal API Client SDK."""

from .client import ADXSignalClient, ADXApiError
from .webhook_verifier import verify_adx_signature
from .risk_planner import RiskProfile, calculate_stake_plan

__all__ = [
    "ADXSignalClient",
    "ADXApiError",
    "verify_adx_signature",
    "RiskProfile",
    "calculate_stake_plan",
]
__version__ = "1.0.0"
