# 🔌 ADX M5 Strategy & Signal API v1 Documentation

Build your own **Telegram VIP signal bots**, **custom trading websites**, **multi-broker auto-traders**, or **quantitative dashboards** powered by the exact same proprietary **CB Traders BD ADX M5 Strategy Engine** — without ever having to manage market scrapers or strategy infrastructure.

---

## 🔐 Authentication

Every request requires a licensed API key issued by **CB Traders BD** (prefixed with `adx_live_`). Pass your key via either header:

```http
X-API-KEY: adx_live_your_licensed_key
```

or

```http
Authorization: Bearer adx_live_your_licensed_key
```

> **Security Note:** Keep your API key strictly on your backend server. Never embed `adx_live_` keys in public client-side JavaScript or mobile bundles.

---

## 📡 Available REST & Streaming Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/v1/signals/latest` | Returns the newest active or graded ADX M5 signal plus `next_check` timestamp. Optional `?market=otc\|live`. |
| `GET` | `/api/v1/signals` | Paginated signal history (newest first). Supports `limit` (1–500), `market`, `status` (`pending`, `graded`, `unverified`), and `since` (unix ms). |
| `GET` | `/api/v1/signals/{id}` | Retrieves a specific signal with its broker-confirmed graded outcome. |
| `GET` | `/api/v1/signals/stream` | **Real-Time Server-Sent Events (SSE)** pushing `ready`, `signal.created`, `signal.result`, and `signal.unverified` with 20s keep-alive pings. |
| `GET` | `/api/v1/stats?days=7` | Verified historical win-rate statistics over `1` to `90` days. |
| `GET` | `/api/v1/pairs` | Currently scanned eligible Forex pairs with live broker payout percentages. |
| `GET` | `/api/v1/engine/status` | Live engine health, uptime telemetry, last scan counts, and next check schedule. |
| `GET` | `/api/v1/me` | Returns your key metadata, enabled markets, rate limits, and license expiry. |

---

## 📦 Signal Payload Schema

Signals are broadcast ahead of the M5 candle open so bots and manual traders have full preparation time before `entry_time`:

```json
{
  "ok": true,
  "server_time": "2026-12-25T12:14:15.140Z",
  "signal": {
    "id": "6f1c2a4e-2b1d-4c8e-9a51-0e7d3f2c9b10",
    "status": "graded",
    "market": "otc",
    "pair": "EUR/CHF OTC",
    "symbol": "EURCHF_otc",
    "direction": "CALL",
    "timeframe": 300,
    "timeframe_label": "M5",
    "entry_time": "2026-12-25T12:15:00.000Z",
    "entry_unix": 1798200900,
    "expiry_seconds": 300,
    "martingale": {
      "steps": 1,
      "step_times": ["2026-12-25T12:20:00.000Z"]
    },
    "payout": 93,
    "reasons": [
      "Engine model confirmed upward pressure",
      "Market condition filter passed",
      "Re-checked on confirmed broker candles"
    ],
    "found_at": "2026-12-25T12:14:15.120Z",
    "result": {
      "outcome": "WIN",
      "step": 0,
      "label": "WIN (direct)",
      "graded_at": "2026-12-25T12:20:04.000Z"
    }
  },
  "next_check": "2026-12-25T12:19:15.000Z"
}
```

---

## 🔔 Signed Webhooks (`HMAC-SHA256`)

Prefer push delivery? Register your HTTPS endpoint with our team to receive instant `POST` notifications for every `signal.created` and `signal.result` event.

- **Payload Format:** `{ "event": "signal.created", "created_at": "...", "data": { ...signal } }`
- **Signature Header:** `X-ADX-Signature: t=<unix_timestamp>,v1=<hex_hmac_sha256>`
- **Verification Formula:** `HMAC_SHA256(webhook_secret, f"{t}.{raw_body}")`
- **Delivery Policy:** Respond with any `2xx` status within 6 seconds; automatic retry on transient failures.

See our ready-to-use verifier in [`src/adx_sdk/webhook_verifier.py`](../src/adx_sdk/webhook_verifier.py) and FastAPI receiver in [`examples/webhook_receiver_fastapi.py`](../examples/webhook_receiver_fastapi.py).

---

## ⚡ Quick Integration Examples

### Python (Included SDK)
```python
from adx_sdk import ADXSignalClient

client = ADXSignalClient(
    base_url="https://your-assigned-adx-endpoint.cbtradersbd.com",
    api_key="adx_live_your_key",
)

for event_type, payload in client.stream_signals():
    if event_type == "signal.created":
        print(f"[NEW M5 SIGNAL] {payload['pair']} -> {payload['direction']} ({payload['payout']}%)")
    elif event_type == "signal.result":
        print(f"[GRADED] {payload['pair']} -> {payload['result']['label']}")
```

### Node.js 18+ (Live SSE Stream)
```javascript
const res = await fetch(`${process.env.ADX_API_BASE_URL}/api/v1/signals/stream`, {
  headers: { 'X-API-KEY': process.env.ADX_API_KEY },
});

const reader = res.body.getReader();
const decoder = new TextDecoder();
let buffer = '';

while (true) {
  const { value, done } = await reader.read();
  if (done) break;
  buffer += decoder.decode(value, { stream: true });

  let idx;
  while ((idx = buffer.indexOf('\n\n')) >= 0) {
    const block = buffer.slice(0, idx);
    buffer = buffer.slice(idx + 2);
    const ev = /^event: (.+)$/m.exec(block)?.[1];
    const data = /^data: (.+)$/m.exec(block)?.[1];
    if (ev && data) console.log(ev, JSON.parse(data));
  }
}
```

---

## 📊 Rate Limits & Error Codes

Every response includes `X-RateLimit-Limit`, `X-RateLimit-Remaining`, and `X-RateLimit-Reset` headers.

| HTTP Status | Error Code | Meaning |
| :---: | :--- | :--- |
| `400` | `invalid_query` | Invalid query parameter value. |
| `401` | `missing_key` / `invalid_key` | Missing or unrecognized API key. |
| `403` | `key_expired` / `key_revoked` | License expired or disabled — contact support to renew. |
| `404` | `not_found` | Requested signal ID does not exist. |
| `429` | `rate_limited` / `too_many_streams` | Rate limit reached or >3 concurrent SSE streams open. |
| `503` | `api_disabled` | Temporary maintenance pause. |

---

## 🛒 Request Your Strategy API Key
Contact **[@YouKnowWho_am](https://t.me/YouKnowWho_am)** on Telegram to request commercial API pricing, custom webhook provisioning, or B2B white-label bot integration.
