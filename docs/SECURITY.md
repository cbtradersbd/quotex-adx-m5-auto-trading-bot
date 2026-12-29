# 🛡️ Enterprise Zero-Trust Security Architecture

Security and intellectual property protection are foundational to the **CB Traders BD ADX M5 Autonomous Engine**. Every access tier — from member dashboards and browser auto-traders to commercial Signal API keys — enforces strict cryptographic isolation.

---

## 1. Zero Strategy & Secret Exposure
- **100% Server-Side Vault:** All proprietary M5 strategy math, dual-stage candle verification logic, and broker ingestion credentials remain exclusively inside isolated backend memory.
- **Clean Client Payloads:** Browser scripts, extensions, and API responses contain zero proprietary indicators, thresholds, or upstream credentials.
- **Automated Secret Audits:** Production builds are verified to ensure zero server secrets or internal keys ever reach client bundles.

## 2. One License Key · One Bound Device
- **Cryptographic Key Hashing:** License keys are displayed once upon generation and stored exclusively as keyed HMAC digests.
- **Hardware & Device Secret Binding:** Upon first activation, a unique device secret is bound alongside browser and OS fingerprints.
- **Anti-Sharing & Anti-Hijack Protection:**
  - Attempting to activate an already-bound key on a second device is automatically blocked.
  - Stolen or copied session cookies without the matching local device secret are immediately rejected and terminated.
  - Concurrent usage from conflicting network locations automatically invalidates the compromised session.

## 3. Single-Browser Auto-Trade Pairing
- **8-Character One-Time Pairing Code:** Valid for 10 minutes and strictly single-use.
- **One Active Execution Node per License:** Prevents duplicate or conflicting trades across multiple tabs or browsers.
- **Version Enforcement & Kill Switches:** Outdated execution clients are automatically halted on heartbeat, and administrators maintain instant global or per-account emergency stop controls.

## 4. Cryptographic API & Webhook Integrity
- **Scoped API Keys (`adx_live_*`):** Per-client rate limits, market permissions (`otc` / `live`), expiration schedules, and live usage metering.
- **HMAC-SHA256 Signed Webhooks:** Every outbound webhook includes a timestamped signature (`X-ADX-Signature: t=...,v1=...`) verified with constant-time comparison to block spoofing and replay attacks.
- **Full Audit Logging:** Every activation, login, pairing event, configuration change, and blocked anomaly is recorded with timestamps.

---

## 🔒 Security Inquiries & Enterprise Licensing
For dedicated security audits, private single-tenant deployments, or commercial licensing, contact **[@YouKnowWho_am](https://t.me/YouKnowWho_am)** on Telegram.
