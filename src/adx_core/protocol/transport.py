"""
Multiplexed Transport Interface for Keyed ADX Signal API v1 Streams.

Abstracts REST polling, Server-Sent Events (SSE) subscription, and
exponential-backoff reconnection over authenticated `X-API-KEY` channels.
"""

from __future__ import annotations

import json
import time
from typing import Any, Dict, Generator, Optional, Tuple

import requests


class SignalStreamTransport:
    """Authenticated HTTP/SSE client transport for licensed ADX Signal API v1 keys."""

    def __init__(self, endpoint: str, api_key: str, timeout_s: int = 15) -> None:
        if not endpoint or not api_key:
            raise ValueError(
                "Licensed endpoint and X-API-KEY (adx_live_*) required. "
                "Contact CB Traders BD on Telegram: https://t.me/YouKnowWho_am"
            )
        self._endpoint = endpoint.rstrip("/")
        self._timeout_s = timeout_s
        self._http = requests.Session()
        self._http.headers.update(
            {
                "X-API-KEY": api_key,
                "Accept": "application/json",
                "User-Agent": "cbtradersbd-adx-core/2.4.0",
            }
        )

    def query(self, route: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        resp = self._http.get(f"{self._endpoint}{route}", params=params, timeout=self._timeout_s)
        resp.raise_for_status()
        return resp.json()

    def subscribe_sse(
        self,
        route: str = "/api/v1/signals/stream",
        backoff_s: float = 3.0,
    ) -> Generator[Tuple[str, Dict[str, Any]], None, None]:
        """Yield `(event_type, data)` tuples from a persistent SSE stream."""
        url = f"{self._endpoint}{route}"
        while True:
            try:
                with self._http.get(
                    url,
                    headers={"Accept": "text/event-stream"},
                    stream=True,
                    timeout=90,
                ) as stream:
                    stream.raise_for_status()
                    event_name: Optional[str] = None
                    for line in stream.iter_lines(decode_unicode=True):
                        if not line or line.startswith(":"):
                            continue
                        if line.startswith("event: "):
                            event_name = line[7:].strip()
                        elif line.startswith("data: ") and event_name:
                            yield event_name, json.loads(line[6:])
                            event_name = None
            except (requests.RequestException, json.JSONDecodeError):
                time.sleep(backoff_s)
