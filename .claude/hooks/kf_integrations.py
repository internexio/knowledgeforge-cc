#!/usr/bin/env python3
"""
kf_integrations.py — KnowledgeForge integration availability utility.

Reads kf-integrations.yaml to determine which optional integrations are
enabled on this system. Hooks import this to guard against missing tools.

Config resolution order (first found wins):
  1. ~/.claude/kf-integrations.yaml        (user personal config)
  2. $KF_INTEGRATIONS_PATH env var         (explicit override)
  3. Default: all integrations enabled     (safe fallback)

Usage in hooks:
    import sys
    sys.path.insert(0, str(Path(__file__).parent))
    from kf_integrations import is_enabled, get_config

    if not is_enabled("mempalace"):
        sys.exit(0)

    # Or: get a specific config value
    python_path = get_config("mempalace", "python_path") or "python3"
    br_path     = get_config("beads", "br_path")       or "br"
"""

import os
import sys
from pathlib import Path
from typing import Any, Optional

# ── Config resolution ─────────────────────────────────────────────────────────

_CONFIG_SEARCH_PATHS = [
    Path.home() / ".claude" / "kf-integrations.yaml",
    Path(os.environ.get("KF_INTEGRATIONS_PATH", "")) if os.environ.get("KF_INTEGRATIONS_PATH") else None,
]

_config_cache: Optional[dict] = None


def _load_config() -> dict:
    """Load kf-integrations.yaml. Returns {} (all-enabled) if not found or parse fails."""
    global _config_cache
    if _config_cache is not None:
        return _config_cache

    for path in _CONFIG_SEARCH_PATHS:
        if path is None or not path.exists():
            continue
        try:
            text = path.read_text(encoding="utf-8")
            _config_cache = _parse_yaml_integrations(text)
            return _config_cache
        except Exception as e:
            sys.stderr.write(f"[kf_integrations] failed to load {path}: {e}\n")

    # No config found — all integrations enabled by default
    _config_cache = {}
    return _config_cache


def _parse_yaml_integrations(text: str) -> dict:
    """
    Minimal YAML parser for kf-integrations.yaml structure.
    Handles: top-level 'integrations:' key, nested integration blocks,
    'enabled: true/false' and string scalar values.
    No PyYAML dependency — stdlib only.
    """
    integrations: dict = {}
    current_integration: Optional[str] = None
    current_block: dict = {}
    in_integrations_section = False

    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        stripped = line.lstrip()

        # Skip comments and blank lines
        if not stripped or stripped.startswith("#"):
            continue

        # Detect top-level 'integrations:' key
        if line == "integrations:":
            in_integrations_section = True
            continue

        if not in_integrations_section:
            continue

        indent = len(line) - len(stripped)

        # Integration name (indent=2, ends with ':')
        if indent == 2 and stripped.endswith(":") and ":" not in stripped[:-1]:
            if current_integration:
                integrations[current_integration] = current_block
            current_integration = stripped[:-1]
            current_block = {}
            continue

        # Key-value pairs within an integration block (indent=4)
        if indent == 4 and current_integration and ":" in stripped:
            key, _, val = stripped.partition(":")
            key = key.strip()
            val = val.strip()

            # Skip multi-line value markers ('>') and comment-only lines
            if val in (">", "|", ""):
                continue
            if val.startswith("#"):
                continue

            # Parse booleans
            if val.lower() == "true":
                current_block[key] = True
            elif val.lower() == "false":
                current_block[key] = False
            else:
                # Strip inline comments
                val = val.split(" #")[0].strip()
                current_block[key] = val

    # Flush last block
    if current_integration:
        integrations[current_integration] = current_block

    return {"integrations": integrations}


# ── Public API ────────────────────────────────────────────────────────────────

def is_enabled(integration_name: str) -> bool:
    """
    Return True if the named integration is enabled (default: True if not configured).

    Args:
        integration_name: One of: mempalace, cos, asta, beads, gitnexus,
                          gemini_routing, orchestra

    Returns:
        True  — integration is enabled or not configured (safe default)
        False — integration explicitly set to enabled: false in config
    """
    try:
        cfg = _load_config()
        integrations = cfg.get("integrations", {})
        if integration_name not in integrations:
            return True  # not configured → enabled by default
        block = integrations[integration_name]
        if not isinstance(block, dict):
            return True
        return bool(block.get("enabled", True))
    except Exception as e:
        sys.stderr.write(f"[kf_integrations] is_enabled({integration_name!r}) error: {e}\n")
        return True  # fail open — never block on config errors


def get_config(integration_name: str, key: str) -> Optional[Any]:
    """
    Get a specific config value for an integration.

    Returns None if integration or key is not found, or if config parse fails.

    Example:
        python_path = get_config("mempalace", "python_path") or "python3"
        br_path     = get_config("beads", "br_path")
    """
    try:
        cfg = _load_config()
        block = cfg.get("integrations", {}).get(integration_name, {})
        if not isinstance(block, dict):
            return None
        return block.get(key)
    except Exception as e:
        sys.stderr.write(f"[kf_integrations] get_config({integration_name!r}, {key!r}) error: {e}\n")
        return None


def resolve_python_path() -> str:
    """
    Return the Python interpreter path for running mempalace subprocess calls.

    Resolution order:
      1. mempalace.python_path in kf-integrations.yaml
      2. python3.11 on PATH (preferred for mempalace compatibility)
      3. python3 on PATH
      4. Hardcoded fallback: /opt/homebrew/bin/python3.11
    """
    configured = get_config("mempalace", "python_path")
    if configured:
        return configured

    import shutil
    for candidate in ("python3.11", "python3"):
        found = shutil.which(candidate)
        if found:
            return found

    return "/opt/homebrew/bin/python3.11"  # last-resort fallback


def resolve_br_path() -> Optional[str]:
    """
    Return the path to the br binary, or None if not found/disabled.

    Resolution order:
      1. beads.br_path in kf-integrations.yaml (absolute path override)
      2. br on PATH
      3. /Users/<user>/.local/bin/br (common install location)
      4. None (not found)
    """
    if not is_enabled("beads"):
        return None

    configured = get_config("beads", "br_path")
    if configured:
        from pathlib import Path as _Path
        p = _Path(configured)
        return str(p) if p.exists() else None

    import shutil
    found = shutil.which("br")
    if found:
        return found

    # Common install location fallback
    fallback = Path.home() / ".local" / "bin" / "br"
    if fallback.exists():
        return str(fallback)

    return None
