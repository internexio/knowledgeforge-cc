# KnowledgeForge for Claude Code

> A reasoning harness for Claude Code. Every request is classified by decision type and
> routed to the mode built to prevent that type's usual failure: skipped hypotheses, hidden
> trade-offs, unreviewed specs, retry loops. Most requests need no mode and get a direct answer.

[![Version](https://img.shields.io/badge/version-7.40.1-blue.svg)](CHANGELOG.md)
[![License](https://img.shields.io/badge/license-Apache--2.0-green.svg)](LICENSE)
[![Modules](https://img.shields.io/badge/modules-31-green.svg)](#whats-in-the-box)

**This is the standalone Claude Code build.** It is pre-compiled, so there is nothing to build
and no compiler to run. If you want the module specs, the compiler, or other platforms
(ChatGPT Projects, Codex CLI, VSCode), see the main repo:
[`internexio/knowledgeforge`](https://github.com/internexio/knowledgeforge). On claude.ai
rather than Claude Code? Use [`knowledgeforge-cp`](https://github.com/internexio/knowledgeforge-cp).

---

## Why KnowledgeForge?

AI assistants fail in predictable ways, and a single undifferentiated prompt makes each worse.
KF patches the failures that matter:

| Failure mode | Without KF | With KF |
|---|---|---|
| **Wrong reasoning depth** | A novel strategic question gets the process of a factual lookup | Decision classification picks the depth first |
| **Skipped hypotheses** | "The bug is in X" with no evidence | Debugger needs >0.8 confidence and documents each eliminated hypothesis |
| **Hidden trade-offs** | "Use option A" without what it costs | Strategist quantifies trade-offs and assesses reversibility |
| **Spec gaps** | Incomplete requirements ship | Critic runs a completeness check plus an adversarial pass that assumes at least one flaw |
| **Session drift** | Routing degrades as context fills | Four-tier memory keeps a small routing index always loaded |
| **Retry loops** | The same failing approach, again | Circuit breaker: three failures halt the loop and surface the pattern |
| **Rubber-stamp review** | "Looks good to me" | Qualifying chains get an automatic adversarial verification pass |
| **Unverified "done"** | "All criteria met" while the code is missing | Completion Gate (M30): an independent grader runs the checks and a signed verdict decides |

> **KF modes patch Claude's weaknesses, not scaffold its strengths.**
> Modes activate only when they prevent a known failure. Everything else routes directly.

### How it works

```
Request arrives
    │
    ▼
Decision classification (every request, silent)
    │
    ├── Reckoning (verifiable answer)  → answer directly, no mode
    ├── Evaluative (criteria exist)    → structured analysis with confidence
    ├── Predictive (future outcomes)   → explicit assumptions and ranges
    └── Novel (no precedent)           → expanded reasoning, flagged for human review
```

Modes chain automatically when a task needs more than one ("fix this bug" runs Debugger, then
Builder). The chain is declared before execution.

---

## Install

**Plugin (recommended):**

```bash
/plugin install kf
/kf:bootstrap   # required one-time step: copies rules and docs into ~/.claude/
```

**Manual clone:**

```bash
git clone https://github.com/internexio/knowledgeforge-cc.git
cd knowledgeforge-cc
./install.sh
```

Then add `"agent": "kf"` to `~/.claude/settings.json` to make KF your default agent, and
restart Claude Code. Update with `/plugin update kf` then `/kf:bootstrap` again, or
`git pull && ./install.sh`.

**[Full installation guide](docs/install.md)** covers plugin versus clone, the complete
`settings.json`, Claude Project setup, and add-ons.

**Optional pre-prompt routing.** Set `GEMINI_API_KEY` and a hook classifies each request
before Claude sees it and injects the right mode directive. Without the key, the
orchestrator routes natively through its built-in table. Nothing breaks.

---

## What's in the box

| Piece | Count | Where |
|---|---|---|
| Agents | 12 | `.claude/agents/` (orchestrator `kf`, nine modes, `adversarial-critic`, `knowledge-librarian`) |
| Mode skills | 10 | `.claude/skills/kf/` (loaded on demand) |
| Slash commands | 15 | `.claude/commands/` (`/kf-status`, `/kf-reflect`, `/kf-mode`, `/raw`, one per mode) |
| Reference docs | 20 | `.claude/docs/knowledgeforge/` (M12 to M31, loaded on demand) |
| Hooks | 8 + utilities | `.claude/hooks/` (routing, session start, pre/post compact, stop validator, edit nudge) |
| Always-on rules | 1 | `.claude/rules/kf-meta.md` (four behavioral patches, decision classification) |

### The nine modes

| Mode | Purpose | Patches this failure |
|------|---------|----------------------|
| **Navigator** | Resolve genuinely ambiguous requests | Mis-routing on unclear intent |
| **Builder** | Complete specifications (PDIA method) | Incomplete specs, missing integration points |
| **Coordinator** | Multi-agent workflow design | Dependency drift, bad handoffs |
| **Expert** | Deep analysis with adversarial depth (infra, ML infra, ERA, research variants) | Surface-level analysis, missed compound failures |
| **Critic** | Gap detection, linter and audit variants, adversarial variant | "Looks good" without checking |
| **Synthesizer** | Reusable patterns, with anti-patterns and boundaries | Over-specific solutions |
| **Debugger** | Hypothesis-driven root cause analysis | "I think the bug is..." with no evidence |
| **Strategist** | Options with explicit trade-offs | Hidden costs, "do everything" advice |
| **Calibrator** | Complexity-appropriate AI coder config | Enterprise scaffolding on a hobby project |

The 32 modules (M00 to M31) implement those modes plus the infrastructure they share: memory,
grounding scores, knowledge accretion, the KF-LOOP substrate (M26), the Project Continuity
Layer (M27), the Role Agent Layer (M29), and the Completion Gate (M30). The per-module
reference is in the main repo's
[`docs/modules.md`](https://github.com/internexio/knowledgeforge/blob/main/docs/modules.md).

---

## Optional add-ons

KF works out of the box. Add-ons extend it and all degrade gracefully when absent. They are
toggled in `~/.claude/kf-integrations.yaml` with no restart.

| Integration | What it adds |
|-------------|-------------|
| **MemPalace** | Semantic wiki search, replacing grep with vector recall |
| **Gemini routing** | Pre-prompt classifier for faster, more accurate mode selection |
| **Beads** | AI-native task tracking (`bd`/`br`) wired into session hooks |
| **GitNexus** | Symbol table and call graph for blast-radius analysis before edits |
| **Asta** | Peer-reviewed paper retrieval in Expert research mode |

**[Add-ons guide](docs/add-ons.md)** has install steps, API keys, and MCP registration.

---

## What's new

Full notes are in [CHANGELOG.md](CHANGELOG.md). Highlights since 7.26:

- **Completion Gate, M30 (7.37).** A worker submits only a task ID and commit SHA. A separate
  grader runs the executable acceptance criteria, a tamper check and hidden probes, then scores
  four dimensions. An ed25519-signed verdict, not the worker's claim, is the completion
  condition. Rollout is off, shadow, or enforce. Contract F, `kf-acceptance` blocks and drift
  metrics ship alongside it.
- **Role Agent Layer, M29, and Project Continuity, M27.** Persistent business roles (charter,
  RACI, decision authority, memory scope, KPIs, budget) that parameterize mode chains, over an
  append-only event ledger where falsified hypotheses become anti-knowledge.
- **KF-LOOP substrate, M26 (7.34 to 7.36).** Iterative self-improvement as an orchestration
  primitive, with evidence stratification, a cross-iteration attempt ledger, and a Wilson-CI gate.
- **Semantic wiki search (M22 7.4).** This build runs phase 1: a MemPalace duplicate-check gate
  in the accretion pipeline, with grep fallback. The phase 2 retrieval design (metadata
  filter plus score fusion) is specified in M22 but its wrapper is not shipped.
- **Mid-chain premise invalidation (7.27).** When a downstream step signals that an earlier
  step's premise was wrong, the chain halts and re-enters at that step instead of building on it.
- **Public-release defaults (7.28 to 7.33).** Per-turn telemetry is off by default. Eight hooks
  ship. The comms-analysis variants that depend on a paid external service are stripped from
  this build.

---

## Version history

| Version | Date | Focus |
|---------|------|-------|
| v1 to v3.1 | 2025 | Proof of concept, agent instructions, N8N integration |
| v4 | Dec 2025 | The Great Simplification: 41 files to 7 |
| v5 to v5.1 | Jan 2026 | Critic, Synthesizer, Debugger, Strategist, Calibrator |
| v6.0 to v6.5 | Mar to Apr 2026 | Cognitive architecture, adversarial verification, memory tiers, accretion, semantic search |
| v7.0 | Apr 2026 | Compiler pipeline: `knowledgeforge-core` as single source |
| v7.1 to v7.22 | Apr to Jul 2026 | ERA, typed handoffs, always-on patches, accretion gates, audit remediation |
| v7.23 to v7.26 | Jul 2026 | Wiki search phase 2, integration opt-in/out |
| v7.27 to v7.33 | Aug 2026 | Premise invalidation, public-release scrub, Apache-2.0 |
| v7.34 to v7.36 | Aug 2026 | KF-LOOP substrate (M26), loop catalog |
| v7.37 | Nov 2026 | Completion Gate (M30) |
| v7.37.1 | Dec 2026 | Release-readiness: Apache-2.0, wiki-search status reconciled, standalone repos |
| **v7.38.0** | **Dec 2026** | **Reconciled with the Role Agent / Project Continuity line; Research Loop Protocol (M31)** |

Per-release detail, including the 7.0 to 7.22 range, is in [CHANGELOG.md](CHANGELOG.md).

---

## Core principles

1. **Decision classification first.** Every request is classified before any mode fires.
2. **Mode activation only when needed.** Patch weaknesses, don't scaffold strengths.
3. **Direct answers.** No preamble, no hedging, no overhead.
4. **Adversarial depth.** Qualifying chains get automatic adversarial review.
5. **Actionable outputs.** You can proceed without a follow-up.

---

## Contributing

This repo is compiler output. Please don't hand-edit `.claude/`: changes there are overwritten
on the next compile. Open module changes against the
[main repo](https://github.com/internexio/knowledgeforge) (see its `CONTRIBUTING.md`).
Bugs in this build's install or hooks are welcome as issues here.
Security reports: see the main repo's `SECURITY.md`.

## License

Apache-2.0, see [LICENSE](LICENSE). Copyright 2026 David Pedersen.
