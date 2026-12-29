"""
Enterprise Bootstrapper: Dedicated Quotex Server Node & Zero-Trust Attestation.

Demonstrates the local FSM lifecycle, monotonic M5 epoch alignment, binary
envelope framing, and remote strategy vault boundary check.

Note: Proprietary ADX M5 strategy execution requires an authorized commercial
license & Dedicated Quotex Server provisioned via Telegram: @YouKnowWho_am
"""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from adx_core.kernel import ExecutionState, MonotonicEpochScheduler, SessionFSM
from adx_core.orchestrator import CircuitBreakerPolicy, DedicatedNodeDescriptor, DedicatedNodeMonitor, LossRecoveryTier
from adx_core.protocol import BinaryEnvelopeCodec
from adx_core.telemetry import LatencyRingBuffer
from adx_core.vault import OpaqueVaultError, RemoteVaultProxy, ZeroTrustAttestor


async def bootstrap_diagnostics() -> None:
    scheduler = MonotonicEpochScheduler(epoch_seconds=300, pre_scan_lead_s=45)
    window = scheduler.current_window()

    fsm = SessionFSM(ExecutionState.DISCONNECTED)
    fsm.transition(ExecutionState.STANDBY, reason="node_initialized")
    fsm.transition(ExecutionState.ARMED, reason="operator_guardrails_loaded")
    fsm.transition(ExecutionState.SCANNING, reason="dedicated_server_attached")

    attestation = ZeroTrustAttestor.build_attestation(license_salt="demo-local-probe")
    node = DedicatedNodeMonitor(
        DedicatedNodeDescriptor(
            node_label="DEDICATED-QUOTEX-NODE-01",
            account_mode="demo",
            offline_continuity=True,
            persistent_browser_session=True,
        )
    )
    node.record_heartbeat()

    policy = CircuitBreakerPolicy(
        preset_name="Balanced",
        stop_loss_usd=50.0,
        profit_target_usd=100.0,
        max_losing_streak=3,
        min_payout_pct=80,
        late_entry_guard_seconds=20,
        recovery_tier=LossRecoveryTier.GENTLE,
    )

    frame = BinaryEnvelopeCodec.encode(
        opcode=0x01,
        sequence=1,
        payload=json.dumps({"node": attestation.node_id, "epoch": window.epoch_index}).encode(),
    )
    header, _ = BinaryEnvelopeCodec.decode(frame)

    ring = LatencyRingBuffer(capacity=128)
    for sample in (8.4, 9.1, 11.2, 7.9, 10.5):
        ring.observe(sample)

    print("=== CB TRADERS BD · ADX M5 KERNEL DIAGNOSTICS ===")
    print(f"Node ID          : {attestation.node_id} ({attestation.platform_sig})")
    print(f"FSM State        : {fsm.state.value} (transitions={len(fsm.audit_log)})")
    print(f"M5 Epoch Index   : {window.epoch_index} | Close in {window.remaining_ms / 1000:.1f}s")
    print(f"Wire Frame Codec : magic=0x{header.magic:08X} ver={header.version} bytes={header.payload_len}")
    print(f"Dedicated Node   : healthy={node.is_healthy()} | offline_247={node.descriptor.offline_continuity}")
    print(f"Guardrail Status : {policy.evaluate_circuit_status(session_pnl=0.0, current_streak=0)}")
    print(f"Latency Telemetry: {ring.snapshot()}")

    vault = RemoteVaultProxy(vault_uri="https://adx.cbtradersbd.com")
    try:
        await vault.evaluate_remote_epoch(attestation, window.epoch_index)
    except OpaqueVaultError as notice:
        print(f"\n[VAULT BOUNDARY] {notice}")


if __name__ == "__main__":
    asyncio.run(bootstrap_diagnostics())
