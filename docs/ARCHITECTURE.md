# 🏗️ ADX M5 Distributed System Architecture & Deterministic FSM

<div align="center">
  <img src="../assets/02-live-market-scanner.jpg" alt="ADX M5 Live Market Scanner" width="100%" />
</div>

---

## 1. Multi-Plane Zero-Trust Execution Lifecycle

The **CB Traders BD ADX M5 Autonomous Engine** isolates all proprietary signal computation, dual-stage broker candle verification, and adaptive recovery orchestration strictly inside our protected backend **Core Vault**. Client panels, browser execution nodes, and Strategy API consumers exchange only cryptographically signed envelopes (`ADX5` wire frames / `HMAC-SHA256` webhooks).

```mermaid
sequenceDiagram
    autonumber
    participant M as Quotex OTC & Live FX Bus
    participant C as Monotonic M5 Epoch Scheduler
    participant V as 🔒 Encrypted ADX M5 Core Vault
    participant D as ⚡ 24/7 Dedicated Quotex Server
    participant P as 🖥️ Liquid Glass Terminal
    participant A as 🔌 Signal API v1 / Webhooks

    M->>C: Continuous tick stream & confirmed M5 candles
    C->>V: Synchronized pre-close epoch trigger (300s boundary)
    V->>V: Opaque Multi-Layer M5 Evaluation & Confirmed Re-Check
    alt Verified M5 Setup
        V-->>D: Signed Execution Directive + Server Guardrails
        V-->>P: Live Signal Card + Countdown + Manual Copy
        V-->>A: SSE Event (signal.created) + HMAC-SHA256 Webhook
        D->>M: Exact M5 Open Order (with Fair-Price Late-Entry Guard)
        M-->>V: Confirmed Broker Candle Settlement
        V->>V: Automated Outcome Grading (WIN Direct / MTG-1 / LOSS / DRAW)
        V-->>D: Update Session FSM, PnL & Circuit Breakers
        V-->>P: Real-Time Equity & Verified Trade Journal
        V-->>A: SSE Event (signal.result) + Signed Result Webhook
    else Sub-Threshold / Choppy Market
        V->>V: Deterministic Noise Rejection (Zero Forced Entries)
    end
```

---

## 2. Deterministic Session Finite-State Machine (`src/adx_core/kernel/state_machine.py`)

Every automated execution session is governed by a strict finite-state machine prohibiting invalid state transitions or overlapping signal entries:

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> Standby: Hardware Attestation Passed
    Standby --> Armed: Operator Sets SL / TP / Preset & Presses Start
    Armed --> Scanning: Dedicated Quotex Server Heartbeat Healthy
    Scanning --> InEntry: Verified M5 Signal + Fair-Price Guard Passed
    InEntry --> InRecoveryStep: Entry Missed & MTG Step Authorized
    InEntry --> Grading: Direct Settlement
    InRecoveryStep --> Grading: Recovery Settlement
    Grading --> Scanning: Within SL / TP / Streak Limits
    Grading --> HaltedProfitTarget: Profit Target Reached
    Grading --> HaltedStopLoss: Stop Loss Guard Triggered
    Grading --> HaltedStreakGuard: Max Losing Streak Reached
    Armed --> HaltedKillSwitch: Operator or Admin Kill Switch
    Scanning --> HaltedKillSwitch: Operator or Admin Kill Switch
    HaltedProfitTarget --> [*]
    HaltedStopLoss --> [*]
    HaltedStreakGuard --> [*]
    HaltedKillSwitch --> [*]
```

---

## 3. Wire Contract & Kernel Modules

- **Protobuf Wire Definition:** [`proto/adx_m5_wire.proto`](../proto/adx_m5_wire.proto)
- **Monotonic M5 Clock Sync:** [`src/adx_core/kernel/clock_sync.py`](../src/adx_core/kernel/clock_sync.py)
- **Async DAG Dispatch Pipeline:** [`src/adx_core/kernel/pipeline.py`](../src/adx_core/kernel/pipeline.py)
- **Zero-Copy Binary Envelope Codec:** [`src/adx_core/protocol/frame_codec.py`](../src/adx_core/protocol/frame_codec.py)
- **Opaque Strategy Vault Boundary:** [`src/adx_core/vault/strategy_gate.py`](../src/adx_core/vault/strategy_gate.py)

---

## 💬 Contact CB Traders BD
- **Direct Telegram:** [@YouKnowWho_am](https://t.me/YouKnowWho_am)
- **Official Channel:** [CB Traders BD](https://t.me/+R_kEsY9yqkA1NDI1)
- **Live Swagger API Docs:** [https://api1.api.cbtradersbd.com/docs](https://api1.api.cbtradersbd.com/docs)
