# KnowledgeForge — Installation Guide

Two install paths: **plugin** (recommended, no git required) and **manual clone** (for
pinned local installs or when the plugin registry isn't available). Both produce the
same result: KF artifacts in `~/.claude/` ready to use.

---

## Plugin Install (Recommended)

```bash
/plugin install kf
/kf:bootstrap
```

`/kf:bootstrap` is a required one-time post-install step. It copies KF's always-on
rules (`kf-meta.md`) and mode docs into `~/.claude/` — Claude Code's plugin spec
doesn't auto-load rules or arbitrary docs subdirs, so this step bridges that gap.

**After updates:**

```bash
/plugin update kf
/kf:bootstrap   # re-run to sync rules and docs with the new version
```

---

## Manual Clone

Use this if you want a pinned local install, prefer to inspect before installing,
or the plugin path isn't available.

```bash
git clone https://github.com/internexio/knowledgeforge-cc.git
cd knowledgeforge-cc
./install.sh
```

`install.sh` copies all artifacts into `~/.claude/`:

| Directory | What's copied |
|-----------|--------------|
| `~/.claude/agents/` | Mode agent definitions (builder, critic, debugger, etc.) |
| `~/.claude/commands/` | Slash commands (`/kf-reflect`, `/kf-status`) |
| `~/.claude/rules/` | Always-on rules (`kf-meta.md`) |
| `~/.claude/skills/kf/` | Mode execution protocols |
| `~/.claude/hooks/` | Pre-prompt classifier + lifecycle hooks |
| `~/.claude/docs/knowledgeforge/` | Cross-cutting cognitive infrastructure docs |
| `~/.claude/kf-integrations.yaml` | Integration config (deployed once, not overwritten on updates) |

**After updates:** `git pull && ./install.sh` — safe to re-run; `kf-integrations.yaml`
is preserved.

---

## Configure settings.json

After either install path, add these entries to `~/.claude/settings.json`:

```json
{
  "agent": "kf",
  "hooks": {
    "UserPromptSubmit": [
      {
        "matcher": "",
        "hooks": [
          {
            "type": "command",
            "command": "python3 ~/.claude/hooks/kf-route.py",
            "timeout": 15
          }
        ]
      }
    ]
  }
}
```

**`"agent": "kf"`** — sets the KF orchestrator as the default agent for all Claude
Code sessions in this install.

**`kf-route.py` hook** — classifies each prompt before Claude reads it, injects a
`[KF-ROUTE]` directive that loads the right reasoning mode immediately. Requires a
Gemini API key (see [Add-ons → Gemini Routing](add-ons.md#gemini-routing--pre-prompt-classifier)).

Without the hook, KF still works — Claude routes natively via its built-in routing
table. Correct results, but mode selection is slower on ambiguous prompts.

---

## Claude Project Setup

KF also works inside a Claude Project (claude.ai), though without hooks or the local
file system integration.

1. Create a new Project at [claude.ai](https://claude.ai)
2. Copy `00_Project_Instructions-Claude.md` into **Project Instructions**
3. Upload these files to the Project knowledge base:

**Core Agents**

| File | Purpose |
|------|---------|
| `01_Navigator_Agent.md` | Ambiguity detection and routing |
| `02_Builder_Agent.md` | Specification generation (PDIA) |
| `03_Coordination_Patterns.md` | Multi-agent workflow design |
| `04_Specification_Templates.md` | Reusable spec formats |
| `05_Expert_Agent_Example.md` | Domain specialization template |
| `06_Quick_Reference.md` | Patterns and cheatsheet |
| `07_Critic_Agent.md` | Quality assurance + adversarial variant |
| `08_Synthesizer_Agent.md` | Pattern extraction |
| `09_Debugger_Agent.md` | Hypothesis-driven diagnosis |
| `10_Strategist_Agent.md` | Trade-off analysis and decisions |
| `11_Calibrator_Agent.md` | AI coder configuration |

**Cognitive Infrastructure**

| File | Purpose |
|------|---------|
| `12_Calibration_Layer.md` | Multi-run stability and bias detection |
| `13_Decision_Classification.md` | Reckoning / evaluative / novel routing |
| `14_Metacognitive_Monitor.md` | Agent + user-side health monitoring |
| `15_Grounding_Scores.md` | Evidence quality scoring (0.0–1.0) |
| `16_Operational_Bounds.md` | Metrics, circuit breakers, guardrails |
| `17_Temporal_Knowledge.md` | Knowledge cutoff and recency awareness |
| `18_Salience_Allocation.md` | Attention and detail weighting |
| `19_Memory_Architecture.md` | Four-tier memory for long-session accuracy |
| `20_Permission_Model.md` | Risk tiers and capability gates |
| `21_Knowledge_Accretion.md` | Cross-session knowledge persistence |
| `22_Semantic_Wiki_Search.md` | Metadata-gated semantic search over Tier 0 wiki |
| `23_Taxonomy_Enforcement.md` | Fixed controlled vocabulary at write time |
| `24_Verbatim_History_Mining.md` | Verbatim Tier 3 + MemPalace semantic retrieval |

4. Start a conversation — KF classifies and routes every request automatically.

> **Note:** Claude Projects don't support hooks or the local file system, so
> `kf-route.py` and the add-ons that require local binaries (Beads, GitNexus) don't
> apply. MemPalace and the API-based integrations (Gemini, Asta, COS) work fine if
> registered as Project tools.

---

## Optional Add-ons

KF works without any add-ons. Seven optional integrations extend specific capabilities:

| Integration | What it adds | Default |
|-------------|-------------|---------|
| MemPalace | Semantic wiki search (vs. grep fallback) | enabled |
| Gemini Routing | Instant mode selection via pre-prompt classifier | enabled |
| Beads | AI-native task tracking (`bd`/`br`) | enabled |
| GitNexus | Symbol table + call graph for impact analysis | enabled |
| Asta | Peer-reviewed paper retrieval in Expert research mode | enabled |
| COS | Structured comms analysis in Critic/Synthesizer/Calibrator (only in builds compiled with `--set cos=true`) | disabled |
| Orchestra | Multi-agent cross-machine coordination | **disabled** |

All integrations degrade gracefully — disabling one never breaks KF's core behavior.

Full documentation for each integration: **[docs/add-ons.md](add-ons.md)**

Control which add-ons are active via `~/.claude/kf-integrations.yaml` (deployed by
`install.sh`; hooks read it on every invocation — no restart needed after changes).
