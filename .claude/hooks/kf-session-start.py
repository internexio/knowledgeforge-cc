#!/usr/bin/env python3
"""
kf-session-start.py — KnowledgeForge SessionStart Hook
Hook type: SessionStart
Purpose: On session start, detect whether this is a fresh session, a resume,
         or a post-compaction start. Inject the appropriate amount of context
         from .kf/state/ so Claude picks up the right mode and intent.

Also loads project config (Gas City Pattern #4):
  Reads ~/.claude/kf-config.toml (user-level) and .claude/kf-config.toml
  (project-level). Validates guardrails and injects relevant config context.

Session type detection:
  - Fresh start: no .kf/state/ or no state files → exit 0
  - Resume: transcript > 5 entries and state files exist → inject full context
  - Post-compact: transcript ≤ 5 entries (or empty) and state files exist → inject minimal context

Graceful degradation: any failure → exit 0 (never block session start).
Output: {"additionalContext": "..."} or nothing (exit 0).

Env vars: CLAUDE_PROJECT_DIR — project root (fallback: cwd)
"""

import sys
import json
import os
from pathlib import Path

# ─── Configuration ────────────────────────────────────────────────────────────

RESUME_TRANSCRIPT_THRESHOLD = 5
SESSION_SUMMARY_PREVIEW_CHARS = 300

# Project config filenames (Gas City Pattern #4)
_USER_CONFIG_PATH    = Path.home() / ".claude" / "kf-config.toml"
_PROJECT_CONFIG_NAME = ".claude/kf-config.toml"   # relative to project root

# Keys that are protected — project config may not override these
_GUARDRAIL_KEYS: frozenset[str] = frozenset({
    "permission_model",
    "capability_boundaries",
    "risk_tiers",
    "novelty_threshold",
    "reuse_threshold",
})


# ─── Project config loader (Pattern #4) ──────────────────────────────────────

def _parse_toml_simple(text: str) -> dict:
    """
    Minimal TOML parser for flat key=value + [section] structure.
    Handles: string, int, float, bool, list-of-strings.
    Does NOT handle: nested tables, inline tables, multi-line strings, dates.
    Falls back to {} on any unrecognised syntax rather than raising.
    """
    result: dict = {}
    current_section: dict = result
    current_key: str = ""

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        # Section header
        if line.startswith("[") and line.endswith("]"):
            section_name = line[1:-1].strip()
            if "." in section_name:
                # Nested section (e.g. [permission_model.risk_tiers]) — reject guardrail
                top = section_name.split(".")[0]
                if top in _GUARDRAIL_KEYS:
                    sys.stderr.write(
                        f"[kf-session-start] ERROR: project config attempted to override "
                        f"protected key '{section_name}'. Override ignored.\n"
                    )
                    current_section = {}   # orphan — writes go nowhere
                    continue
            if section_name in _GUARDRAIL_KEYS:
                sys.stderr.write(
                    f"[kf-session-start] ERROR: project config attempted to override "
                    f"protected section '[{section_name}]'. Override ignored.\n"
                )
                current_section = {}  # orphan
                continue
            result.setdefault(section_name, {})
            current_section = result[section_name]
            continue
        # Key = value
        if "=" in line:
            k, _, v = line.partition("=")
            k = k.strip()
            v = v.strip().split("#")[0].strip()  # strip inline comment
            # Reject guardrail keys at any level
            if k in _GUARDRAIL_KEYS:
                sys.stderr.write(
                    f"[kf-session-start] ERROR: project config attempted to override "
                    f"protected key '{k}'. Override ignored.\n"
                )
                continue
            # Parse value
            if v.lower() == "true":
                current_section[k] = True
            elif v.lower() == "false":
                current_section[k] = False
            elif v.startswith('"') and v.endswith('"'):
                current_section[k] = v[1:-1]
            elif v.startswith("'") and v.endswith("'"):
                current_section[k] = v[1:-1]
            elif v.startswith("[") and v.endswith("]"):
                # Simple list of strings/ints
                inner = v[1:-1].strip()
                if not inner:
                    current_section[k] = []
                else:
                    items = [i.strip().strip('"').strip("'") for i in inner.split(",")]
                    current_section[k] = [i for i in items if i]
            else:
                try:
                    current_section[k] = int(v)
                except ValueError:
                    try:
                        current_section[k] = float(v)
                    except ValueError:
                        current_section[k] = v  # keep as string

    return result


def load_project_config(project_root: Path) -> dict:
    """
    Load and merge project config from user-level and project-level TOML files.
    Layering: user-level < project-level.
    Returns merged config dict (may be empty if no config files exist).
    """
    merged: dict = {}

    for config_path in [_USER_CONFIG_PATH, project_root / _PROJECT_CONFIG_NAME]:
        if not config_path.exists():
            continue
        try:
            text = config_path.read_text(encoding="utf-8")
            parsed = _parse_toml_simple(text)
            # Shallow merge: project-level overwrites user-level sections
            for section, values in parsed.items():
                if isinstance(values, dict):
                    merged.setdefault(section, {})
                    merged[section].update(values)
                else:
                    merged[section] = values
        except Exception as e:
            sys.stderr.write(f"[kf-session-start] Could not read {config_path}: {e}\n")

    return merged


def build_config_context(config: dict) -> str:
    """Build context lines from project config to inject into session start."""
    lines = []

    session_cfg = config.get("session", {})
    project_ctx = session_cfg.get("project_context", "").strip()
    if project_ctx:
        lines.append(f"Project context: {project_ctx}")

    routing_cfg = config.get("routing", {})
    if routing_cfg.get("disabled"):
        lines.append("KF routing: disabled for this project (pass-through mode)")
    modes_blocked = routing_cfg.get("modes_blocked", [])
    if modes_blocked:
        lines.append(f"Modes blocked in this project: {', '.join(modes_blocked)}")

    accretion_cfg = config.get("accretion", {})
    wiki_path = accretion_cfg.get("wiki_path", "")
    if wiki_path:
        lines.append(f"Project wiki path: {wiki_path}")

    conv_cfg = config.get("convergence_loop", {})
    if conv_cfg.get("enabled") is False:
        lines.append("Convergence loop: disabled for this project")

    return "\n".join(lines)

# ─── State directory resolution ───────────────────────────────────────────────

def get_state_dir() -> Path:
    project_root = Path(os.environ.get("CLAUDE_PROJECT_DIR", Path.cwd()))
    return project_root / ".kf" / "state"


def read_state_file(state_dir: Path, filename: str, default: str = "") -> str:
    try:
        path = state_dir / filename
        if not path.exists():
            return default
        return path.read_text(encoding="utf-8").strip()
    except Exception as e:
        sys.stderr.write(f"[kf-session-start] Could not read {filename}: {e}\n")
        return default


def has_any_state(state_dir: Path) -> bool:
    """Return True if at least one meaningful state file exists."""
    for filename in ("active_mode", "original_intent", "session_summary.md"):
        try:
            p = state_dir / filename
            if p.exists() and p.stat().st_size > 0:
                return True
        except Exception:
            pass
    return False

# ─── Context builders ─────────────────────────────────────────────────────────

def build_resume_context(mode: str, intent: str, chain_step: str, summary: str) -> str:
    lines = ["[KF Session Resume]"]
    if mode:
        lines.append(f"Mode: {mode}")
    if intent:
        lines.append(f"Original intent: {intent}")
    if chain_step and chain_step != "none":
        lines.append(f"Chain: {chain_step}")

    if summary:
        lines.append("")
        lines.append("Session summary:")
        preview = summary[:SESSION_SUMMARY_PREVIEW_CHARS]
        if len(summary) > SESSION_SUMMARY_PREVIEW_CHARS:
            preview += "..."
        lines.append(preview)

    lines.append("")
    lines.append("State files available: .kf/state/")
    return "\n".join(lines)


def build_postcompact_context(mode: str, intent: str) -> str:
    lines = ["[KF Post-Compaction Resume]"]
    if mode:
        lines.append(f"Mode: {mode}")
    if intent:
        lines.append(f"Original intent: {intent}")
    return "\n".join(lines)

# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    try:
        raw_input = sys.stdin.read()
        hook_input = json.loads(raw_input) if raw_input.strip() else {}
    except Exception as e:
        sys.stderr.write(f"[kf-session-start] Could not parse hook input: {e}\n")
        sys.exit(0)

    # Load project config (Gas City Pattern #4) — always runs, even for fresh sessions
    project_root = Path(os.environ.get("CLAUDE_PROJECT_DIR", Path.cwd()))
    try:
        project_config = load_project_config(project_root)
        config_context = build_config_context(project_config) if project_config else ""
    except Exception as e:
        sys.stderr.write(f"[kf-session-start] Project config load failed: {e}\n")
        config_context = ""

    state_dir = get_state_dir()

    # Fresh start — no state directory, nothing to inject
    if not state_dir.exists():
        sys.exit(0)

    # No meaningful state files — fresh session
    if not has_any_state(state_dir):
        sys.exit(0)

    # Read transcript for session type detection
    transcript = hook_input.get("transcript", [])
    if not isinstance(transcript, list):
        transcript = []

    transcript_len = len(transcript)

    # Read state
    mode = read_state_file(state_dir, "active_mode")
    intent = read_state_file(state_dir, "original_intent")
    chain_step = read_state_file(state_dir, "chain_step")
    summary = read_state_file(state_dir, "session_summary.md")

    # If neither mode nor intent survived, nothing useful to inject
    # (but still inject project config context if present)
    if not mode and not intent:
        if config_context:
            output = {"additionalContext": f"[KF Project Config]\n{config_context}"}
            print(json.dumps(output))
        sys.exit(0)

    # Determine session type and build context
    if transcript_len > RESUME_TRANSCRIPT_THRESHOLD:
        # Resume: inject full context
        context = build_resume_context(mode, intent, chain_step, summary)
    else:
        # Post-compact or empty transcript with state: inject minimal context
        context = build_postcompact_context(mode, intent)

    # Append project config context if present
    if config_context:
        context = context + "\n\n[KF Project Config]\n" + config_context

    # If context collapsed to just the header line, don't inject
    if not context.strip() or context.strip() in ("[KF Session Resume]", "[KF Post-Compaction Resume]"):
        sys.exit(0)

    output = {"additionalContext": context}
    print(json.dumps(output))
    sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        sys.stderr.write(f"[kf-session-start] Unhandled exception: {e}\n")
        sys.exit(0)
