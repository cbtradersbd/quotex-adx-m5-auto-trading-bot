# 🏗️ ADX M5 System Architecture & Node-Graph Topology

<div align="center">
  <img src="../assets/node-graph-architecture.svg" alt="ADX M5 Node Graph Architecture" width="100%" />
</div>

---

## 1. High-Level Execution Lifecycle

The **CB Traders BD ADX M5 Autonomous Engine** is built on a strictly isolated **Zero-Trust Server-Side Vault** architecture. Market ingestion, M5 strategy evaluation, confirmed candle re-verification, and outcome grading all execute exclusively inside our protected backend infrastructure — ensuring **zero proprietary strategy leakage** to browsers, extensions, or API consumers.

```mermaid
sequenceDiagram
    autonumber
    participant M as Quotex OTC & Live FX Feed
    participant V as 🔒 ADX M5 Core Vault (Server-Only)
    participant D as ⚡ Dedicated Quotex Server (24/7)
    participant P as 🖥️ Liquid Glass Control Panel
    participant A as 🔌 Signal API v1 / Webhooks

    M->>V: Continuous real-time ticks & confirmed candles
    Note over V: Pre-close synchronized M5 scan<br/>Highest-payout open Forex pairs (80%+)
    V->>V: Dual-Stage Confluence & Confirmed Candle Check
    alt Valid M5 Setup Verified
        V-->>D: Encrypted Auto-Trade Sync + Stake Plan
        V-->>P: Live Signal Card + Countdown + Copy Action
        V-->>A: SSE Event (signal.created) + HMAC-SHA256 Webhook
        D->>M: Execute Exact M5 Open Entry (300s)
        M-->>V: Confirmed Broker Candle Close
        V->>V: Grade Outcome (WIN Direct / WIN MTG-1 / LOSS / DRAW)
        V-->>D: Update Session PnL, SL/TP & Loss Recovery State
        V-->>P: Live Equity Curve & Verified Trade Journal
        V-->>A: SSE Event (signal.result) + Signed Result Webhook
    else Choppy / Sub-Threshold Market
        V->>V: Strict Noise Rejection (No Forced Signals)
    end
```

---

## 2. Core Pipeline Nodes

### Node 01 · Market Ingestion & Payout Filter
- Continuously monitors all open **Quotex Forex pairs** (both **24/7 OTC** and **Live Forex** markets simultaneously).
- Automatically excludes high-noise non-forex instruments (crypto, commodities, stocks) to maintain institutional precision.
- Prioritizes the **highest-payout eligible currency pair** above the configured minimum payout threshold (default `80%+`).

### Node 02 · 🔒 Proprietary ADX M5 Core Vault
- Dedicated exclusively to the **5-Minute (`M5` / `300s`)** timeframe.
- Evaluates setups before the candle close and runs a **dual-stage re-verification** against confirmed broker candle data before publishing.
- Enforces **One Active Signal at a Time**: while a signal's entry candle or `MTG-1` recovery step is active, overlapping conflicting signals are automatically suppressed.
- **Zero Strategy Exposure:** No indicator weights, internal thresholds, or signal formulas are ever sent to client devices, browser loaders, or API responses.

### Node 03 · Autonomous Execution & Risk Orchestrator
- Computes exact stake sizes server-side for every signal step according to the user's configured rules:
  - **Stop Loss Guard** & **Daily Profit Target**
  - **Maximum Losing Streak Protection**
  - **Optional MTG-1 Step & Multiplier**
  - **Smart Cross-Signal Loss Recovery** (`Off`, `Gentle`, `Moderate`, `Aggressive`)
- Automatically halts execution the instant any profit target, stop loss, balance floor, or streak threshold is reached.

### Node 04 · Confirmed Broker-Candle Outcome Grader
- Every published signal is automatically graded against the **confirmed broker candle close** (`WIN (direct)`, `WIN (MTG-1)`, `LOSS`, or `DRAW`).
- Win-rate analytics and trade journals are 100% machine-verified — never manually edited or simulated.

---

## 3. State Machine of an Automated Trading Session

```mermaid
stateDiagram-v2
    [*] --> Standby: Panel Connected
    Standby --> Armed: User Sets SL / TP / Stake & Clicks START
    Armed --> Scanning: Waiting for Verified M5 Signal
    Scanning --> InTrade: Exact M5 Open Execution
    InTrade --> MTG1: Entry Missed & MTG-1 Enabled
    InTrade --> Grading: Entry Won / Direct Close
    MTG1 --> Grading: Recovery Candle Close
    Grading --> RiskCheck: Update PnL & Equity Curve
    RiskCheck --> Scanning: Within SL / TP / Streak Limits
    RiskCheck --> AutoStopped: Profit Target Reached
    RiskCheck --> AutoStopped: Stop Loss / Streak Limit Reached
    AutoStopped --> [*]
```

---

## 💬 Want Full Access or a Live Walkthrough?
- **Direct Developer Telegram:** [@YouKnowWho_am](https://t.me/YouKnowWho_am)
- **Official Telegram Channel:** [CB Traders BD](https://t.me/+R_kEsY9yqkA1NDI1)
- **Live Swagger Docs:** [https://api1.api.cbtradersbd.com/docs](https://api1.api.cbtradersbd.com/docs)
