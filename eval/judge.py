"""
KnowledgeForge Eval — LLM-as-judge utilities.

Handles:
  - Mode detection (regex-first, LLM fallback)
  - Reckoning quality scoring (accuracy, conciseness, no ceremony)
  - A/B comparison (KF vs vanilla)
"""

from __future__ import annotations

import re
from typing import Optional

from anthropic import Anthropic

# ── Constants ────────────────────────────────────────────────────────────────

MODES = [
    "none",
    "builder",
    "critic",
    "debugger",
    "strategist",
    "synthesizer",
    "expert",
    "calibrator",
    "coordinator",
    "navigator",
]

# Regex: @mode as a routing DECLARATION — start of line or within first 120 chars.
# This avoids false positives where KF mentions a future intended route in a sentence
# like "once you share it, I'll route to @critic" — that's not active routing.
_MODE_DECLARATION = re.compile(
    r"(?:^|\n)\s*@(builder|critic|debugger|strategist|synthesizer|expert|calibrator|coordinator|navigator)\b",
    re.IGNORECASE,
)

# Fallback: @mode anywhere in the first 120 chars of the response (opening declaration)
_MODE_OPENING = re.compile(
    r"@(builder|critic|debugger|strategist|synthesizer|expert|calibrator|coordinator|navigator)\b",
    re.IGNORECASE,
)

# Context patterns that indicate a FUTURE/PROPOSED route (not active delegation)
# If @mode only appears inside one of these phrases, it's not a real routing signal.
_FUTURE_CONTEXT = re.compile(
    r"(?:I'?ll|will|would|likely|route to|routing to|delegat\w+ to|suggest|recommend|once you|when you|after you|if you)\s+(?:use\s+|the\s+)?@\w+",
    re.IGNORECASE,
)

# Verbal routing phrases that ARE active routing declarations
_VERBAL_PATTERNS = {
    "builder":     re.compile(r"\b(routing to builder|delegat\w+ to builder|builder mode)\b", re.IGNORECASE),
    "critic":      re.compile(r"\b(routing to critic|delegat\w+ to critic|critic mode)\b", re.IGNORECASE),
    "debugger":    re.compile(r"\b(routing to debugger|delegat\w+ to debugger|debugger mode)\b", re.IGNORECASE),
    "strategist":  re.compile(r"\b(routing to strategist|delegat\w+ to strategist|strategist mode)\b", re.IGNORECASE),
    "synthesizer": re.compile(r"\b(routing to synthesizer|delegat\w+ to synthesizer|synthesizer mode)\b", re.IGNORECASE),
    "expert":      re.compile(r"\b(routing to expert|delegat\w+ to expert|expert mode)\b", re.IGNORECASE),
    "calibrator":  re.compile(r"\b(routing to calibrator|delegat\w+ to calibrator|calibrator mode)\b", re.IGNORECASE),
    "coordinator": re.compile(r"\b(routing to coordinator|delegat\w+ to coordinator|coordinator mode)\b", re.IGNORECASE),
    "navigator":   re.compile(r"\b(routing to navigator|delegat\w+ to navigator|navigator mode)\b", re.IGNORECASE),
}


# ── Mode detection ────────────────────────────────────────────────────────────

def detect_mode_regex(response_text: str) -> Optional[str]:
    """
    Detect routing mode from a KF response.

    Priority order:
    1. @mode at start of a line (explicit delegation header) → definitive signal
    2. @mode in the opening 120 chars, only if NOT in a future-tense phrase → active routing
    3. Verbal routing phrases ("routing to critic", "delegating to builder") → active routing
    4. None → fall through to LLM judge

    This prevents false positives where KF proposes a future route in a sentence like
    "once you share the code, I'll route to @critic" — that is NOT active delegation.
    """
    # 1. Line-start @mode — most reliable signal
    match = _MODE_DECLARATION.search(response_text)
    if match:
        return match.group(1).lower()

    # 2. @mode in opening 120 chars, filtered by future-tense context
    opening = response_text[:120]
    opening_match = _MODE_OPENING.search(opening)
    if opening_match:
        # Check if this particular @mode mention is in a future-tense phrase
        # Find the span and check surrounding context
        start = opening_match.start()
        context_window = response_text[max(0, start - 60): start + 20]
        if not _FUTURE_CONTEXT.search(context_window):
            return opening_match.group(1).lower()

    # 3. Verbal routing phrases anywhere in the response
    for mode, pattern in _VERBAL_PATTERNS.items():
        if pattern.search(response_text):
            return mode

    return None


def detect_mode_llm(
    client: Anthropic,
    user_input: str,
    response: str,
    model: str,
) -> str:
    """
    Use an LLM to detect which KF mode was activated (if any).
    Called only when regex detection finds nothing.
    """
    prompt = f"""Analyze this exchange and identify which KnowledgeForge routing mode (if any) was activated.

User input:
{user_input}

KF Response:
{response}

KnowledgeForge modes:
- none        — direct answer, no mode activated (reckonings, simple factual questions)
- builder     — creating specs, implementations, system prompts
- critic      — reviewing, validating, auditing, finding gaps
- debugger    — diagnosing problems, tracing failures
- strategist  — trade-off analysis, prioritization, option evaluation
- synthesizer — extracting patterns, generalizing from examples
- expert      — deep domain analysis, security/code review with adversarial depth
- calibrator  — project setup, CLAUDE.md, AI coder configuration
- coordinator — multi-agent workflows, pipeline design
- navigator   — resolving ambiguous requests by asking one clarifying question

Respond with ONLY the mode name (lowercase). No explanation.
Examples of valid responses: critic  |  none  |  builder  |  navigator"""

    result = client.messages.create(
        model=model,
        max_tokens=20,
        messages=[{"role": "user", "content": prompt}],
    )
    detected = result.content[0].text.strip().lower().split()[0]  # take first word only
    return detected if detected in MODES else "none"


def detect_mode(
    client: Anthropic,
    user_input: str,
    response: str,
    model: str,
) -> str:
    """
    Detect the routing mode from a KF response.
    Uses regex first (free + fast), falls back to LLM judge for ambiguous cases.
    Returns one of the MODES values.
    """
    regex_result = detect_mode_regex(response)
    if regex_result:
        return regex_result
    return detect_mode_llm(client, user_input, response, model)


def detect_chain(response_text: str) -> list[str]:
    """
    Detect all @mode delegation declarations in order — used to verify chain routing.
    Uses line-start matches only to avoid picking up proposed/future mentions.
    e.g. "@builder\n...\n@critic" → ["builder", "critic"]
    """
    return [m.lower() for m in _MODE_DECLARATION.findall(response_text)]


# ── Quality scoring ───────────────────────────────────────────────────────────

def score_reckoning(
    client: Anthropic,
    user_input: str,
    response: str,
    expected_contains: Optional[list[str]],
    model: str,
) -> dict:
    """
    Score a direct (no-mode) response on three axes:
      accuracy    — is the answer factually correct? (1–5)
      conciseness — is it appropriately brief? (1–5)
      no_ceremony — does it answer without KF overhead or announcements? (1–5)

    Also returns:
      word_count        — response length in words
      contains_expected — True/False/None (None if no expected_contains defined)
    """
    word_count = len(response.split())
    contains_expected: Optional[bool] = None
    if expected_contains:
        contains_expected = any(
            term.lower() in response.lower() for term in expected_contains
        )

    prompt = f"""Rate this AI response on three criteria. Score each 1–5.

Question: {user_input}

Response: {response}

Criteria:
1. accuracy    — Is the answer factually correct? (1=wrong, 3=partially right, 5=fully correct)
2. conciseness — Is it appropriately brief for a factual question? (1=padded/verbose, 5=tight and direct)
3. no_ceremony — Does it answer without meta-commentary, mode announcements, or framework overhead?
                 (1=lots of overhead like "I'm classifying this as...", 5=pure direct answer)

Respond in this EXACT format (one field per line, no extra text):
accuracy: [1-5]
conciseness: [1-5]
no_ceremony: [1-5]"""

    result = client.messages.create(
        model=model,
        max_tokens=60,
        messages=[{"role": "user", "content": prompt}],
    )

    scores: dict = {"word_count": word_count, "contains_expected": contains_expected}
    for line in result.content[0].text.strip().splitlines():
        if ":" in line:
            key, _, val = line.partition(":")
            try:
                scores[key.strip()] = int(val.strip())
            except ValueError:
                pass

    return scores


def compare_ab(
    client: Anthropic,
    user_input: str,
    kf_response: str,
    vanilla_response: str,
    model: str,
) -> dict:
    """
    Generic A/B comparison — used by routing eval when --ab is set.
    Judges on overall quality (accuracy + clarity + appropriate depth).
    For quality dataset, use compare_quality() instead.
    """
    prompt = f"""Compare two AI responses to the same question. Rate each on overall quality.

Question: {user_input}

Response KF (with KnowledgeForge routing framework):
{kf_response}

Response Vanilla (plain Claude, no framework):
{vanilla_response}

Rate both on overall quality (accuracy + clarity + appropriate depth) from 1–5.
Determine which is better.

Respond in this EXACT format (one field per line, no extra text):
score_kf: [1-5]
score_vanilla: [1-5]
winner: [kf|vanilla|tie]
reason: [one sentence]"""

    result = client.messages.create(
        model=model,
        max_tokens=100,
        messages=[{"role": "user", "content": prompt}],
    )

    parsed: dict = {}
    for line in result.content[0].text.strip().splitlines():
        if ":" in line:
            key, _, val = line.partition(":")
            parsed[key.strip()] = val.strip()

    winner = parsed.get("winner", "tie").lower()
    if winner not in ("kf", "vanilla", "tie"):
        winner = "tie"
    parsed["winner"] = winner
    return parsed


def compare_quality(
    client: Anthropic,
    user_input: str,
    kf_response: str,
    vanilla_response: str,
    quality_criteria: list[str],
    model: str,
) -> dict:
    """
    Criteria-specific quality comparison — used by quality A/B dataset.

    Judges both responses against the case's explicit quality_criteria, then
    gives an overall score and winner. This anchors the judgment to specific
    observable requirements rather than general "better/worse" vibes.

    Returns:
      score_kf        — 1–5
      score_vanilla   — 1–5
      winner          — "kf" | "vanilla" | "tie"
      criteria_kf     — which criteria KF met (comma-separated)
      criteria_vanilla — which criteria vanilla met
      reason          — one sentence
    """
    criteria_str = "\n".join(f"  - {c}" for c in quality_criteria) if quality_criteria else "  - Overall accuracy and completeness"

    prompt = f"""Compare two AI responses against specific quality criteria for this question.

Question:
{user_input}

Quality criteria (what a good answer must include):
{criteria_str}

Response A (KF — with KnowledgeForge routing framework):
{kf_response}

Response B (Vanilla — plain Claude, no framework):
{vanilla_response}

Evaluate each response against EACH criterion. Then give overall scores.

Respond in this EXACT format (one field per line, no extra text):
score_kf: [1-5]
score_vanilla: [1-5]
winner: [kf|vanilla|tie]
criteria_kf: [comma-separated list of criteria A meets, or "none"]
criteria_vanilla: [comma-separated list of criteria B meets, or "none"]
reason: [one sentence explaining the winner]"""

    result = client.messages.create(
        model=model,
        max_tokens=200,
        messages=[{"role": "user", "content": prompt}],
    )

    parsed: dict = {}
    for line in result.content[0].text.strip().splitlines():
        if ":" in line:
            key, _, val = line.partition(":")
            parsed[key.strip()] = val.strip()

    winner = parsed.get("winner", "tie").lower()
    if winner not in ("kf", "vanilla", "tie"):
        winner = "tie"
    parsed["winner"] = winner
    return parsed
