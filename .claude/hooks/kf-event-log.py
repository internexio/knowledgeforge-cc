#!/usr/bin/env python3
"""
kf-event-log.py — KnowledgeForge Shared Event Log Utility
Version: 1.0.0  (KF 6.6.2 / Gas City Pattern #3 — Event Bus for Hooks)

NOT a hook itself — imported as a utility module by other hooks and components.

Log path:    ~/.claude/logs/kf-events.jsonl
Format:      Append-only JSONL, one JSON object per line

Event tiers:
  critical  — sync write, 2-attempt retry, max 50ms total budget
  optional  — fire-and-forget; exceptions are suppressed after logging to stderr

Privacy guardrail
  NEVER log raw prompt content, user messages, or PII.
  Log signal vectors (mode, decision_type, signals matched) and typed payloads.
  The PII_FIELDS blocklist is enforced at write time — blocked fields are dropped
  with a stderr warning. If you are unsure whether a field is PII, omit it.

Standard event types (KF-cc):
  route.decision        — Gemini classified and a mode was (or wasn't) activated
  route.chain           — a multi-mode chain was declared
  accretion.candidate   — Module 21 gate identified a candidate
  accretion.filed       — candidate was filed to wiki / MemPalace
  accretion.skipped     — candidate was suppressed (duplicate, low grounding, etc.)
  session.start         — SessionStart hook fired
  session.stop          — Stop hook fired
  hook.error            — a hook failed (any hook, non-fatal)
  compact.pre           — pre-compaction snapshot taken
  compact.post          — post-compaction state restored

Convergence loop events (KF-cc adversarial verification):
  convergence.round_1   — first adversarial pass started
  convergence.round_2   — second adversarial pass started (HIGH/CRITICAL persisted)
  convergence.converged — loop closed cleanly (no new HIGH/CRITICAL)
  convergence.unresolved — loop exhausted; persistent findings surfaced to user

Nightwatch-prefixed types (reserved, not used by KF-cc):
  nw.bead.dispatched    — a Nightwatch bead was dispatched
  nw.auth.failed        — authentication attempt failed
  nw.quarantine.entered — entity entered quarantine state
  nw.recipe.executed    — a Nightwatch recipe completed
"""

from __future__ import annotations

import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# ─── Constants ────────────────────────────────────────────────────────────────

LOG_PATH = Path.home() / ".claude" / "logs" / "kf-events.jsonl"

# Fields that must never appear in any log entry (PII / raw content guardrail).
# Checked at write time; blocked fields are dropped with a stderr notice.
PII_FIELDS: frozenset[str] = frozenset({
    "prompt",
    "user_message",
    "user_prompt",
    "raw_prompt",
    "email",
    "name",
    "full_name",
    "first_name",
    "last_name",
    "content",
    "body",
    "text",
    "message",
})

# Valid event-type prefixes (checked as prefix, not exact match)
VALID_PREFIXES: tuple[str, ...] = (
    "route.",
    "accretion.",
    "session.",
    "hook.",
    "compact.",
    "convergence.",
    "nw.",
)

# Tier constants
CRITICAL = "critical"
OPTIONAL  = "optional"

# Critical write budget: 2 attempts, max 50ms each
CRITICAL_MAX_ATTEMPTS = 2
CRITICAL_TIMEOUT_S    = 0.050


# ─── PII scrubber ─────────────────────────────────────────────────────────────

def _scrub_pii(payload: dict[str, Any]) -> dict[str, Any]:
    """Return payload with PII fields removed. Warns to stderr for each hit."""
    clean = {}
    for k, v in payload.items():
        if k.lower() in PII_FIELDS:
            sys.stderr.write(
                f"[kf-event-log] WARNING: PII field '{k}' blocked from event log\n"
            )
        else:
            clean[k] = v
    return clean


# ─── Core write ───────────────────────────────────────────────────────────────

def _write_entry(entry: dict[str, Any]) -> None:
    """Write one JSON line to the log file. Creates the file/dirs if absent."""
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(entry, separators=(",", ":"), ensure_ascii=False) + "\n"
    with open(LOG_PATH, "a", encoding="utf-8") as fh:
        fh.write(line)


# ─── Public API ───────────────────────────────────────────────────────────────

def log_event(
    event_type: str,
    payload: dict[str, Any] | None = None,
    *,
    tier: str = OPTIONAL,
    session_id: str = "",
) -> bool:
    """
    Log a structured event.

    Parameters
    ----------
    event_type : str
        Dot-namespaced event type (e.g. "route.decision", "nw.bead.dispatched").
        Must start with a recognised prefix; unknown prefixes are accepted with
        a stderr warning so new types don't hard-fail.
    payload : dict, optional
        Event-specific data. PII fields are stripped before writing.
    tier : str
        CRITICAL (sync, retried) or OPTIONAL (fire-and-forget).
    session_id : str
        Claude Code session identifier, if available.

    Returns
    -------
    bool
        True if the event was written successfully, False otherwise.
    """
    if payload is None:
        payload = {}

    # Warn on unknown prefix but don't block
    if not any(event_type.startswith(p) for p in VALID_PREFIXES):
        sys.stderr.write(
            f"[kf-event-log] WARNING: unknown event prefix in '{event_type}'\n"
        )

    # Scrub PII from payload
    safe_payload = _scrub_pii(payload)

    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
    entry: dict[str, Any] = {
        "ts":         ts,
        "event":      event_type,
        "tier":       tier,
        "session_id": session_id,
    }
    if safe_payload:
        entry["data"] = safe_payload

    if tier == CRITICAL:
        for attempt in range(1, CRITICAL_MAX_ATTEMPTS + 1):
            t0 = time.monotonic()
            try:
                _write_entry(entry)
                return True
            except OSError as exc:
                elapsed = time.monotonic() - t0
                remaining = CRITICAL_TIMEOUT_S - elapsed
                sys.stderr.write(
                    f"[kf-event-log] CRITICAL write attempt {attempt} failed: {exc}\n"
                )
                if attempt < CRITICAL_MAX_ATTEMPTS and remaining > 0:
                    time.sleep(min(0.005, remaining))
        return False
    else:
        # OPTIONAL: fire-and-forget
        try:
            _write_entry(entry)
            return True
        except Exception as exc:
            sys.stderr.write(f"[kf-event-log] optional write failed (suppressed): {exc}\n")
            return False


# ─── Convenience wrappers ─────────────────────────────────────────────────────

def log_route_decision(
    session_id: str,
    mode: str,
    decision_type: str,
    signals: list[str],
    cached: bool = False,
    fingerprint: str = "",
) -> bool:
    """Log a routing decision (optional tier — non-blocking)."""
    return log_event(
        "route.decision",
        {
            "mode":          mode,
            "decision_type": decision_type,
            "signals":       signals,
            "cached":        cached,
            "fingerprint":   fingerprint,
        },
        tier=OPTIONAL,
        session_id=session_id,
    )


def log_route_chain(
    session_id: str,
    chain: list[str],
    decision_type: str,
    risk_tier: str = "",
) -> bool:
    """Log a multi-mode chain declaration (optional tier)."""
    return log_event(
        "route.chain",
        {
            "chain":         chain,
            "decision_type": decision_type,
            "risk_tier":     risk_tier,
        },
        tier=OPTIONAL,
        session_id=session_id,
    )


def log_accretion(
    event_subtype: str,
    session_id: str,
    reason: str = "",
    fingerprint: str = "",
    wiki_path: str = "",
    importance: int = 0,
) -> bool:
    """
    Log an accretion gate event.
    event_subtype: 'candidate' | 'filed' | 'skipped'
    """
    return log_event(
        f"accretion.{event_subtype}",
        {
            "reason":      reason,
            "fingerprint": fingerprint,
            "wiki_path":   wiki_path,
            "importance":  importance,
        },
        tier=OPTIONAL,
        session_id=session_id,
    )


def log_convergence(
    event_subtype: str,
    session_id: str,
    round_num: int = 0,
    findings_count: int = 0,
) -> bool:
    """
    Log a convergence loop event.
    event_subtype: 'round_1' | 'round_2' | 'converged' | 'unresolved'
    """
    return log_event(
        f"convergence.{event_subtype}",
        {
            "round":          round_num,
            "findings_count": findings_count,
        },
        tier=OPTIONAL,
        session_id=session_id,
    )


def log_hook_error(
    hook_name: str,
    error_msg: str,
    session_id: str = "",
) -> bool:
    """Log a non-fatal hook error (critical tier — ensure it reaches the log)."""
    return log_event(
        "hook.error",
        {
            "hook":  hook_name,
            "error": error_msg[:500],  # cap at 500 chars
        },
        tier=CRITICAL,
        session_id=session_id,
    )


def log_session(
    event_subtype: str,
    session_id: str,
    session_type: str = "",
) -> bool:
    """Log session start/stop (critical tier — helps diagnose partial runs)."""
    return log_event(
        f"session.{event_subtype}",
        {"session_type": session_type},
        tier=CRITICAL,
        session_id=session_id,
    )


# ─── CLI self-test ────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print(f"kf-event-log self-test — writing to {LOG_PATH}")
    ok1 = log_event("session.start", {"session_type": "selftest"}, tier=CRITICAL, session_id="test-000")
    ok2 = log_route_decision("test-000", mode="builder", decision_type="evaluative",
                             signals=["create", "build"], cached=False, fingerprint="abc12345")
    ok3 = log_accretion("candidate", "test-000", reason="novel pattern", fingerprint="def67890")
    ok4 = log_convergence("round_1", "test-000", round_num=1, findings_count=2)
    ok5 = log_convergence("converged", "test-000", round_num=2, findings_count=0)

    # PII guardrail test — should strip 'email' field with stderr warning
    ok6 = log_event("route.decision", {"mode": "expert", "email": "test@example.com"}, session_id="test-000")

    all_ok = all([ok1, ok2, ok3, ok4, ok5, ok6])
    print(f"All writes: {'OK' if all_ok else 'SOME FAILED'}")
    print(f"Last 6 lines of {LOG_PATH}:")
    lines = LOG_PATH.read_text().splitlines()
    for line in lines[-6:]:
        print(" ", line[:120])
