"""
CB Traders BD — ADX M5 Strategy & Signal API v1 Client.

Connects to your licensed ADX M5 Strategy API endpoint via REST or
real-time Server-Sent Events (SSE) using an `adx_live_*` key.

To obtain a commercial license or API key:
    Telegram: https://t.me/YouKnowWho_am
    Channel:  https://t.me/+R_kEsY9yqkA1NDI1
"""

from __future__ import annotations

import json
import time
from typing import Any, Dict, Generator, Optional, Tuple

import requests


class ADXApiError(RuntimeError):
    """Raised when the ADX Signal API returns an error status."""

    def __init__(self, status_code: int, code: str, message: str) -> None:
        super().__init__(f"[{status_code}] {code}: {message}")
        self.status_code = status_code
        self.code = code
        self.message = message


class ADXSignalClient:
    """Lightweight client for the CB Traders BD ADX M5 Signal API v1."""

    def __init__(
        self,
        base_url: str,
        api_key: str,
        timeout: int = 15,
    ) -> None:
        if not base_url or not api_key:
            raise ValueError(
                "Both base_url and api_key (adx_live_...) are required. "
                "Contact @YouKnowWho_am on Telegram to request API access."
            )
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout
        self._session = requests.Session()
        self._session.headers.update(
            {
                "X-API-KEY": self.api_key,
                "Accept": "application/json",
                "User-Agent": "cbtradersbd-adx-m5-sdk/1.0.0",
            }
        )

    def _get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        url = f"{self.base_url}{path}"
        resp = self._session.get(url, params=params, timeout=self.timeout)
        try:
            data = resp.json()
        except ValueError as exc:
            raise ADXApiError(resp.status_code, "invalid_json", resp.text[:200]) from exc

        if not resp.ok or not data.get("ok", True):
            err = data.get("error") or {}
            raise ADXApiError(
                resp.status_code,
                str(err.get("code", "api_error")),
                str(err.get("message", resp.reason)),
            )
        return data

    # ── REST Endpoints ────────────────────────────────────────────────────

    def get_latest_signal(self, market: Optional[str] = None) -> Dict[str, Any]:
        """Fetch the newest ADX M5 signal and next engine scan timestamp."""
        params = {"market": market} if market else None
        return self._get("/api/v1/signals/latest", params=params)

    def get_signals(
        self,
        limit: int = 50,
        market: Optional[str] = None,
        status: Optional[str] = None,
        since_ms: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Fetch historical ADX M5 signals (newest first)."""
        params: Dict[str, Any] = {"limit": max(1, min(500, limit))}
        if market:
            params["market"] = market
        if status:
            params["status"] = status
        if since_ms is not None:
            params["since"] = since_ms
        return self._get("/api/v1/signals", params=params)

    def get_signal(self, signal_id: str) -> Dict[str, Any]:
        """Fetch a single signal by ID along with its broker-verified outcome."""
        return self._get(f"/api/v1/signals/{signal_id}")

    def get_stats(self, days: int = 7) -> Dict[str, Any]:
        """Fetch verified broker-candle win-rate statistics over 1..90 days."""
        return self._get("/api/v1/stats", params={"days": max(1, min(90, days))})

    def get_pairs(self) -> Dict[str, Any]:
        """List currently scanned Quotex Forex pairs and live payout percentages."""
        return self._get("/api/v1/pairs")

    def get_engine_status(self) -> Dict[str, Any]:
        """Inspect engine health, active scan telemetry, and next check time."""
        return self._get("/api/v1/engine/status")

    def get_key_info(self) -> Dict[str, Any]:
        """Inspect the active API key's permissions, rate limits, and expiry."""
        return self._get("/api/v1/me")

    # ── Real-Time SSE Stream ──────────────────────────────────────────────

    def stream_signals(
        self,
        auto_reconnect: bool = True,
        reconnect_delay: float = 3.0,
    ) -> Generator[Tuple[str, Dict[str, Any]], None, None]:
        """
        Subscribe to the live Server-Sent Events stream (`/api/v1/signals/stream`).

        Yields `(event_name, payload)` tuples for:
            - `ready`
            - `signal.created`
            - `signal.result`
            - `signal.unverified`
        """
        url = f"{self.base_url}/api/v1/signals/stream"
        headers = {"Accept": "text/event-stream"}

        while True:
            try:
                with self._session.get(
                    url, headers=headers, stream=True, timeout=90
                ) as resp:
                    if not resp.ok:
                        raise ADXApiError(resp.status_code, "stream_failed", resp.text[:200])

                    event_name: Optional[str] = None
                    for raw_line in resp.iter_lines(decode_unicode=True):
                        if not raw_line:
                            continue
                        if raw_line.startswith(":"):
                            # Keep-alive heartbeat comment every 20s
                            continue
                        if raw_line.startswith("event: "):
                            event_name = raw_line[7:].strip()
                        elif raw_line.startswith("data: ") and event_name:
                            payload = json.loads(raw_line[6:])
                            yield event_name, payload
                            event_name = None
            except (requests.RequestException, json.JSONDecodeError):
                if not auto_reconnect:
                    raise
                time.sleep(reconnect_delay)
            else:
                if not auto_reconnect:
                    break
                time.sleep(reconnect_delay)
