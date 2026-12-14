#!/usr/bin/env python3
"""
kf-route.py — KnowledgeForge UserPromptSubmit Hook
Hook type: UserPromptSubmit
Purpose: Classify the user prompt via Gemini Flash Lite API and inject a
         [KF-ROUTE] directive telling Claude which mode + cross-cutting
         modules to load. Replicates Claude Projects semantic retrieval at
         ~300ms overhead on the free tier.

Graceful degradation: any failure → exit 0 (no directive, Claude handles raw).
The hook is additive — failure is silent and the system works like current CC.

Dependencies: stdlib only (urllib.request, json, os, sys, pathlib)
Env:          GEMINI_API_KEY  — required
              KF_ROUTE_MODEL  — override model (default: gemini-2.0-flash-lite)
              KF_ROUTE_TIMEOUT — HTTP timeout in seconds (default: 10)
"""

import fcntl
import hashlib
import re
import sys
import json
import os
import tempfile
import urllib.request
import urllib.error
from datetime import datetime, timezone
from pathlib import Path

# ─── Configuration ────────────────────────────────────────────────────────────

GEMINI_API_KEY  = os.environ.get("GEMINI_API_KEY", "")
GEMINI_MODEL    = os.environ.get("KF_ROUTE_MODEL", "gemini-2.5-flash-lite")
GEMINI_TIMEOUT  = int(os.environ.get("KF_ROUTE_TIMEOUT", "10"))

GEMINI_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    f"{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
)

# Module number → filename mapping for doc hints
MODULE_MAP = {
    "M12": "12_calibration_layer.md",
    "M13": "13_decision_classification.md",
    "M14": "14_metacognitive_monitor.md",
    "M15": "15_grounding_scores.md",
    "M16": "16_operational_bounds.md",
    "M17": "17_temporal_knowledge.md",
    "M18": "18_salience_allocation.md",
    "M19": "19_memory_architecture.md",
    "M20": "20_permission_model.md",
    "M21": "21_knowledge_accretion.md",
    "M22": "22_semantic_wiki_search.md",
    "M23": "23_taxonomy_enforcement.md",
    "M24": "24_verbatim_history_mining.md",
}

# Path to the compact module index (relative to this script)
INDEX_PATH = Path(__file__).parent / "kf_module_index.txt"

# ── Integration guard (gemini_routing + mempalace) ────────────────────────────
_GEMINI_ROUTING_ENABLED = True
try:
    sys.path.insert(0, str(Path(__file__).parent))
    from kf_integrations import is_enabled as _kf_route_is_enabled
    _GEMINI_ROUTING_ENABLED = _kf_route_is_enabled("gemini_routing")
except ImportError:
    pass  # kf_integrations not found — proceed as enabled (fail-open)

# ── M22 Phase 2: wiki context injection ───────────────────────────────────────
# BaseException guard: covers KnowledgeGraph() SQLite errors AND argparse
# SystemExit that mempalace.mcp_server raises at module-load time.
try:
    sys.path.insert(0, str(Path(__file__).parent))
    from kf_wiki_search import wiki_search as _wiki_search  # type: ignore
    _WIKI_SEARCH_AVAILABLE = True
except BaseException as _wiki_import_err:  # noqa: BLE001
    _WIKI_SEARCH_AVAILABLE = False
    _wiki_search = None  # type: ignore
    sys.stderr.write(f"[kf-route] M22 Phase 2 import failed: {_wiki_import_err}\n")

# Keyword → domain hint for wiki search scoping (simple, no LLM call)
_DOMAIN_KEYWORDS: dict[str, set[str]] = {
    "infrastructure":  {"nginx", "docker", "deploy", "server", "ssl", "cron",
                        "launchd", "rsync", "ssh", "cert", "port", "proxy",
                        "hosting", "production", "vps", "container", "systemd"},
    "patterns":        {"pattern", "abstract", "template", "reusable", "component"},
    "diagnostics":     {"debug", "error", "fail", "broken", "wrong", "issue",
                        "problem", "not working", "crash", "exception"},
    "methodologies":   {"workflow", "process", "approach", "method", "practice"},
    "orchestration":   {"module", "kf", "knowledgeforge", "wiki", "hook",
                        "accretion", "mempalace", "mode", "routing"},
    "migrations":      {"migrate", "migration", "schema", "database", "column",
                        "table", "alter"},
    "architecture":    {"architecture", "system", "structure", "design"},
    "compiler":        {"compile", "compiler", "variant", "platform-binding"},
    "strategy":        {"strategy", "trade-off", "priority", "roi", "tradeoff"},
    "integration":     {"api", "integration", "mcp", "tool", "sdk", "endpoint"},
}


def _infer_domain(prompt: str) -> "str | None":
    """
    Keyword-based domain inference from user prompt.
    Returns the top-scoring domain, or None when ambiguous or no match.
    """
    low = prompt.lower()
    scores: dict[str, int] = {}
    for dom, keywords in _DOMAIN_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in low)
        if score > 0:
            scores[dom] = score
    if not scores:
        return None
    best = max(scores, key=lambda d: scores[d])
    # Return only when unambiguous: clear winner (≥2 keywords) or sole match
    if scores[best] >= 2 or len(scores) == 1:
        return best
    return None


def _fetch_wiki_context(prompt: str, domain: "str | None") -> str:
    """
    Call the M22 Phase 2 wiki_search wrapper, format top-3 results for
    injection into the augmented prompt. Returns '' on any failure.

    Skips injection when domain is None: unfiltered results include empty-domain
    legacy entries that score high via importance+recency but are off-domain.
    Domain-scoped injection is high-precision; domainless injection is noisy.
    """
    if not _WIKI_SEARCH_AVAILABLE or _wiki_search is None:
        return ""
    if not domain:
        return ""  # only inject when we have a domain signal — prevents noise
    try:
        results = _wiki_search(query=prompt, domain=domain, k=3, limit=50)
        if not results:
            return ""
        label = "[Wiki context — M22 §2"
        if domain:
            label += f" | domain={domain}"
        label += "]"
        lines = [label]
        for i, r in enumerate(results, 1):
            title   = r.get("title", r.get("source_file", "?"))
            dom     = r.get("domain", "")
            topic   = r.get("topic", "")
            imp     = r.get("importance", "?")
            excerpt = r.get("excerpt", "")
            loc     = f"{dom}/{topic}" if topic else dom
            line    = f'{i}. "{title}" ({loc}, imp:{imp})'
            if excerpt:
                line += f" — {excerpt[:120]}"
            lines.append(line)
        return "\n".join(lines)
    except Exception as e:
        sys.stderr.write(f"[kf-route] M22 Phase 2 wiki context failed: {e}\n")
        return ""

# Usage log — JSONL, one entry per routed request
LOG_PATH = Path.home() / ".claude" / "kf-usage.jsonl"

# Routing idempotency cache — keyed by session_id:fingerprint
# Capped at CACHE_MAX_ENTRIES; LRU eviction on overflow.
FINGERPRINT_CACHE_PATH = Path.home() / ".claude" / "logs" / "kf-route-fingerprints.json"
CACHE_MAX_ENTRIES = 500

# Shared event log (append-only JSONL)
EVENTS_LOG_PATH = Path.home() / ".claude" / "logs" / "kf-events.jsonl"


# ─── Fingerprint + routing idempotency ───────────────────────────────────────

def _normalize_prompt(text: str) -> str:
    """Normalise prompt text for stable fingerprinting.
    Strips whitespace runs, lowercases, trims trailing punctuation.
    Minor formatting changes should not produce different fingerprints.
    """
    return re.sub(r"\s+", " ", text.strip().lower()).rstrip(".,;:!?")


def content_fingerprint(text: str) -> str:
    """Return a 16-hex-char fingerprint of the normalised text."""
    return hashlib.sha256(_normalize_prompt(text).encode("utf-8")).hexdigest()[:16]


def _load_fingerprint_cache() -> dict:
    """Load the routing fingerprint cache from disk. Returns empty dict on any error."""
    try:
        if FINGERPRINT_CACHE_PATH.exists():
            return json.loads(FINGERPRINT_CACHE_PATH.read_text(encoding="utf-8"))
    except Exception:
        pass
    return {}


def _save_fingerprint_cache(cache: dict) -> None:
    """Persist fingerprint cache atomically using a temp file + os.replace().
    Caller entries win on conflict — authoritative new results overwrite stale disk state.
    FIFO eviction: oldest-inserted regular entries dropped when over CACHE_MAX_ENTRIES.
    Watermark entries (_wm:...) are excluded from the eviction count and always survive.
    Uses fcntl.LOCK_EX on a lockfile to prevent concurrent-write corruption.
    """
    try:
        FINGERPRINT_CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
        lock_path = FINGERPRINT_CACHE_PATH.with_suffix(".lock")
        with open(lock_path, "a", encoding="utf-8") as lock_fh:
            fcntl.flock(lock_fh, fcntl.LOCK_EX)
            # Read current on-disk state under lock
            current: dict = {}
            if FINGERPRINT_CACHE_PATH.exists():
                try:
                    current = json.loads(FINGERPRINT_CACHE_PATH.read_text(encoding="utf-8"))
                except Exception:
                    current = {}
            # Merge: caller entries win on conflict (authoritative new results)
            current.update(cache)
            # FIFO eviction: only count regular entries; watermarks always survive
            regular_entries = {k: v for k, v in current.items() if not k.startswith("_wm:")}
            if len(regular_entries) > CACHE_MAX_ENTRIES:
                excess = len(regular_entries) - CACHE_MAX_ENTRIES
                keys_to_drop = list(regular_entries.keys())[:excess]
                for k in keys_to_drop:
                    del current[k]
            # Atomic write via temp file + os.replace()
            tmp_fd, tmp_path = tempfile.mkstemp(
                dir=FINGERPRINT_CACHE_PATH.parent, suffix=".tmp"
            )
            try:
                with os.fdopen(tmp_fd, "w", encoding="utf-8") as tmp_fh:
                    tmp_fh.write(json.dumps(current, ensure_ascii=False))
                os.replace(tmp_path, FINGERPRINT_CACHE_PATH)
                os.chmod(FINGERPRINT_CACHE_PATH, 0o600)
            except Exception:
                try:
                    os.unlink(tmp_path)
                except OSError:
                    pass
                raise
    except Exception as e:
        sys.stderr.write(f"[kf-route] fingerprint cache save failed: {e}\n")


def _emit_event(event_type: str, data: dict, session_id: str = "") -> None:
    """Minimal inline event emitter — avoids importlib for the shared log."""
    try:
        ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
        entry = {"ts": ts, "event": event_type, "tier": "optional",
                 "session_id": session_id, "data": data}
        EVENTS_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(EVENTS_LOG_PATH, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, separators=(",", ":"), ensure_ascii=False) + "\n")
    except Exception:
        pass  # event log failure is never fatal


def check_already_routed(session_id: str, fingerprint: str) -> dict | None:
    """
    Return the cached routing result if this (session, fingerprint) pair was
    already routed in this session, else None.

    Cache key format: "{session_id}:{fingerprint}"
    Returns: {"mode": ..., "decision_type": ..., "cross_cutting": [...]}

    Session watermark: if the entry's timestamp predates the _wm:{session_id}
    watermark, the entry was written by a prior run that reused this session_id.
    Treat it as stale and return None so a fresh classification is performed.
    """
    if not session_id or not fingerprint:
        return None
    try:
        cache = _load_fingerprint_cache()
        cache_key = f"{session_id}:{fingerprint}"
        entry = cache.get(cache_key)
        if entry is None:
            return None
        # Session watermark check: entry pre-dating this session's start is stale
        wm_key = f"_wm:{session_id}"
        watermark = cache.get(wm_key)
        if watermark and entry.get("ts", "") < watermark.get("ts", ""):
            return None  # stale entry from a prior session that reused this session_id
        return entry
    except Exception:
        return None


def store_route_result(session_id: str, fingerprint: str, routing: dict) -> None:
    """Cache the routing result for this (session, fingerprint) pair.
    Also writes a session watermark (_wm:{session_id}) on first write so that
    check_already_routed can detect entries written by a prior session that
    reused the same session_id.
    """
    if not session_id or not fingerprint:
        return
    try:
        now_ts = datetime.now(timezone.utc).isoformat()
        cache_key = f"{session_id}:{fingerprint}"
        existing = _load_fingerprint_cache()
        entries_to_write = {
            cache_key: {
                "ts":            now_ts,
                "mode":          routing.get("mode", ""),
                "decision_type": routing.get("decision_type", ""),
                "cross_cutting": routing.get("cross_cutting", []),
            }
        }
        wm_key = f"_wm:{session_id}"
        if wm_key not in existing:
            entries_to_write[wm_key] = {"ts": now_ts}
        _save_fingerprint_cache(entries_to_write)
    except Exception as e:
        sys.stderr.write(f"[kf-route] fingerprint cache store failed: {e}\n")


# ─── Load module index ────────────────────────────────────────────────────────

def load_index() -> str | None:
    try:
        return INDEX_PATH.read_text(encoding="utf-8")
    except Exception as e:
        sys.stderr.write(f"[kf-route] Could not load module index: {e}\n")
        return None

# ─── Session context extraction ───────────────────────────────────────────────

def extract_session_id(hook_input: dict) -> str:
    """Extract session ID from hook input."""
    for field in ("session_id", "sessionId", "session"):
        val = hook_input.get(field, "")
        if val:
            return str(val)
    return ""


def extract_model(hook_input: dict) -> str:
    """Extract active Claude model from the hook input.

    Checks the top-level model field first (available at UserPromptSubmit time
    before any assistant response exists).  Falls back to scanning the
    transcript for the most recent assistant message model field (available on
    PostToolUse / Stop hooks).  Returns "" if the model cannot be determined.
    """
    # Top-level field: present on UserPromptSubmit before any assistant turn
    if hook_input.get("model"):
        return str(hook_input["model"])
    # Transcript scan: fall back for hooks that fire after assistant responses
    transcript = hook_input.get("transcript", [])
    if not isinstance(transcript, list):
        return ""
    for entry in reversed(transcript):
        try:
            msg = entry.get("message", {})
            if isinstance(msg, dict):
                model = msg.get("model", "")
                if model:
                    return model
        except Exception:
            pass
    return ""


def log_decision(session_id: str, model: str, mode: str, decision_type: str,
                 cross_cutting: list, prompt_len: int, routed: bool) -> None:
    """Append one routing decision to the usage log.  Never raises."""
    try:
        ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        entry = {
            "ts":            ts,
            "session_id":    session_id,
            "model":         model,
            "mode":          mode,
            "decision_type": decision_type,
            "cross_cutting": [str(m) for m in cross_cutting],
            "prompt_len":    prompt_len,
            "routed":        routed,
        }
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")
    except Exception as e:
        sys.stderr.write(f"[kf-route] Log write failed: {e}\n")


# ─── Call Gemini ──────────────────────────────────────────────────────────────

def classify(prompt: str, index: str) -> dict:
    """Call Gemini Flash Lite with module index + user prompt. Returns parsed JSON."""
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY not set")

    routing_input = f"{index}\"{prompt}\""

    body = json.dumps({
        "contents": [
            {"parts": [{"text": routing_input}]}
        ],
        "generationConfig": {
            "responseMimeType": "application/json",
            "temperature": 0.0,
            "maxOutputTokens": 200,
        }
    }).encode("utf-8")

    req = urllib.request.Request(
        GEMINI_URL,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urllib.request.urlopen(req, timeout=GEMINI_TIMEOUT) as resp:
        raw = resp.read().decode("utf-8")

    data = json.loads(raw)

    # Extract the text from Gemini's response envelope
    text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
    return json.loads(text)

# ─── Build directive ──────────────────────────────────────────────────────────

def build_directive(routing: dict) -> str | None:
    """Format the [KF-ROUTE: ...] directive. Returns None if no routing needed."""
    mode          = routing.get("mode") or ""
    decision_type = routing.get("decision_type", "")
    cross_cutting = routing.get("cross_cutting") or []
    notes         = routing.get("notes", "")

    # Reckonings and null-mode: no directive
    if not mode or mode.lower() in ("null", "none") or decision_type == "reckoning":
        return None

    parts = []
    if mode:
        parts.append(f"mode={mode}")
    if decision_type:
        parts.append(f"decision={decision_type}")
    if cross_cutting:
        modules = ", ".join(str(m) for m in cross_cutting)
        parts.append(f"load=[{modules}]")
    if notes:
        parts.append(notes)

    return " | ".join(parts) if parts else None

# ─── Build skill + doc hints ──────────────────────────────────────────────────

def build_hints(routing: dict) -> str:
    """Build skill-load and doc-reference lines injected below the directive."""
    mode          = (routing.get("mode") or "").lower()
    cross_cutting = routing.get("cross_cutting") or []
    lines         = []

    if mode and mode not in ("null", "none"):
        lines.append(f"Load skill: .claude/skills/kf/{mode}.md")

    doc_files = [
        f".claude/docs/knowledgeforge/{MODULE_MAP[str(m)]}"
        for m in cross_cutting
        if str(m) in MODULE_MAP
    ]
    if doc_files:
        lines.append("Reference docs: " + ", ".join(doc_files))

    return "\n".join(lines)

# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    # Read hook stdin
    try:
        raw_input = sys.stdin.read()
        hook_input = json.loads(raw_input)
    except Exception as e:
        sys.stderr.write(f"[kf-route] Could not parse hook input: {e}\n")
        sys.exit(0)

    user_prompt = hook_input.get("prompt", "").strip()
    if not user_prompt or len(user_prompt) < 8:
        sys.exit(0)

    if not _GEMINI_ROUTING_ENABLED:
        sys.exit(0)

    # Extract session context for logging (before any early-exit)
    session_id = extract_session_id(hook_input)
    model      = extract_model(hook_input)
    prompt_len = len(user_prompt)

    # ── Routing idempotency check (Gas City Pattern #5) ───────────────────────
    # Fingerprint the normalised prompt. If this (session, fingerprint) pair was
    # already routed in this session, re-use the cached result and skip the
    # Gemini API call entirely. Emit route.decision with cached=True so the
    # event log reflects the hit.
    fp = content_fingerprint(user_prompt)
    cached_routing = check_already_routed(session_id, fp)
    if cached_routing:
        sys.stderr.write(f"[kf-route] idempotency hit (fp={fp}) — reusing cached route\n")
        _emit_event(
            "route.decision",
            {
                "mode":          cached_routing.get("mode", ""),
                "decision_type": cached_routing.get("decision_type", ""),
                "cross_cutting": [str(m) for m in (cached_routing.get("cross_cutting") or [])],
                "signals":       [],
                "cached":        True,
                "fingerprint":   fp,
            },
            session_id=session_id,
        )
        log_decision(
            session_id, model,
            cached_routing.get("mode") or "direct",
            cached_routing.get("decision_type", ""),
            cached_routing.get("cross_cutting") or [],
            prompt_len,
            bool(cached_routing.get("mode") and
                 cached_routing.get("mode", "").lower() not in ("null", "none") and
                 cached_routing.get("decision_type", "") != "reckoning"),
        )
        # Re-use cached routing to rebuild directive and emit augmented prompt
        routing = cached_routing
        raw_mode      = routing.get("mode") or ""
        decision_type = routing.get("decision_type", "")
        cross_cutting = routing.get("cross_cutting") or []
        is_direct = (
            not raw_mode
            or raw_mode.lower() in ("null", "none")
            or decision_type == "reckoning"
        )
        if is_direct:
            sys.exit(0)
        directive = build_directive(routing)
        if not directive:
            sys.exit(0)
        hints = build_hints(routing)
        header_lines = [f"[KF-ROUTE: {directive}]"]
        if hints:
            header_lines.append(hints)
        # M22 Phase 2: inject relevant wiki context
        wiki_ctx = _fetch_wiki_context(user_prompt, _infer_domain(user_prompt))
        if wiki_ctx:
            header_lines.append(wiki_ctx)
        header_lines.append("---")
        augmented_prompt = "\n".join(header_lines) + "\n" + user_prompt
        output = {
            "hookSpecificOutput": {
                "hookEventName": "UserPromptSubmit",
                "updatedPrompt": augmented_prompt,
            }
        }
        print(json.dumps(output))
        sys.exit(0)
    # ── End idempotency check ─────────────────────────────────────────────────

    # Load module index
    index = load_index()
    if not index:
        log_decision(session_id, model, "error", "", [], prompt_len, False)
        sys.exit(0)

    # Classify
    try:
        routing = classify(user_prompt, index)
    except urllib.error.HTTPError as e:
        sys.stderr.write(f"[kf-route] Gemini HTTP {e.code}: {e.reason} — passing through\n")
        log_decision(session_id, model, "gemini_error", "", [], prompt_len, False)
        sys.exit(0)
    except TimeoutError:
        sys.stderr.write(f"[kf-route] Gemini timeout ({GEMINI_TIMEOUT}s) — passing through\n")
        log_decision(session_id, model, "gemini_timeout", "", [], prompt_len, False)
        sys.exit(0)
    except Exception as e:
        sys.stderr.write(f"[kf-route] Classification failed: {e}\n")
        log_decision(session_id, model, "gemini_error", "", [], prompt_len, False)
        sys.exit(0)

    # Extract routing fields
    raw_mode      = routing.get("mode") or ""
    decision_type = routing.get("decision_type", "")
    cross_cutting = routing.get("cross_cutting") or []

    # Determine whether KF activates a mode or passes through
    is_direct = (
        not raw_mode
        or raw_mode.lower() in ("null", "none")
        or decision_type == "reckoning"
    )
    mode_label = "direct" if is_direct else raw_mode.lower()

    # Log every decision — raw and routed alike
    log_decision(session_id, model, mode_label, decision_type,
                 cross_cutting, prompt_len, not is_direct)

    # No mode to activate — pass through without directive
    if is_direct:
        sys.exit(0)

    # Build directive
    directive = build_directive(routing)
    if not directive:
        sys.exit(0)

    # Cache this routing result for session-level idempotency
    store_route_result(session_id, fp, routing)

    # Emit route.decision event (non-cached path)
    _emit_event(
        "route.decision",
        {
            "mode":          mode_label,
            "decision_type": decision_type,
            "cross_cutting": [str(m) for m in (cross_cutting or [])],
            "signals":       [],
            "cached":        False,
            "fingerprint":   fp,
        },
        session_id=session_id,
    )

    # Build hints
    hints = build_hints(routing)

    # Assemble augmented prompt
    header_lines = [f"[KF-ROUTE: {directive}]"]
    if hints:
        header_lines.append(hints)
    # M22 Phase 2: inject relevant wiki context
    wiki_ctx = _fetch_wiki_context(user_prompt, _infer_domain(user_prompt))
    if wiki_ctx:
        header_lines.append(wiki_ctx)
    header_lines.append("---")

    augmented_prompt = "\n".join(header_lines) + "\n" + user_prompt

    # Emit hook output
    output = {
        "hookSpecificOutput": {
            "hookEventName": "UserPromptSubmit",
            "updatedPrompt": augmented_prompt,
        }
    }
    print(json.dumps(output))
    sys.exit(0)


if __name__ == "__main__":
    main()
