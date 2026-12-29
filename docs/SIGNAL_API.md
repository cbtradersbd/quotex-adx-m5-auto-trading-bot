# 🔌 ADX M5 Strategy & Signal API v1 Reference

<div align="center">
  <img src="../assets/06-signal-api-v1-interface.jpg" alt="ADX M5 Signal API v1 Showcase" width="100%" />
</div>

---

## Build Your Own Bots, Websites & VIP Channels on Our ADX M5 Strategy

Developers, signal community owners, and trading startups can license a private **`adx_live_*` API Key** to consume every verified M5 signal and confirmed broker outcome directly from our engine store in milliseconds — via **REST**, persistent **Server-Sent Events (SSE)**, or **HMAC-SHA256 Signed Webhooks**.

---

## 🔐 Authentication

Pass your commercial key in either HTTP header:

```http
X-API-KEY: adx_live_your_licensed_key
```

or

```http
Authorization: Bearer adx_live_your_licensed_key
```

---

## 📡 Endpoints

| Method | Route | Description |
| :--- | :--- | :--- |
| `GET` | `/api/v1/signals/latest` | Newest active or graded ADX M5 signal + `next_check` timestamp (`?market=otc\|live`). |
| `GET` | `/api/v1/signals` | Signal history, newest first (`limit`, `market`, `status`, `since`). |
| `GET` | `/api/v1/signals/{id}` | Single signal with its broker-confirmed graded result. |
| `GET` | `/api/v1/signals/stream` | Real-time **Server-Sent Events (SSE)**: `ready`, `signal.created`, `signal.result`, `signal.unverified`. |
| `GET` | `/api/v1/stats?days=7` | Verified broker-candle win rate (`1` to `90` days). |
| `GET` | `/api/v1/pairs` | Eligible Forex pairs currently scanned, with live payout percentages. |
| `GET` | `/api/v1/engine/status` | Engine uptime telemetry, scan counts, and next epoch schedule. |
| `GET` | `/api/v1/me` | Active API key permissions, rate limits, and expiry. |

---

## 🔔 Cryptographic Webhooks (`X-ADX-Signature`)

Register an HTTPS webhook URL with our desk to receive instant push notifications:

- **Envelope:** `{ "event": "signal.created" | "signal.result", "created_at": "...", "data": { ...signal } }`
- **Header:** `X-ADX-Signature: t=<unix>,v1=<hex_hmac_sha256>`
- **Signature Verification:** `HMAC_SHA256(webhook_secret, f"{t}.{raw_body}")`
- **Ready-to-Use Verifier:** [`src/adx_core/vault/signature.py`](../src/adx_core/vault/signature.py) & [`examples/webhook_ingress_node.py`](../examples/webhook_ingress_node.py)

---

## ⚡ Integration Harnesses Included

- **Async DAG SSE Signal Router:** [`examples/stream_signal_router.py`](../examples/stream_signal_router.py)
- **FastAPI Verified Webhook Ingress:** [`examples/webhook_ingress_node.py`](../examples/webhook_ingress_node.py)
- **Kernel & Vault Diagnostics:** [`examples/attach_dedicated_node.py`](../examples/attach_dedicated_node.py)

---

## 📊 Rate Limits & Error Codes

| Status | Error Code | Description |
| :---: | :--- | :--- |
| `400` | `invalid_query` | Invalid query parameter. |
| `401` | `missing_key` / `invalid_key` | Missing or invalid API key. |
| `403` | `key_expired` / `key_revoked` | Key expired or disabled — contact support. |
| `404` | `not_found` | Signal ID not found. |
| `429` | `rate_limited` / `too_many_streams` | Rate limit reached or >3 open SSE streams. |
| `503` | `api_disabled` | Scheduled maintenance pause. |

---

## 🛒 Request Your Commercial Strategy API Key
Contact **[@YouKnowWho_am](https://t.me/YouKnowWho_am)** on Telegram for commercial API pricing and webhook provisioning.
