#!/usr/bin/env python3
"""
MemPalace auto-mine hook — fires on PostToolUse when a Write/Edit touches a wiki/ path.
Re-mines the relevant wiki directory so new accretions are immediately searchable.

Gas City Pattern #5 (Routing Idempotency):
  Before running the mine, fingerprint the wiki file's content. If we have already
  filed this exact content in the current session, skip the mine and log
  accretion.skipped to the shared event log. This prevents duplicate drawers
  accumulating from repeated edits to the same content.

  Cache: ~/.claude/logs/kf-wiki-fingerprints.json
  Events: ~/.claude/logs/kf-events.jsonl
"""
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

# ── Integration check (kf-integrations.yaml) ─────────────────────────────────
sys.path.insert(0, str(Path(__file__).parent))
try:
    from kf_integrations import is_enabled as _kf_is_enabled, resolve_python_path
    if not _kf_is_enabled("mempalace"):
        sys.exit(0)
    PYTHON = resolve_python_path()
except ImportError:
    PYTHON = "/opt/homebrew/bin/python3.11"  # fallback if kf_integrations unavailable

MEMPALACE = [PYTHON, "-m", "mempalace"]

# ─── M22 Phase 1: dup-check via direct Python import (knowledgeforge-core-rk4) ─
# BaseException (not Exception) — argparse parse_known_args() runs at module-load
# in mempalace.mcp_server and can raise SystemExit on `--help` in sys.argv.
# Also catches KnowledgeGraph() SQLite open errors if palace is misconfigured.
try:
    from mempalace.mcp_server import tool_check_duplicate  # type: ignore
except BaseException as _m22_import_err:  # noqa: BLE001
    print(f"[Module 22 FALLBACK] import failed: {_m22_import_err}", file=sys.stderr)
    tool_check_duplicate = None

# ─── Dedup / idempotency ──────────────────────────────────────────────────────

WIKI_FINGERPRINT_CACHE_PATH = Path.home() / ".claude" / "logs" / "kf-wiki-fingerprints.json"
EVENTS_LOG_PATH              = Path.home() / ".claude" / "logs" / "kf-events.jsonl"
WIKI_CACHE_MAX_ENTRIES       = 1000


def _normalize_content(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower()).rstrip(".,;:!?")


def content_fingerprint(text: str) -> str:
    """Return 16-hex-char fingerprint of normalised wiki content."""
    return hashlib.sha256(_normalize_content(text).encode("utf-8")).hexdigest()[:16]


def _load_wiki_cache() -> dict:
    try:
        if WIKI_FINGERPRINT_CACHE_PATH.exists():
            return json.loads(WIKI_FINGERPRINT_CACHE_PATH.read_text(encoding="utf-8"))
    except Exception:
        pass
    return {}


def _save_wiki_cache(cache: dict) -> None:
    try:
        if len(cache) > WIKI_CACHE_MAX_ENTRIES:
            excess = len(cache) - WIKI_CACHE_MAX_ENTRIES
            for k in list(cache.keys())[:excess]:
                del cache[k]
        WIKI_FINGERPRINT_CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
        WIKI_FINGERPRINT_CACHE_PATH.write_text(
            json.dumps(cache, ensure_ascii=False), encoding="utf-8"
        )
    except Exception as e:
        print(f"[mempalace] wiki cache save failed: {e}", file=sys.stderr)


def is_duplicate(file_path: str, fp: str) -> bool:
    """Return True if this file's content fingerprint was already filed."""
    try:
        cache = _load_wiki_cache()
        return cache.get(file_path) == fp
    except Exception:
        return False


def mark_filed(file_path: str, fp: str) -> None:
    """Record that this file + fingerprint was filed."""
    try:
        cache = _load_wiki_cache()
        cache[file_path] = fp
        _save_wiki_cache(cache)
    except Exception as e:
        print(f"[mempalace] wiki cache mark failed: {e}", file=sys.stderr)


def _emit_event(event_type: str, data: dict) -> None:
    """Minimal inline event emitter to shared event log."""
    try:
        ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
        entry = {"ts": ts, "event": event_type, "tier": "optional",
                 "session_id": "", "data": data}
        EVENTS_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(EVENTS_LOG_PATH, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, separators=(",", ":"), ensure_ascii=False) + "\n")
    except Exception:
        pass


# ─── Wiki config ──────────────────────────────────────────────────────────────

WIKI_WING_MAP = {
    str(Path.home() / ".claude/wiki"): "wiki-global",
    str(Path.home() / "Scripts/knowledgeforge-core/wiki"): "wiki-kf-core",
    str(Path.home() / "Scripts/knowledgeforge-cw/wiki"): "wiki-kf-cw",
    str(Path.home() / "Scripts/knowledgeforge-cp/wiki"): "wiki-kf-cp",
    str(Path.home() / "Scripts/knowledgeforge-cc/wiki"): "wiki-kf-cc",
}


def find_wiki_root(file_path: str) -> tuple[str, str] | None:
    """
    Return (wiki_dir, wing_name) if file_path is inside a wiki directory.

    M22 Phase 2 wing derivation:
    - Files in wiki root directly (e.g. wiki/index.md) → use WIKI_WING_MAP default
    - Files in a subdirectory (e.g. wiki/patterns/foo.md) → wing = wiki-{subdir}

    Examples (knowledgeforge-core):
      wiki/patterns/foo.md       → wiki-patterns
      wiki/infrastructure/bar.md → wiki-infrastructure
      wiki/index.md              → wiki-kf-core (legacy flat wing)
    """
    p = Path(file_path).resolve()

    # Check known wiki dirs (exact match via relative_to)
    for wiki_dir_str, default_wing in WIKI_WING_MAP.items():
        wiki_dir = Path(wiki_dir_str)
        try:
            rel = p.relative_to(wiki_dir)
        except ValueError:
            continue
        # File is inside this wiki root
        parts = rel.parts
        if len(parts) >= 2:
            # File is in a subdirectory → per-subdomain wing
            # wiki/patterns/foo.md → wiki-patterns
            subdir = parts[0]
            wing = f"wiki-{subdir}"
        else:
            # File is directly in the wiki root (wiki/index.md, wiki/roadmap.md)
            wing = default_wing
        return str(wiki_dir), wing

    # Auto-detect: any path containing a /wiki/ segment (unknown project wikis)
    parts_all = p.parts
    for i, part in enumerate(parts_all):
        if part == "wiki":
            wiki_dir = str(Path(*parts_all[:i + 1]))
            if len(parts_all) > i + 2:
                # File is in a subdirectory of this wiki
                subdir = parts_all[i + 1]
                wing = f"wiki-{subdir}"
            else:
                # File directly in wiki root — use parent-based name
                parent = parts_all[i - 1] if i > 0 else "unknown"
                wing = f"wiki-{parent}"
            return wiki_dir, wing

    return None


def mine_wiki(wiki_dir: str, wing: str) -> None:
    """Run mempalace mine on the wiki directory."""
    # Ensure the directory exists and has been inited
    init_flag = Path(wiki_dir) / "mempalace.yaml"
    if not init_flag.exists():
        subprocess.run(
            MEMPALACE + ["init", wiki_dir, "--yes"],
            capture_output=True, timeout=30
        )

    result = subprocess.run(
        MEMPALACE + ["mine", wiki_dir, "--wing", wing, "--agent", "dp"],
        capture_output=True, text=True, timeout=60
    )

    if result.returncode == 0:
        # Extract drawers filed count for logging
        for line in result.stdout.splitlines():
            if "Drawers filed:" in line:
                count = line.split(":")[1].strip()
                if count != "0":
                    print(f"[mempalace] Auto-mined {wing}: +{count} drawers", file=sys.stderr)
                break
    else:
        print(f"[mempalace] Mine failed for {wiki_dir}: {result.stderr[:200]}", file=sys.stderr)


def main():
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError):
        sys.exit(0)

    tool_name = data.get("tool_name", "")
    tool_input = data.get("tool_input", {})

    # Only care about file-writing tools
    if tool_name not in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
        sys.exit(0)

    # Get file path(s)
    file_paths = []
    if "file_path" in tool_input:
        file_paths.append(tool_input["file_path"])
    elif "edits" in tool_input:
        # MultiEdit has a list of edits
        file_paths.append(tool_input.get("file_path", ""))

    for file_path in file_paths:
        if not file_path:
            continue
        result = find_wiki_root(file_path)
        if not result:
            continue

        wiki_dir, wing = result

        # ── Idempotency: skip if content already filed (Gas City Pattern #5) ──
        fp = ""
        content = ""
        try:
            content = Path(file_path).read_text(encoding="utf-8", errors="ignore")
            fp = content_fingerprint(content)
            if is_duplicate(file_path, fp):
                print(
                    f"[mempalace] dedup hit for {Path(file_path).name} "
                    f"(fp={fp}) — skipping mine",
                    file=sys.stderr,
                )
                _emit_event(
                    "accretion.skipped",
                    {"reason": "duplicate", "fingerprint": fp, "wiki_path": file_path},
                )
                continue
        except Exception as e:
            # Fingerprint failure is not fatal — proceed with mine
            print(f"[mempalace] fingerprint failed for {file_path}: {e}", file=sys.stderr)
        # ── End idempotency check ─────────────────────────────────────────────

        # ── M22 Phase 1 dup-check (knowledgeforge-core-rk4) ───────────────────
        # Detect-and-warn only — PostToolUse fires after the file is on disk,
        # so blocking the mine is not possible at this layer. Surface every
        # near-duplicate to stderr; let the user decide whether to merge/revert.
        if content and tool_check_duplicate is not None:
            try:
                # Threshold 0.85 calibrated empirically against MemPalace's chunked
                # drawer storage — full-file query against drawer fragments tops out
                # at ~0.889 for exact-content matches. Spec'd 0.9 is unreachable.
                # See M22 v7.3.1 changelog + wiki/diagnostics/2026-05-24_threshold-
                # vs-empirical-calibration-gap-similarity-systems.md
                dup_threshold = 0.85
                dup_result = tool_check_duplicate(content=content, threshold=dup_threshold)
                if dup_result.get("is_duplicate"):
                    matches = dup_result.get("matches", [])
                    top = matches[0] if matches else {}
                    print(
                        f"[Module 22] near-duplicate detected for {file_path}: "
                        f"{len(matches)} match(es) at similarity >= {dup_threshold}. "
                        f"Top: {top.get('id', '?')} "
                        f"({top.get('wing', '?')}/{top.get('room', '?')})",
                        file=sys.stderr,
                    )
                    _emit_event(
                        "accretion.near_duplicate",
                        {"fingerprint": fp, "wiki_path": file_path,
                         "matches": len(matches), "top_id": top.get("id", "?"),
                         "top_wing": top.get("wing", "?"),
                         "top_room": top.get("room", "?")},
                    )
            except Exception as e:
                # Dup-check failure is not fatal — proceed with mine
                print(f"[Module 22 FALLBACK] dup-check failed: {e}", file=sys.stderr)
        # ── End M22 dup-check ─────────────────────────────────────────────────

        mine_wiki(wiki_dir, wing)

        # Mark as filed after successful mine
        if fp:
            mark_filed(file_path, fp)


if __name__ == "__main__":
    main()
