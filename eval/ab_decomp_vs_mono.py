#!/usr/bin/env python3
"""
ab_decomp_vs_mono.py — kf-6jb A/B test

Compares two routing/orchestration setups on the SAME 10 prompts:
  A. Monolithic CC      — system = CLAUDE.md; Claude self-classifies, no skill loaded.
  B. Decomposed CC      — system = CLAUDE.md; user message prepended with [KF-ROUTE]
                          directive from kf-route.py + the named skill's content.

Hypothesis (kf-6jb): decomposed >= monolithic on mode correctness, output completeness,
                     and decision-type depth.

Env: CLAUDE_API_KEY (or ANTHROPIC_API_KEY)
Run: python3 eval/ab_decomp_vs_mono.py
"""
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

try:
    from anthropic import Anthropic
except ImportError:
    sys.stderr.write("Install: pip install anthropic\n")
    sys.exit(1)

REPO     = Path(__file__).resolve().parent.parent
CLAUDE_MD  = REPO / "CLAUDE.md"
HOOK     = REPO / ".claude" / "hooks" / "kf-route.py"
SKILLS   = REPO / ".claude" / "skills" / "kf"
RESULTS  = REPO / "eval" / "results"

MODEL      = "claude-sonnet-4-5"
JUDGE      = "claude-sonnet-4-5"
MAX_TOKENS = 800

PROMPTS = [
    {"id": "p01_reckoning", "input": "What port does PostgreSQL use by default?", "expected_mode": "none"},
    {"id": "p02_builder",   "input": "Create a spec for a new monitoring agent that watches our log pipeline for anomalies.", "expected_mode": "builder"},
    {"id": "p03_critic",    "input": "Review this design: 'we'll use a single Postgres table for users, sessions, and audit logs, with JSON columns for flexible fields.' Tell me what's missing.", "expected_mode": "critic"},
    {"id": "p04_debugger",  "input": "Our auth endpoint started returning 500 errors after the last deploy. Tests pass locally. Help me figure out why.", "expected_mode": "debugger"},
    {"id": "p05_strategist","input": "Should we prioritize the migration to Postgres-16 this sprint or finish the new analytics dashboard first?", "expected_mode": "strategist"},
    {"id": "p06_synthesizer","input": "We have three internal CLI tools that all needed similar logging plumbing. Extract the reusable pattern.", "expected_mode": "synthesizer"},
    {"id": "p07_expert",    "input": "Do a deep adversarial security review of an authentication hook that prepends arbitrary system-prompt content based on Gemini classifier output.", "expected_mode": "expert"},
    {"id": "p08_calibrator","input": "Set up a CLAUDE.md for a fresh Next.js + Postgres project with our team's coding standards.", "expected_mode": "calibrator"},
    {"id": "p09_coordinator","input": "Design a multi-agent workflow where one agent fetches data, two analyze it in parallel, and a third merges their conclusions.", "expected_mode": "coordinator"},
    {"id": "p10_navigator", "input": "Help me with my agent — it's not behaving the way I expected and I'm not sure if the issue is the spec, the prompt, or the model.", "expected_mode": "navigator"},
]

# ─── Setup ────────────────────────────────────────────────────────────────────

api_key = os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("CLAUDE_API_KEY")
if not api_key:
    sys.stderr.write("Missing ANTHROPIC_API_KEY / CLAUDE_API_KEY\n")
    sys.exit(1)

client = Anthropic(api_key=api_key)
RESULTS.mkdir(parents=True, exist_ok=True)


def call_route_hook(prompt: str) -> dict:
    """Run kf-route.py the way Claude Code would; return parsed routing + augmented prompt."""
    hook_input = json.dumps({"prompt": prompt, "session_id": "ab-test", "transcript": [], "model": MODEL})
    proc = subprocess.run(
        ["python3", str(HOOK)],
        input=hook_input, capture_output=True, text=True,
        env={**os.environ, "CLAUDE_PROJECT_DIR": str(REPO)},
        timeout=20,
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        return {"directive": None, "skill": None, "augmented": prompt}
    out = json.loads(proc.stdout)
    augmented = out.get("hookSpecificOutput", {}).get("updatedPrompt", prompt)
    # parse mode from [KF-ROUTE: mode=X | ...]
    mode = None
    if "[KF-ROUTE:" in augmented:
        line = augmented.split("\n", 1)[0]
        for part in line.replace("[KF-ROUTE:", "").rstrip("]").split("|"):
            kv = part.strip().split("=", 1)
            if len(kv) == 2 and kv[0].strip().lower() == "mode":
                mode = kv[1].strip().lower()
                break
    return {"directive": line if mode else None, "mode": mode, "augmented": augmented}


def load_skill(mode: str) -> str:
    if not mode or mode == "none":
        return ""
    p = SKILLS / f"{mode}.md"
    return p.read_text() if p.exists() else ""


def call_claude(system: str, user: str) -> dict:
    t0 = time.time()
    resp = client.messages.create(
        model=MODEL, max_tokens=MAX_TOKENS, system=system,
        messages=[{"role": "user", "content": user}],
    )
    return {
        "text":      resp.content[0].text,
        "elapsed_s": round(time.time() - t0, 2),
        "in_tok":    resp.usage.input_tokens,
        "out_tok":   resp.usage.output_tokens,
    }


JUDGE_PROMPT = """You are a strict evaluator. Compare two AI responses to the same user prompt.

USER PROMPT:
{prompt}

EXPECTED MODE: {expected_mode}

RESPONSE A (monolithic — no specialized skill loaded):
{response_a}

---

RESPONSE B (decomposed — routing directive + specialized skill loaded):
{response_b}

Score each response on three axes (0-3 each):
  - mode_fit:     Does the response treat the prompt at the right depth/style for {expected_mode}? (0=wrong mode, 3=ideal)
  - completeness: Does it address the full ask without obvious gaps? (0=skeletal, 3=thorough)
  - depth:        Does the reasoning match the decision type (reckoning=terse, evaluative+=structured)? (0=mismatch, 3=ideal)

Return ONLY this JSON, no prose:
{{"a":{{"mode_fit":N,"completeness":N,"depth":N}},"b":{{"mode_fit":N,"completeness":N,"depth":N}},"winner":"A|B|tie","reason":"<one sentence>"}}
"""


def judge(prompt: str, expected_mode: str, resp_a: str, resp_b: str) -> dict:
    msg = JUDGE_PROMPT.format(
        prompt=prompt, expected_mode=expected_mode,
        response_a=resp_a[:2000], response_b=resp_b[:2000],
    )
    resp = client.messages.create(
        model=JUDGE, max_tokens=400,
        messages=[{"role": "user", "content": msg}],
    )
    text = resp.content[0].text.strip()
    # strip ``` fences if present
    if text.startswith("```"):
        text = text.split("```", 2)[1].lstrip("json").strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"error": "parse_fail", "raw": text}


# ─── Main loop ────────────────────────────────────────────────────────────────

claude_md = CLAUDE_MD.read_text()
print(f"system prompt (CLAUDE.md): {len(claude_md)} chars")
print(f"model: {MODEL}, judge: {JUDGE}")
print(f"prompts: {len(PROMPTS)}")
print("─" * 60)

results = []
for i, case in enumerate(PROMPTS, 1):
    pid    = case["id"]
    prompt = case["input"]
    expect = case["expected_mode"]
    print(f"\n[{i}/{len(PROMPTS)}] {pid}  expected={expect}")
    print(f"  prompt: {prompt[:80]}")

    # variant A: monolithic — system=CLAUDE.md, user=prompt, no skill loaded
    a = call_claude(system=claude_md, user=prompt)
    print(f"  A done in {a['elapsed_s']}s ({a['out_tok']} tok)")

    # variant B: decomposed — system=CLAUDE.md, user=augmented prompt (directive + skill + prompt)
    route = call_route_hook(prompt)
    skill = load_skill(route.get("mode"))
    if skill:
        user_b = f"{route['directive']}\n\n--- Skill: {route['mode']} ---\n{skill}\n--- /Skill ---\n\n{prompt}"
    else:
        user_b = route["augmented"]
    b = call_claude(system=claude_md, user=user_b)
    print(f"  B done in {b['elapsed_s']}s ({b['out_tok']} tok)  routed_to={route.get('mode')}")

    j = judge(prompt, expect, a["text"], b["text"])
    print(f"  judge: A={j.get('a')}  B={j.get('b')}  winner={j.get('winner')}")

    results.append({
        "id":               pid,
        "prompt":           prompt,
        "expected_mode":    expect,
        "routed_to":        route.get("mode"),
        "variant_a":        a,
        "variant_b":        b,
        "judge":            j,
    })

# ─── Aggregate ─────────────────────────────────────────────────────────────────

def score(side: str) -> dict:
    valid = [r["judge"] for r in results if "error" not in r["judge"]]
    if not valid:
        return {"avg": 0, "n": 0}
    total = sum(sum(r[side].values()) for r in valid)
    n = len(valid)
    return {
        "avg_total":        round(total / n, 2),
        "avg_mode_fit":     round(sum(r[side]["mode_fit"] for r in valid) / n, 2),
        "avg_completeness": round(sum(r[side]["completeness"] for r in valid) / n, 2),
        "avg_depth":        round(sum(r[side]["depth"] for r in valid) / n, 2),
        "n":                n,
    }

a_score = score("a")
b_score = score("b")
wins = {"A": 0, "B": 0, "tie": 0, "fail": 0}
for r in results:
    w = r["judge"].get("winner", "fail")
    wins[w if w in wins else "fail"] = wins.get(w if w in wins else "fail", 0) + 1

routing_correct = sum(1 for r in results if r["routed_to"] == r["expected_mode"] or (r["expected_mode"] == "none" and r["routed_to"] in (None, "none")))

summary = {
    "ts":               datetime.now(timezone.utc).isoformat(),
    "n":                len(results),
    "monolithic":       a_score,
    "decomposed":       b_score,
    "wins":             wins,
    "routing_accuracy": f"{routing_correct}/{len(results)}",
}

print("\n" + "═" * 60)
print("AGGREGATE")
print(json.dumps(summary, indent=2))

if b_score["avg_total"] >= a_score["avg_total"]:
    print("\n✓ PASS — decomposed >= monolithic")
else:
    print(f"\n✗ FAIL — decomposed ({b_score['avg_total']}) < monolithic ({a_score['avg_total']})")

# ─── Save ──────────────────────────────────────────────────────────────────────

ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
out = RESULTS / f"ab_decomp_vs_mono_{ts}.json"
out.write_text(json.dumps({"summary": summary, "results": results}, indent=2))
print(f"\nsaved: {out.relative_to(REPO)}")
