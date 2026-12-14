#!/usr/bin/env bash
# br-prime-safe.sh — graceful wrapper for `br prime`.
#
# Replaces a bare `br prime` hook command in
# settings.json. Handles three failure modes that the raw command cannot:
#   1. br not found (FileNotFoundError → silently exits 0)
#   2. beads integration disabled in kf-integrations.yaml (exits 0)
#   3. br exits non-zero (exits 0 — never blocks session/compaction)
#
# Integration check: reads enabled field from ~/.claude/kf-integrations.yaml.
# If the file is missing or unparseable, defaults to enabled (fail-open).

set -euo pipefail

CONFIG="${HOME}/.claude/kf-integrations.yaml"

# ── Integration check ─────────────────────────────────────────────────────────
if [ -f "$CONFIG" ]; then
    # Read beads.enabled — look for 'enabled: false' inside the beads block.
    # Simple awk: track when we're in the 'beads:' block, stop at next block.
    in_beads=0
    while IFS= read -r line; do
        trimmed="${line#"${line%%[![:space:]]*}"}"   # lstrip
        if [[ "$trimmed" == "beads:" ]]; then
            in_beads=1
            continue
        fi
        if [[ $in_beads -eq 1 ]]; then
            # New top-level integration block starts (2-space indent + word + colon)
            if [[ "$line" =~ ^"  "[a-z] && "$trimmed" != beads:* ]]; then
                in_beads=0
                break
            fi
            if [[ "$trimmed" == "enabled: false" ]]; then
                # beads disabled — skip silently
                exit 0
            fi
        fi
    done < "$CONFIG"
fi

# ── Resolve br binary ─────────────────────────────────────────────────────────
BR_BIN=""

# 1. Check kf-integrations.yaml br_path override
if [ -f "$CONFIG" ]; then
    br_path_override=$(grep -A20 '^  beads:' "$CONFIG" 2>/dev/null \
        | grep '^\s*br_path:' \
        | head -1 \
        | sed 's/.*br_path:[[:space:]]*//' \
        | sed 's/[[:space:]]*#.*//' \
        | xargs 2>/dev/null) || true
    if [ -n "$br_path_override" ] && [ -f "$br_path_override" ]; then
        BR_BIN="$br_path_override"
    fi
fi

# 2. PATH lookup
if [ -z "$BR_BIN" ]; then
    BR_BIN=$(command -v br 2>/dev/null) || true
fi

# 3. Common install location fallback
if [ -z "$BR_BIN" ] && [ -f "${HOME}/.local/bin/br" ]; then
    BR_BIN="${HOME}/.local/bin/br"
fi

# 4. Not found — exit silently
if [ -z "$BR_BIN" ]; then
    exit 0
fi

# ── Run br prime ──────────────────────────────────────────────────────────────
"$BR_BIN" prime 2>/dev/null || true
exit 0
