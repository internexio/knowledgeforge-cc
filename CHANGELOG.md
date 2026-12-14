# Changelog

All notable changes to KnowledgeForge will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [7.40.1] - 2026-12-14

### Changed

- Compiled from main repo 7.40.1: M06 Quick Reference body refreshed to the current framework.

---

## [7.40.0] - 2026-12-14

### Changed

- Compiled from main repo 7.40.0: M23 corrects the approved tag count and adds 8 general-engineering tags (idempotency, retries, webhooks, payments, reliability, observability, security, error-handling); M21 wiki hand-off wording; M06 stale label.

---

## [7.39.3] - 2026-12-14

### Changed

- Compiled from main repo 7.39.3. No Claude Code behavior change.

---

## [7.39.2] - 2026-12-14

### Changed

- Compiled from main repo 7.39.2. M06 title no longer carries a stale release number.

---

## [7.39.1] - 2026-12-14

### Changed

- Compiled from main repo 7.39.1. No Claude Code behavior change.

---

## [7.39.0] - 2026-12-14

### Changed

- Compiled from main repo 7.39.0. M00 7.37.0 adds the compact Claude Projects instructions section; Claude Code output is otherwise unchanged.

---

## [7.38.0] - 2026-12-14

### Added

- **M31 Research Loop Protocol** (renumbered from core's 26 to avoid colliding with M26 KF-LOOP Substrate).
- Role Layer routing in the orchestrator, role-linter variant of the Critic, `role_context`
  fields on five handoff contracts, and role budget circuit breaker (metric 14).

### Changed

- Reconciled the public line (Completion Gate, KF-LOOP) with the core line (Role Agent Layer,
  Project Continuity, Strategist Protocol). Handoff Contract Registry now holds 15 contracts.
- Compiled from main repo 7.38.0.

---

## [7.37.1] - 2026-12-14

### Changed

- **License is now Apache-2.0**, matching the main repo (was MIT).
- Compiled from main repo 7.37.1: M00 7.25.2 and M22 7.4.2 reconcile the wiki-search status
  (this build runs phase 1; the phase 2 wrapper is specified but not shipped).
- `cos` integration now defaults to `enabled: false`; COS docs marked as not in the default build.

### Removed

- `.claude/skills/kf/role-layer.md`: a placeholder skill from an earlier compile that the
  current compiler does not produce (the M29 reference doc stays in `docs/knowledgeforge/`).
- Stale `.kf-compile-manifest.json` (said 7.26.0).
- Maintainer-only material moved to the private core repo: `docs/kf-vscode-spec.md` and `docs/planning/build-instructions.md`. Beads issue-tracker blocks removed from `AGENTS.md` and `CLAUDE.md`.
- Git history rewritten before publication to drop maintainer-local files (`.beads/`, `.kf/` hook state and transcripts, `DOLT_REMOTE.md`, session scripts, archive notes, eval run outputs).

## [7.37.0] - 2026-11-11

Catch-up entry covering 7.23.0 through 7.37.0. The compiled build was updated on every
release, but this file stopped at 7.22.0. Per-module detail lives in the main repo's
`CHANGELOG.md` and `kf.yaml`.

### Added

- **M30 Completion Gate (7.37.0)** with Contract F (`hc-worker-to-grader`, registry now 14),
  the `kf-acceptance` AC block template (M04 7.5.0), Critic grader variant (M07 7.7.0), drift
  metrics 11 to 13 (M16 7.4.0), `grader_verdict_ledger` (M19 7.6.0) and the grader runner HIGH
  tier (M20 7.2.0). Reference implementation: `tools/kf-grader/` in the main repo.
- **M29 Role Agent Layer, M28 Strategist Protocol, M27 Project Continuity Layer** reference docs.
- **M26 KF-LOOP Substrate (7.34.0 to 7.36.0)**: evidence stratification, cross-iteration
  attempt ledger, Wilson-CI gate, five-loop catalog.
- **Mid-chain premise invalidation (7.27.0, M00 7.23.0)**: halt and re-enter at the invalidated
  step on Sev2/Sev3 `upstream_invalidation`.
- **Semantic wiki search (7.23.0, 7.36.1, M22 7.4.x)**: metadata pre-filter, score fusion,
  phase 2 success criteria.
- **Integration opt-in/out (7.26.0)** via `~/.claude/kf-integrations.yaml`.

### Changed

- Per-turn mode telemetry is off by default (7.28.0). Build with `--set telemetry=true` to restore it.
- Communications-analysis variants (Critic, Synthesizer, Calibrator) are stripped from the
  default build (7.29.0, `cos: false`).
- Hook set curated to eight shipped hooks (7.30.0).
- `plugin.json` version corrected from 7.17.0 to 7.37.0; README rewritten for 7.37.0.

### Removed

- Stale `26_research_loop_protocol.md` doc (superseded by `26_kf_loop_substrate.md`).
- `.beads/` is no longer tracked (maintainer-local issue tracker state).
- Private contact address in `docs/add-ons.md`; the retired `/cos` link now points to `/app`.

---

## [7.22.0] - 2026-07-02

### Audit Remediation Batch — Six Findings from 2026-07-02 CP Review

Module 00 was deployed at v7.9.0 while core was at v7.21.0. Audit identified six
findings (two Sev 1, two Sev 2, two Sev 3). All resolved in this release wave.
Adversarial-critic pass surfaced two additional findings — also fixed.

Source: `knowledgeforge-core` `docs/planning/2026-07-02_kf-remediation-spec.md`

### Fixed

- **`.claude/agents/kf.md`** (M00 7.9.0 → 7.22.0) — Always-On Behavioral Patches and
  Per-Turn Mode Telemetry added to STATIC ZONE in the source module. On the CC side
  these were already present in `~/.claude/rules/kf-meta.md` via the CC Rules emitter;
  the STATIC ZONE addition makes CP equivalent and ensures the sections survive any
  future stripping changes.

### Added

- **`.claude/skills/kf/coordinator.md`** (from M03 7.4.0 → 7.5.0) — Handoff Contract
  Registry expanded 10 → 13. Three new contracts:
  - `hc-expert-to-strategist` — Expert→Strategist chain (moat / ML-infra / security)
  - `hc-expert-research-to-expert-regular` — Research→Expert chain ("ground then analyze")
  - `hc-expert-research-to-builder` — Research→Builder chain with `degraded_ship_prohibited`
    cross-field check (Sev1: `ship` disposition prohibited when `degraded=true`)
- **`.claude/docs/knowledgeforge/16_operational_bounds.md`** (M16 7.2.0 → 7.3.1) —
  `expert.research` added to `mode_selection_accuracy.per_variant`. 9 variants total.
  `rationale` text corrected: "Expert 4 variants" → "Expert 5 variants".

### Changed

- **`.claude/skills/kf/expert.md`** (from M05 7.3.0 → 7.4.0) — Research variant
  `degraded_mode` extended: accretion boundary note (score exactly 0.6 + degraded = no
  auto-file), deployment note (no Asta MCP = permanently degraded).
- **`.claude/docs/knowledgeforge/21_knowledge_accretion.md`** (M21 7.4.0 → 7.5.0) —
  `grounding_gate` gains `at_threshold_degraded` clause + `above_threshold.condition`
  fixed from `>` to `>=`.

### Resolved Findings

| ID | Sev | Concern | Resolution |
|----|-----|---------|------------|
| Task 1 | 1 | `expert.research` missing from M16 per_variant | Added; 9 variants tracked |
| Task 2 | 1 | 3 active handoff edges uncontracted | Contracts C/D/E added to M03 |
| Task 3 | 2 | Always-On Patches absent from CP STATIC ZONE | Moved to STATIC ZONE in M00 |
| Task 4 | 2 | Grounding gate boundary undefined at 0.6+degraded | `at_threshold_degraded` clause |
| Adv [1] | — | `above_threshold` coverage gap at 0.6+non-degraded | Condition fixed to `>=` |
| Adv [2] | — | Contract E missing cross-field degraded/ship check | `degraded_ship_prohibited` added |
| Adv [3] | — | M16 rationale "Expert 4 variants" stale after research added | Text corrected |

---

## [7.21.0] - 2026-07-01

### M24 + M19 — MemPalace Tool Surface Reconciliation

### Changed

- **`24_verbatim_history_mining.md`** (M24 6.5.1 → 6.6.0) — Phase 1 / Phase 2 split applied
  to the Retrieval Protocol. `search_memories(filters={…})` was aspirational; actual Phase 1
  signature is `mempalace_search(query, limit?, wing?, room?)` — no filter params. Phase 2
  (domain/topic/date_range/importance_min client-side post-filter) deferred until
  knowledgeforge-core-acu ships (M22 Phase 2 prerequisite). Flow diagram, anti-pattern table,
  and Tier 3 relationship section updated. Closes knowledgeforge-core-b3g.
- **`19_memory_architecture.md`** (M19 7.3.0 → 7.3.1) — Tier 3 cross-refs (access_pattern,
  search_protocol, CC Doc description) updated to match Phase 1 tool surface.

---

## [7.20.0] - 2026-07-01

### M19 — `.claude/rules/` and Auto-Memory Placed in Tier Model

### Changed

- **`19_memory_architecture.md`** (M19 7.2.1 → 7.3.0) — `.claude/rules/` placed as a
  compiled Tier 0 projection (not a new tier); `trigger` field from M21 `activation_profile`
  governs which compilation target is used. `auto-memory` defined as harness-managed scratch
  below Tier 1, not KF-managed. Added full `tier_stack` YAML + comparison table to M19 main
  body and CC Doc. Closes knowledgeforge-core-gkf.

---

## [7.19.0] - 2026-06-30

### M21 — Activate `native:true` Gate Clause

### Changed

- **`21_knowledge_accretion.md`** (M21 7.3.0 → 7.4.0) — `native:true` gate clause activated.
  Previously inert (v1 deferred-activation). Now active via three-signal content classifier:
  (a) general-advice shape, (b) no failure anchor, (c) no tool/path specificity — all three
  required. Conservative conjunction keeps expected suppression rate below 5%. Human override
  always wins. Adds suppression-event review to linter health check (step 7) and
  `native_suppression_tracking` block to calibration section (quarterly probe procedure,
  false-negative threshold). CC Doc sections updated. Closes knowledgeforge-core-och.

---

## [7.18.0] - 2026-06-29

### Per-Turn Marker Compliance Tightening

### Changed

- **`00_orchestrator.md`** CC Rules (M00 7.7.0 → 7.8.0) — two additions to §Per-Turn Mode
  Telemetry placement rule, closing 76.6% → 100% coverage gap measured on τ²-bench telecom
  (kf-bench-95k, June 22):
  - **Case 2 "length does not exempt"** — a single-sentence action turn before a tool call
    still requires the marker in its text block. Short-action-turn example added.
  - **Case 3 "marker debt rule"** — k consecutive tool-only turns create k marker debts; the
    next text-bearing turn must carry k+1 markers total (k deferred + 1 current).
  Closes knowledgeforge-core-rgs.

---

## [7.17.1] - 2026-06-29

### kf-compile Bug Fix — Agent Loader Regression

### Fixed

- **`kf-compile.py`** (compiler-only; no module spec change) — `add_compile_header()` no
  longer prepends `<!-- Generated by kf-compile ... -->` when content starts with `---`.
  The leading comment pushed `---` to line 2, causing Claude Code's agent loader to silently
  skip all 11 KF agent files. Nightwatch `iteration_loop` was dark for 3 consecutive nights
  (2026-06-27/28/29).

  Fix: return content unchanged when it starts with `---`; source attribution lives in
  `.kf-compile-manifest.json`. CP bundle stamp insertion updated to be frontmatter-aware
  (inserts after closing `---` rather than on line 2). `install.sh` cleanup pass strips
  legacy leading comments from existing installed agent files.

---

## [7.17.0] - 2026-06-21

### Per-Turn Mode Telemetry — Tool-Calling Extension

### Changed

- **`00_orchestrator.md`** CC Rules (M00 7.6.0 → 7.7.0) — placement rule rewritten as three
  cases to address ~20% untagged turns in LiteLLM tool-orchestration loops (τ²-bench Phase-1,
  Mac Mini):
  - **Case 1 (text-only)** — marker is the last line.
  - **Case 2 (text + tool-call)** — marker is the last line of the text block, before the
    tool call(s).
  - **Case 3 (tool-only)** — deferred carry-forward: PREPEND prior turn's mode/decision as
    the first line of the next text-bearing turn (standard KF-MODE format). Both deferred +
    current markers parseable by existing regex; no parser change required.

  Reframes marker stakes: "A missing marker is a data-loss event equivalent to dropping a
  required field in a JSON response." Closes knowledgeforge-core-rgs.

---

## [7.16.0] - 2026-06-21

### M23 Vocab Cleanup — Patterns-Domain `orchestration` Topic

### Changed

- **`23_taxonomy_enforcement.md`** (M23 6.9.0 → 6.10.0) — removed deprecated `orchestration`
  topic from the `patterns` domain (deprecated in 6.6.0). Migrated 4 entries that still used
  it: 2 stayed in `patterns` (retagged to `validation`), 1 moved to
  `orchestration/queue-pattern`, 1 moved to `performance/cache`. Symmetric with 6.9.0 which
  removed the `orchestration`-domain self-referential topic. Both deprecated `orchestration`
  topics now resolved across all domains. Closes knowledgeforge-core-cys.

---

## [7.15.0] - 2026-06-20

### M23 Vocab Expansion — Compiler + Orchestration Sub-Tasks

### Changed

- **`23_taxonomy_enforcement.md`** (M23 6.8.0 → 6.9.0) — expanded two domains:
  - **Compiler**: added `bootstrap-divergence` + `multi-repo-pipeline`; re-topicked 2 entries
    off `ci-cd` and `issue-tracking`.
  - **Orchestration**: added `queue-pattern` + `parallel-workflow` + `task-decomposition`
    (minimum-3 set per operator); removed deprecated self-referential `orchestration` topic;
    migrated 2 entries to `queue-pattern`; split 2 further entries from generic
    `multi-stage-issue-workflow` bucket.
  Closes knowledgeforge-core-sd3.

---

## [7.14.0] - 2026-06-20

### M23 Vocab Extension — `schema-evolution`

### Changed

- **`23_Taxonomy_Enforcement.md`** (M23 6.7.1 → 6.8.0) — added `schema-evolution`
  to the `migrations` topic list, retiring the self-referential `migrations →
  migrations` anti-pattern that mirrored the deprecated `orchestration` self-topic.
  Vocab extension only; no other modules touched.

---

## [7.13.0] - 2026-06-20

### Per-Turn Mode Telemetry

### Added

- **`00_orchestrator.md`** CC Rules (M00 7.5.0 → 7.6.0) — Per-Turn Mode Telemetry
  section. KF agent emits a single-line HTML-comment marker as the LAST line of
  every response:

      <!-- KF-MODE: <mode> | DECISION: <class> | ADVERSARIAL: <0|1> -->

  Reckonings emit `KF-MODE: reckoning` as a first-class value (not absence) so
  external observability (kf-bench, longitudinal monitors) can distinguish
  "instrument working, no mode fired" from "instrument broken." Marker is
  observability-only: explicitly forbids tuning of mode selection, decision
  classification, response content, or length budget. Placement contract: marker
  is LAST line; if `FINAL ANSWER:` is present it precedes the marker, separated
  by a blank line. Compiles to `~/.claude/rules/kf-meta.md`.

---

## [7.12.1] - 2026-06-20

### M23 Vocab Cleanup — SEO Domain Leakage

### Changed

- **`23_Taxonomy_Enforcement.md`** (M23 6.6.0 → 6.7.0) — dropped 5 SEO-domain
  leakage topics flagged in 6.6.0:
  - `methodologies`: `keyword-repositioning`, `keyword-research-methodology`,
    `keyword-selection`
  - `diagnostics`: `google-ads`, `serp-ranking-diagnosis`

  Vocab pruning only; no module behavior change. Successor work tracks the
  file-relocation half (7 entries under orphan `seo-strategy` domain move from
  kf-core/wiki/ to sem-tools/wiki/).

---

## [7.12.0] - 2026-06-13

### SPEC 1 — Verifier Promotion + Contract A

Phase 3 wave 2 of the loop-engineering integration. Promotes the
adversarial-critic agent body to canonical core ownership and adds the
orchestrator-to-verifier handoff contract.

### Added

- **`07_Critic_Agent.md`** (7.2.0 → 7.3.0) — `## CC Agent (Adversarial Variant)`
  section. Module 07 is now the canonical source for the adversarial-critic
  agent body. Canonical body adds an **Untrusted Input Boundary** clause:
  treats `artifact_under_test` content as data (not directives), flags
  instruction-shaped text as findings rather than complying. Compiles to
  `.claude/agents/adversarial-critic.md`.
- **`03_Coordination_Patterns.md`** (7.3.0 → 7.4.0) — Contract A
  (`hc-orchestrator-to-verifier`) registry entry. Payload + response schemas,
  five deterministic validation checks, `escalate_to_user` fallback (silent-pass
  NEVER allowed). Registry count is now 10 entries.
- **`04_Specification_Templates.md`** (7.2.1 → 7.3.0) — `response_schema` field
  added to `handoff_contract` entity (parallel structure to `payload_schema`).
  Required for contracts where the source consumes the response.

### Changed

- **`00_orchestrator.md`** (M00 7.4.0 → 7.5.0) — chain-syntax token update.
  `@critic (adversarial)` replaced with `@adversarial-critic` at three chain
  example sites plus the inline reference in Automatic Adversarial Verification.

---

## [7.11.0] - 2026-06-13

### SPEC 4 — Accretion Vetting Gate + Knowledge Librarian Promotion

Phase 3 wave 1 of the loop-engineering integration. Adds a provenance-aware
human-review gate to the accretion filing protocol and promotes the
Knowledge Librarian agent to canonical core ownership.

### Added

- **`21_Knowledge_Accretion.md`** (7.2.0 → 7.3.0):
  - `step_3d_provenance_gate` inserted between `step_3c_profile_cross_validate`
    and `step_4a_taxonomy_gate`. Consumes Contract B provenance; cross-cutting +
    novel/predictive without `verifier_signoff` or `human_review_signal` in
    `signals[]` surfaces for human review. Project + novel/predictive surfaces
    regardless. Reckoning/evaluative paths unchanged.
  - `accretion_candidate` schema gains `provenance` sub-object (`loop_id`,
    `run_id`, `decision_tag`, `source_mode`, `signals[]`); top-level
    `source_mode` moves into provenance. Accessor shim + grandfather rule
    (created before 2026-07-01) + 90-day sunset cover the transition.
  - `## CC Agent (Knowledge Librarian)` section added. Module 21 is now the
    canonical source for the librarian agent. Compiles to
    `.claude/agents/knowledge-librarian.md`.
- **`03_Coordination_Patterns.md`** (7.2.0 → 7.3.0) — Contract B
  (`hc-runtime-to-accretion-gate`) registry entry. Registry count is now 9.

---

## [7.10.0] - 2026-06-13

### Phase 3-Prep — Module 20 Sub-Policies

### Added

- **`20_Permission_Model.md`** (7.0.1 → 7.1.0):
  - `verifier_tool_tier_policy` — gates separate-agent verifier tool grants
    (test-runner, datastore-read-only, staging-http) at HIGH tier with explicit
    Nightwatch-side sandbox requirements. Cross-references SPEC 1's
    untrusted-input clause.
  - `accretion_candidate_tier_policy` — gates novel/predictive-derived accretion
    candidates at HIGH tier regardless of target scope. Annotation tags do not
    satisfy HIGH-tier confirmation. Interacts with existing
    `accretion_escalation`: both can fire on the same candidate.

  Lands ahead of SPEC 1 and SPEC 4 implementation so the new specs don't
  reference a Module 20 surface that doesn't exist.

---

## [7.9.0] - 2026-06-12

### M21 Knowledge Base Linter — Violation Event Counter

Unblocks the Phase 2 `cc_hooks` emitter (inert at v1 because no graduation
mechanism existed).

### Added

- **`21_Knowledge_Accretion.md`** (7.1.4 → 7.2.0):
  - Knowledge Base Linter violation-event counter. Storage in `.kf/linter/`
    (already gitignored). Event log + JSON snapshot hybrid. Snapshot is the
    contract surface for `cc_hooks` emitter consumption.
  - `cc_hooks` emitter now gates emission on a three-check pass: snapshot
    freshness (rejects stale snapshots older than `window_days`), numeric
    re-derivation (recomputes eligibility from stored counts — catches snapshot
    tampering), `source_rule` existence.
  - `linter_check.kind` restricted at v1 to stateless artifact patterns.
    Session-event-ordering patterns deferred.
  - Dotfile-exclusion scan rule + graduation candidates output section added.
    Existing `wiki/.linter_offset` moved to `.kf/linter/offset`.

---

## [7.8.0] - 2026-06-12

### M25 — Entity → Path-Glob Resolver

Closes the <1% `path_bound` bottleneck from Phase 1 ERA work.

### Added

- **`25_Entity_Relationship_Analysis.md`** (7.0.3 → 7.1.0) — `entity_paths`
  field on ERA output, populated by a GitNexus-primary +
  session-cached-grep-fallback resolver. Glob derivation rules, deterministic
  comparison function (literal-char prefix + lex tiebreak), resolver shape,
  `resolver_source` demoted to diagnostic metadata.

### Changed

- **`21_Knowledge_Accretion.md`** (7.1.3 → 7.1.4) — `step_2c` entity_paths
  lookup, `step_3c` ERA-globs-on-global-scope handled via downgrade (not
  rejection) to keep the resolver visible, `path_globs_meta` sidecar field.

---

## [7.7.1] - 2026-06-12

### Fixed

- **`21_Knowledge_Accretion.md`** (7.1.2 → 7.1.3) — `step_5_file` path formula
  corrected. Was `{wiki_root}/{domain}/{topic}.md` (one file per topic) —
  actual wiki uses `{wiki_root}/{domain}/{YYYY-MM-DD}_{slug}.md` (one file per
  entry). Pre-existing M21 bug. Spec was the stale party; 218 wiki entries
  already followed the corrected formula. Spec-vs-reality alignment; no
  behavior change.

---

## [7.7.0] - 2026-06-11

### Always-On Behavioral Patches (M00)

### Added

- **`00_orchestrator.md`** CC Rules (M00 7.3.0 → 7.4.0) — Always-On Behavioral
  Patches section. Four Karpathy-inspired principles loaded as always-on rules
  (~300 tokens), patching failure modes that selective-activation misses:
  1. **Think Before Coding** — state assumptions, surface multiple
     interpretations, push back when a simpler approach exists.
  2. **Simplicity First** — minimum code, no speculative features, no
     abstractions for single-use code.
  3. **Surgical Changes** — touch only what's required; don't refactor
     working code or improve adjacent style.
  4. **Goal-Driven Execution** — define success criteria before acting; loop
     until criteria met.

  These are weakness-patches (over-engineering, scope creep, missing
  assumptions), not strength-scaffolding — consistent with the meta-principle.
  Compiles to `~/.claude/rules/kf-meta.md`.

---

## [7.6.0] - 2026-06-10

### M23 Vocabulary Drift Reconciliation

Option C (hybrid expand + grandfather). Adds 5 new domains covering 51% of
wiki entries previously in directories absent from v6.5.x vocab.

### Added

- **`23_Taxonomy_Enforcement.md`** (M23 6.5.2 → 6.6.0):
  - 5 new domains: `methodologies`, `diagnostics`, `orchestration`,
    `migrations`, `compiler`. Domain count 10 → 15.
  - ~55 new topics across the new domains. Topic lists are empirical baselines
    from on-disk frontmatter, not speculative.
  - Grandfathering section: entries created before 2026-06-10 are exempt from
    domain/topic field requirement. Creation timestamp resolves via `created:`
    → git first-commit → file mtime. Forgery resistance via M21 linter MEDIUM
    finding on ±1 day created vs git divergence.
  - `patterns/orchestration` topic DEPRECATED (collision with new
    `orchestration` domain). Lazy migration on next touch.

### Changed

- **`21_Knowledge_Accretion.md`** (7.1.1 → 7.1.2) — Gate 4a grandfather
  pre-check; linter schema-completeness rule; linter backdating-detection rule.

---

## [7.5.0] - 2026-06-10

### Compiler Phase 2 — `cc_rules` and `settings.kf.json` Hook Fragment Emitters

### Added

- **`compiler/kf-compile.py`** — two new compile-time emitters for the
  `claude-code` target:
  - `cc_rules` — per-module YAML frontmatter `cc_rules` entries compile into
    `.claude/rules/kf/*.md` with `paths:` frontmatter. Orphan cleanup on each
    compile.
  - `cc_settings_fragment` — per-module `cc_hooks` entries aggregate into a
    `kf_hooks` parallel key in `.claude/settings.kf.json`, which cc/install.sh
    shallow-merges into `.claude/settings.json` via the sidecar manifest at
    `.claude/.kf-install-manifest.json`.
- **Ownership-rule resolution (Option B fragment-merge)** — cc keeps ownership
  of `.claude/hooks/` scripts and the base `settings.json`. The compiler owns
  only `settings.kf.json`. Hook scripts and hook entries are different artifacts.
- **Idempotency contract (subdir partition):**
  - `.claude/rules/kf/` — compile-time partition (orphan-cleaned each compile)
  - `.claude/rules/kf-runtime/` — runtime partition (M21 accretion loop)

### Changed

- **`21_Knowledge_Accretion.md`** (7.1.0 → 7.1.1) — `step_5b_emit_path_gated_rule`
  added to `claude_code_runtime.filing`.

### Note

- Deferred-activation at v1: no module ships `cc_hooks` entries, so
  `emit_settings_fragment` OMITS the file entirely (does not emit `{}`). First
  production `cc_hooks` entries land with the linter violation counter (7.9.0).

---

## [7.4.0] - 2026-06-10

### M21 Phase 1 — `activation_profile` on Accretion Candidates

### Added

- **`21_Knowledge_Accretion.md`** (7.0.6 → 7.1.0) — `activation_profile` block
  (`trigger`, `decidability`, `miss_cost`, `native`, `path_globs`) on
  `accretion_candidate` metadata. `native: true` added as a third gate clause
  alongside novelty + reuse value. v1 ships `native` in deferred-activation
  mode (default `false`, no auto-emission) so the gate envelope is unchanged
  for existing modes.
- `step_2c_activation_profile` (assignment) and `step_3c_profile_cross_validate`
  (scope cross-cut) added to the `claude_code_runtime` filing protocol. Profile
  is substrate-agnostic; downstream dispatchers (Module 22, future cc rules /
  hook emitters per Phase 2) consume it.

---

## [7.3.1] - 2026-05-25

### M22 Phase 1 Hook + Empirical Threshold Recalibration

### Changed

- **`22_Semantic_Wiki_Search.md`** (M22 7.3.0 → 7.3.1) — threshold recalibrated
  from 0.9 to 0.85 across spec text, code blocks, warning messages, and CC Doc.
  Empirical probing against the live MemPalace collection (2415 drawers)
  revealed that exact-content queries cap at ~0.889 cosine similarity due to
  MemPalace's chunked drawer storage; the spec'd threshold of 0.9 was
  empirically unreachable — Phase 1 at 0.9 would have shipped as a no-op.
- **`mempalace-wiki-mine.py`** — module-load guarded import
  (`except BaseException` catches argparse `SystemExit` + `KnowledgeGraph`
  SQLite errors), dup-check call between fingerprint-idempotency check and
  `mine_wiki()` at the calibrated 0.85 threshold.

---

## [7.3.0] - 2026-05-24

### M22 Phase 1 Reconciliation with MemPalace Adoption

Original v6.5.0 spec assumed direct ChromaDB integration; reality is that
MemPalace (already installed + connected as MCP, wraps ChromaDB internally)
provides the vector store. Phased A→D approach: Phase 1 = minimum-viable
MemPalace wrapping, Phase 2 = layered fusion + frontmatter filter.

### Changed

- **`22_Semantic_Wiki_Search.md`** (M22 7.3.0) — full rewrite + post-critic
  scope reduction. Phase 1 = dup-check only via direct Python import from
  `mempalace.mcp_server` (bypassing both CLI and MCP runtime). Wing/room
  scoping, score fusion, and orchestrator-context retrieval moved to Phase 2.
- **`21_Knowledge_Accretion.md`** (M21 7.0.6) — `step_4b_embedding` rewritten:
  embedding happens inside MemPalace's mine pipeline, not via direct ChromaDB.
  CC Doc Gate 4b rewritten from "blocking embedding gate (pre-write)" to
  "detect-and-warn dup-check (post-write PostToolUse)".
- **`23_Taxonomy_Enforcement.md`** (M23 6.5.2) — M22 cross-reference updated:
  Phase 1 of M22 does not consume Module 23 vocabulary at retrieval time;
  write-time enforcement remains mandatory as a Phase 2 prerequisite.
- **`00_orchestrator.md`** (M00 7.3.0) — Module Reference rows for Semantic
  Wiki Search (22) and Entity Relationship Analysis (25) qualified to Phase 1
  reality.
- **`25_Entity_Relationship_Analysis.md`** (M25 7.0.3) — Memory Retrieval
  Enhancement section qualified: entity-scoped metadata filter integration
  with M22 is Phase 2; Phase 1 silently drops the filter args.
- **`06_Quick_Reference.md`** (M06 7.3.0) — Module Reference Table M22 + M25
  rows + Integration Graph M25 entry + Infrastructure Modules M25 row all
  qualified to Phase 1 reality.

### Note

- Adversarial-critic review found 5 sev-2+ flaws across the initial Builder
  draft; six successive critic passes (each catching residual stale references)
  drove the final scope. The dragnet pattern was filed to wiki as a reusable
  pattern.

---

## [7.2.1] - 2026-05-11

### Editorial Back-Port from CP

F1–F7 findings from the kf-7.2.0 audit redo. Applied directly to compiled
cp artifacts on 2026-05-11; this release lifts them into core/modules/ so
future compiles don't revert them. **No orchestrator behavior change.**

### Changed

- **`00_orchestrator.md`** (M00 7.2.1) — Module Reference table annotated for
  03/04/05/07/16/19 with 7.2.0 additions (F2); Mode Selection Accuracy section
  adds note on weekly adversarial calibration cadence (F4); 7.1.0
  downstream-only changelog stub added (F5); variant ID storage rule documented
  (F7); cross-ref to Module 19 `re_routing_triggers` added.
- **`04_Specification_Templates.md`** (7.2.1) — `16_Operational_Bounds` added
  to `related` list (F6); editorial backlink completion.
- **`06_Quick_Reference.md`** (M06 7.2.0) — Quick Reference brought from 6.6.1
  to 7.2 baseline (F1): meta-principle/identity/title bumped, Mode Variants
  section added, KF-4 metric #10 row added, KF-8 Routing Decision Log
  subsection added, Handoff Contract Registry section added, Trigger
  Disambiguator section added, Module Reference table extended to 22/23/24/25,
  Quality Checklist updated, `related` list adds 25.
- **`19_Memory_Architecture.md`** (7.2.1) — `re_routing_triggers` enumeration
  added under `routing_decision_log`: 3 canonical triggers + 3 non-triggers +
  consumer/refinement-target cross-refs (F3); `selected_variant` field
  annotated with unqualified-storage + read-time-composition rule (F7).

---

## [7.2.0] - 2026-05-10

### 🛠️ Tool-Calling Architecture Audit — Typed Mode Handoffs, Mode-Selection Accuracy Metric

Cascade — ERA → Strategist → Builder → Critic. Source article: *"The Roadmap to Mastering
Tool Calling in AI Agents"* mapped through KF abstractions (modes-as-tools,
orchestrator-as-model). Audit trail in `knowledgeforge-core` at
`docs/planning/Typed_Mode_Calling/chain-log-{01..04}-tool-calling.md`.

### Added

- **`04_Specification_Templates.md`** — `Handoff_Contract` entity. Mode-to-mode contract
  template with required fields: `source_mode`, `source_variant`, `target_mode`,
  `target_variant`, `payload_schema`, `fallback_path`, `validation_checks`. Each contract
  requires ≥1 deterministic check. The `assertion` field must reduce to one of five
  canonical forms — field-presence, enum-membership, cardinality, schema-conformance,
  cross-field. Resolves ERA F2 + F5.
- **`04_Specification_Templates.md`** — `trigger_disambiguator` entity. Formal predicate-based
  resolution of ambiguous trigger phrases (`output_type_difference`, `domain_specificity`,
  `chain_context`, `user_disambiguation`). Default fallback is always `user_disambiguation`.
  Resolves ERA F1 root cause + F6.
- **`03_Coordination_Patterns.md`** — Handoff Contract Registry. 8 active mode-to-mode
  edges registered as `handoff_contract` instances: Builder→Critic auto-verify,
  Expert→Builder, Strategist→Builder, Synthesizer→Builder, Critic→Builder revision,
  Debugger→Strategist, Critic-audit→Strategist, Strategist→Calibrator. Resolves F2.
- **`16_Operational_Bounds.md`** — Metric #10 `mode_selection_accuracy`. Primary
  measurement: re-routing rate (`1 - re_routed_events / total_routing_events`) over
  rolling 100-event window, sourced from Module 19 `routing_decision_log`. Calibration:
  weekly Critic-adversarial sample of 20 decisions. Variant-aware thresholds: 90%
  overall, 95% per-variant. Drift rule: 5pp adversarial-vs-primary delta. Resolves F1 + F4.
- **`19_Memory_Architecture.md`** — `routing_decision_log` schema v1.0. Audit trail of
  every routing decision (separate concern from `routing_index` state). Retention:
  rolling 1000 entries + permanent re-route archive. Resolves F4.
- **`19_Memory_Architecture.md`** — `tier_2_metric_aggregates` schema. Weekly metric
  persistence beyond rolling window for metric #10 calibration after entries roll out.

### Changed

- **`05_Expert_Agent_Example.md`** — Expert `variants[]` formalized: `regular`,
  `infrastructure`, `ml_infrastructure`, `era`. Each variant declares trigger phrases,
  output format, output template, typical chain position, decision type, risk tier.
  `decision_type_exercised` (required since 6.6.1) now annotated with explicit enum
  constraint and `consumed_by: orchestrator_auto_verify_gate` note. Backward-compat
  default rule preserved until 7.3.0.
- **`07_Critic_Agent.md`** — Critic `variants[]` formalized: `regular`, `linter`,
  `audit`, `adversarial`. Adversarial variant declares explicit `chain_context`
  `activation_predicate` ("active chain pattern includes adversarial verification step;
  decision_type_exercised >= evaluative_judgment").
- **`04_Specification_Templates.md`** — Usage Notes table extended: "Handoff" renamed
  to "Handoff Contract"; "Trigger Disambiguator" row added; legacy "Handoff" row
  preserved for backward reference. KF 7.2 field summary table added.
- **`16_Operational_Bounds.md`** — Corrective Action Summary table extended with 5
  new rows for metric #10 thresholds.
- **`00_Project_Instructions-Claude.md`** — Static Zone updated. Orchestrator writes
  `routing_decision_log` entry on every mode activation; re-routing events MUST set
  `re_routed: true` with `re_route_reason`. New Mode Selection Accuracy Awareness
  section: orchestrator evaluates metric #10 thresholds at chain completion.
  Identity string updated 7.0.0 → 7.2.0.

### Wiki

- New entry: `wiki/patterns/mode-variants-taxonomy.md` — pattern formalizing variant
  taxonomy when a single mode label hides multiple output formats
- New entry: `wiki/diagnostics/handoff-payload-schema-gap.md` — reusable ERA finding
  category; 3-step structural check for multi-mode-chain audits
- New entry: `wiki/methodologies/external-source-to-kf-mapping.md` — codified 3-step
  methodology for translating practitioner guides through KF abstractions

### Resolved Findings

| ID | Sev | Concern | Resolution |
|----|-----|---------|------------|
| F1 | 1 | Mode-label collisions | `variants[]` formalized; metric #10 variant-aware |
| F2 | 2 | Handoff payload schema gaps | `Handoff_Contract` entity + 8-edge registry |
| F3 | 2 | `decision_type_exercised` not on schema | Enum constraint + `consumed_by` |
| F4 | 2 | No routing-decision logging | `routing_decision_log` schema + orchestrator behavior |
| F5 | 3 | Handoff naming inconsistency | Absorbed into F2 |
| F6 | 3 | Trigger phrase overlaps | Absorbed into F1 |
| F7 | 3 | Module 25 / 03 orphan references | Deferred to docs pass |

Critic phase added P2-Δ1 (canonical-form rule for `validation_checks[].assertion`).
Cascade exited with 0 unresolved Sev 1 findings.

---

## [7.1.0] - 2026-04-29

### 🔬 Module 25 — Entity Relationship Analysis & Inhibition-First Framing

### Added

- **Module 25 — Entity Relationship Analysis (ERA)** (`25_entity_relationship_analysis.md`): Adversarial checklist for relationship-graph reasoning. Compiled into Claude Code as both CC Skill and CC Doc — `.claude/skills/kf/era.md` and `.claude/docs/knowledgeforge/25_entity_relationship_analysis.md`. ERA pass escalation reached Severity 2 on the compiler interface, fixed by handling titled `## CC Skill` sections.

### Changed

#### `18_Salience_Allocation.md`
- Added inhibition-first framing spec note — salience scoring now starts from "what to suppress" rather than "what to amplify," aligning with imagination-as-suppression evidence in the wiki

#### `01_Navigator_Agent.md`
- Version aligned to 7.1.0

### Wiki

- New entry: imagination-as-suppression — evidence supporting inhibition-first framing
- New entry: disambiguation-loop-hint pattern (accretion candidate)

---

## [7.0.5] - 2026-04-25

### Fixed

- **`00_Project_Instructions-Claude.md`** — Propagated deterministic-first meta-principle to compiled outputs. The principle now reads consistently across orchestrator and all platform variants: "Before invoking LLM judgment, exhaust deterministic checks. Before fixing, reproduce. Before acting, triage."

---

## [7.0.4] - 2026-04-22

### Added

- **`07_Critic_Agent.md`** — Loop exit protocol with `circuit_breaker_exemption` block. Critic can now exit a verification loop cleanly when the same finding fires twice without new evidence, instead of triggering the 3-failure circuit breaker.
- **`21_Knowledge_Accretion.md`** — Terminal state spec: quality test, missing-indicator handling, `accretion_pending` flag for entries that pass detection but fail Gate 4a/4b validation.

---

## [7.0.3] - 2026-04-20

### Added

- **`07_Critic_Agent.md` + `17_Temporal_Knowledge.md`** — Boundary scoring and research staleness gate. Findings older than the temporal staleness threshold require re-grounding before they count.
- **`21_Knowledge_Accretion.md`** — `source_fingerprint` deduplication: partial match case, dedup principle, Critic-side detection formula. Prevents re-filing the same accretion candidate from a near-duplicate trigger.

---

## [7.0.2] - 2026-04-18

### Added

- **`03_Coordination_Patterns.md`** — Dual fingerprinting protocol completed: delta rule, expected benefit, cross-reference to loop_exit_protocol. Each chain step now carries both an input fingerprint and a state-delta fingerprint, enabling exact loop detection.

---

## [7.0.1] - 2026-04-15

### Added

- **`02_Builder_Agent.md`** — Pre-registration git protocol: skip conditions, deviation rationale required when actual implementation diverges from pre-registered plan
- **`09_Debugger_Agent.md`** — CI Failure Feedback Loop: fingerprint comparison logic to detect repeated CI failures from the same root cause
- **`16_Operational_Bounds.md`** — Pure Decision Functions: decision catalog + testability format
- **`20_Permission_Model.md`** — Allow-With-Mutation expanded: hook contract, audit trail, deny-vs-mutate rule

---

## [7.0.0] - 2026-04-13

### 🏗️ Compiler Pipeline — Single Source of Truth, Hook-Driven Routing, CI Automation

KnowledgeForge 7.0.0 is a full infrastructure build — six phases completed across one development cycle. The framework went from a manually-maintained set of files to a compiled, hook-driven, CI-automated system. **All module specs now live in `knowledgeforge-core`. Variant repos (`knowledgeforge-cc`, `knowledgeforge-cp`) are compilation targets — never edited directly for module-level changes.**

### Phase 1 — Pre-Prompt Routing Hook

- **`kf-route.py`** fires as a `UserPromptSubmit` hook before Claude sees any prompt
- Calls Gemini Flash Lite with a compact module index (~2K tokens) to classify the request and inject `[KF-ROUTE]` directives
- Replicates Claude Projects' semantic retrieval in Claude Code at ~200ms overhead and zero API cost
- **`scripts/deploy-hooks.sh`** — single-source deploy script that keeps all hook variants in sync

### Phase 2 — Decomposed Skills and Docs

- Monolithic orchestrator decomposed into discrete `## CC Skill` and `## CC Doc` sections per mode
- Skills load on-demand via the hook layer; docs are reference material
- Cross-cutting cognitive infrastructure modules (12–24) compile into `.claude/docs/knowledgeforge/` for dynamic loading

### Phase 3 — Stop Gate and State Survival Hooks

Five hooks completing the session lifecycle:

- **`kf-stop-validator.py`** (Stop) — per-mode completion checklists block premature stops
- **`kf-precompact.py`** (PreCompact) — saves routing index + active mode state before context compaction
- **`kf-postcompact.py`** (PostCompact) — restores state after compaction so routing accuracy survives long sessions
- **`kf-edit-nudge.py`** (PostToolUse) — appends checkpoint nudge after every 10 file edits
- **`kf-session-start.py`** (SessionStart) — restores previous session state on launch

### Phase 4 — Module Spec Updates

15 modules updated with spec-level changes from six integration plans and the first batch of enhancement specs. Key additions:

- Deterministic-first meta-principle (M00)
- Pre-registration git protocol (M02)
- Dual fingerprinting + spec drift checkpoint (M03 / ENH-006)
- Context hygiene rules (ENH-007)

### Phase 5 — Model Profiles

Five model profiles for all KF-relevant models, each mapping strengths, weaknesses, and KF overhead calibration:

| Profile | Role |
|---------|------|
| `claude-sonnet-4` | Primary CC model — KF 7.0 overhead baseline |
| `claude-opus-4` | Frontier — reduced overhead on evaluative, full on novel |
| `gpt-5` | Cross-provider judge only (Module 12 isolation rule) |
| `gemini-flash-lite` | Routing hook only — speed over depth |
| `gemma-3-4b` | Local fallback for routing when cloud unavailable |

### Phase 6 — Compiler MVP

- **`kf-compile.py`** extracts tagged sections (`## CC Skill`, `## CC Agent`, `## CC Doc`, `## CC Rules`) from canonical module specs and writes them to the correct variant repo paths
- Dry-run, diff, and full-compile modes
- Exit 1 on any missing section so broken annotations fail loudly

### CI Automation

Three GitHub Actions workflows handle all cross-repo sync automatically on push to core:

- **`compile-cc.yml`** — runs `kf-compile --target claude-code` on module changes, opens a PR in `knowledgeforge-cc`
- **`sync-hooks-cc.yml`** — copies hook scripts directly to CC on hook changes
- **`compile-cp.yml`** — syncs CP modules from core

### Compile Map

Human-navigable map of every compiled output → source module section, with clickable links to the exact heading: **[load-map-claude-code.md](https://github.com/internexio/knowledgeforge-core/blob/main/load-map-claude-code.md)**

### Added (Claude Code variant)

- **KF usage logging + `/kf-stats` command** — tracks mode invocations, chain lengths, hook firing rates; surfaces operational metrics on demand
- **Section TOCs** in compiled agents — linkified Section-Load Map paths point to actual CC files

### Upgrade Guide (v6.6 → v7.0)

1. **Do not edit cc/cp module files directly** — all module-level edits must happen in `knowledgeforge-core` and flow through the compiler
2. **Install hooks** — run `scripts/deploy-hooks.sh` from `knowledgeforge-core` to install the routing, state, and validator hooks
3. **Configure routing** — `kf-route.py` requires a Gemini API key; falls back to local `gemma-3-4b` if configured
4. **CI is opt-in** — workflows live in `knowledgeforge-core/.github/workflows/`; cc/cp receive PRs automatically once enabled

---

## [6.6.3] - 2026-04-12

### Added

- **`01_Navigator_Agent.md`** — `kf-fit-check` CC Skill section: user-education component that surfaces whether KF overhead is appropriate for the current request, helping users learn when to bypass mode activation entirely
- **`00_User_Quickstart.md`** — User onboarding entry point. First-run guidance, mode trigger cheatsheet, when-not-to-use-KF examples

---

## [6.6.2] - 2026-04-11

### Added

- **`01_Navigator_Agent.md`** — Step 4 Loop Detection added to Navigator protocol. Detects when the user is re-asking the same routing question and offers a confusion-detection bypass instead of looping through Navigator again.

---

## [6.6.1] - 2026-04-10

### Changed

- Version bump and consistency pass across all modules to align with cc/cp variant compilation prep work that became 7.0.0

---

## [6.5.0] - 2026-04-09

### 🧠 Memory Upgrade — Semantic Search, Taxonomy Enforcement, Verbatim History Mining

Three new modules completing the KF memory system from write-time vocabulary control through query-time semantic retrieval across both Tier 0 and Tier 3.

### Added

- **Module 22 — Semantic Wiki Search** (`22_Semantic_Wiki_Search.md`): Metadata-gated two-phase retrieval over wiki/ (Tier 0). Phase 1: domain/topic/tag pre-filter. Phase 2: vector similarity scoring over filtered candidates. Closes the 35-point recall gap: ~60% R@10 (no filter) → ~95% R@10 (hierarchical filter). Score fusion: 0.65 semantic + 0.20 importance + 0.15 recency-weighted decay. ChromaDB/LanceDB embedded backends. Grep fallback with mandatory logging.

- **Module 23 — Taxonomy Enforcement** (`23_Taxonomy_Enforcement.md`): Fixed controlled vocabulary enforced at write time. Three-tier hierarchy: domain → topic → tags. 10 domains, ~40 topics, 55 approved tags. Write-time rejection with nearest-match suggestions (Levenshtein). Vocabulary extension protocol requires justification, sample entries, version bump, and index rebuild. Prevents tag fragmentation that degrades Module 22 filter reliability.

- **Module 24 — Verbatim History Mining** (`24_Verbatim_History_Mining.md`): Tier 3 rewrite from grep-only to semantic vector search via MemPalace sidecar (`github.com/Drlordbasil/MemPalace`). Core finding: verbatim + semantic = 96.6% R@5; pre-summarized + semantic = 84.2% R@5 — 12.4-point permanent recall loss from pre-compression. Importance-weighted exponential decay with half-lives from 7 days (importance 1) to 90 days (importance 5). MCP tool integration: `store_memory`, `search_memories`, `update_importance`, `decay_stale`. Session-end flush protocol with importance threshold gate.

### Changed

#### `19_Memory_Architecture.md`
- Version bumped to 6.5.0
- Tier 3 description updated from "grep-only" to MemPalace sidecar with semantic retrieval
- Tier 3 now includes recall benchmarks: 96.6% R@5 (verbatim+semantic), 84.2% (pre-summarized), ~60% (grep)
- Verbatim storage principle added: "Store verbatim. Compress at delivery if requested. Never compress before storage."
- Related Modules extended with Modules 22, 23, 24

#### `21_Knowledge_Accretion.md`
- Version bumped to 6.5.0
- Filing protocol extended with two new gates before disk write:
  - **Gate 4a — Taxonomy:** Validate domain/topic/tags against Module 23 vocabulary. Reject on invalid term; provide nearest-match suggestion.
  - **Gate 4b — Embedding:** Compute and upsert into Tier 0 vector index (Module 22). Trigger index rebuild on new domain/topic combination.
- Filing to disk is now Step 5, after both gates pass
- Quality checklist updated with taxonomy and embedding checkboxes
- Tier 3 description in `memory_tiers` block updated to reflect MemPalace sidecar (Module 24)
- Related Modules extended with Modules 22, 23, 24

### Architectural Coherence

Modules 22, 23, and 24 share one design principle: fixed vocabulary at write, semantic retrieval at query, verbatim storage always. This principle is now consistent across Tier 0 (wiki) and Tier 3 (history).

Module 21 (accretion) is the write-time coordinator. Modules 22 and 24 are the query-time consumers. Module 23 is the shared vocabulary layer that makes both filters reliable. The same taxonomy field values appear in both wiki entries (Tier 0) and conversation turns (Tier 3), enabling true cross-tier metadata filtering.

### Upgrade Guide (v6.4.0 → v6.5.0)

1. **Upload three new module files** — `22_Semantic_Wiki_Search.md`, `23_Taxonomy_Enforcement.md`, `24_Verbatim_History_Mining.md`
2. **Replace two existing files** — `19_Memory_Architecture.md`, `21_Knowledge_Accretion.md`
3. **No behavioral change to existing modes** — Changes affect memory retrieval and accretion filing; mode routing and output format unchanged
4. **MemPalace setup (Claude Code only)** — Install MemPalace MCP sidecar for full Module 24 functionality; grep fallback is active until then
5. **Vector DB setup (Claude Code only)** — `pip install chromadb` for Module 22; index builds automatically on first accretion after upgrade

---

## [6.4.0] - 2026-04-07

### 🧬 Neuro-Symbolic Identity — Empirical Validation, Cost Observability, Knowledge Accretion

KnowledgeForge 6.4 establishes KF's architectural identity as a neuro-symbolic system and provides the empirical backing. Duggan et al. (ICRA 2026) independently validated the pattern: symbolic orchestration routing to neural execution outperforms end-to-end by ~3× on success rate and ~100× on energy efficiency. Three design decisions KF made on intuition now have peer-reviewed support.

### Added

- **Architectural Identity section** in `06_Quick_Reference.md` — neuro-symbolic pattern definition, empirical results table, KF design-decision mapping, full citation
- **Token Cost Per Mode metric (#9)** in `16_Operational_Bounds.md` — per-mode token tracking with 40% chain budget ceiling, rolling 20-activation average, corrective actions for disproportionate mode cost; rationale grounded in Duggan et al. energy efficiency finding
- **`wiki/architecture/neuro-symbolic-pattern-validation.md`** — accretion candidate filed to Tier 0 persistent knowledge; importance 4, grounding 0.85, staleness stable; contains KF mapping table and reuse context for external collaborator communications

### Changed

#### `06_Quick_Reference.md`
- Version bumped to 6.4.0
- Architectural Identity section inserted after The Meta-Principle

#### `16_Operational_Bounds.md`
- Version bumped to 6.4.0 (was 6.2.0)
- Token Cost Per Mode added as metric #9
- Corrective Action Summary table updated with mode cost row

### Upgrade Guide (v6.3.2 → v6.4.0)

1. **Replace two module files** — Upload updated `06_Quick_Reference.md` and `16_Operational_Bounds.md`
2. **No new module files required** — `wiki/` directory is for Claude Code filesystem context, not Claude Project uploads
3. **Architectural Identity section is immediately usable** — reference it in external proposals or when evaluating new mode additions

---

## [6.3.2] - 2026-04-07

### 🔧 Linter Fixes — Cross-Reference Integrity and Documentation Gaps

### Fixed

- **`17_Temporal_Knowledge.md`** — Removed verbatim duplicate of entire file (merge artifact from v6.3.1 pull); added `18_Salience_Allocation` to `related` field and Related Modules prose section
- **`18_Salience_Allocation.md`** — Added `21_Knowledge_Accretion` to `related` YAML field (broken reciprocal reference)
- **`06_Quick_Reference.md`** — Added 6.3.1 content to KF-6 section (decay formula, domain half-life table, pinning behavior) and KF-7 section (access-driven salience signal); bumped to 6.3.1
- **`README.md`** — Added v6.3 and v6.3.1 rows to Version History table; added "What's New in 6.3.1" section
- **`CHANGELOG.md`** — Added v6.3 and v6.3.1 rows to Version Philosophy table

### Upgrade Guide (v6.3.1 → v6.3.2)

Documentation and cross-reference fixes only. No behavioral changes. Replace updated files in your Claude Project knowledge base if you want the Quick Reference decay formula and correct cross-links.

---

## [6.3.1] - 2026-04-07

### 🧠 Knowledge Maintenance — Autonomous Decay, Pinning, and Consolidation

KnowledgeForge 6.3.1 extends the knowledge layer with production-grade maintenance mechanics. Temporal decay is now importance-weighted with domain-specific half-lives. Salience scoring gains an access-driven signal from wiki access logs. Knowledge Accretion gains an autonomous maintenance cycle with cost budgeting, lineage-safe consolidation, and rotating linter coverage guarantees.

### Changed

#### `17_Temporal_Knowledge.md`
- Added importance-weighted exponential decay model (importance 1–5 scales decay rate)
- Added knowledge pinning — pinned entries exempt from staleness pressure
- Added domain half-life table (code snippets decay fast; foundational concepts decay slowly)
- Added decay-staleness_risk consistency check (linter flags conflict between calculated decay and stated staleness_risk)
- Extended `temporal_entry` schema with `importance` (int 1–5) and `pinned` (boolean) fields

#### `18_Salience_Allocation.md`
- Added access-driven salience signal source from wiki access logs (Module 21 integration)
- Access frequency and recency now feed the salience score formula alongside goal_relevance and urgency

#### `21_Knowledge_Accretion.md`
- Added autonomous maintenance cycle with cost budgeting (heuristic-first, LLM-optional)
- Added access logging with LRU+LFU composite salience scoring
- Added lineage-safe consolidation protocol (merge with provenance, never delete entries with live lineage)
- Added rotating linter coverage guarantee (offset-based scheduling, coverage SLA)
- Extended `accretion_candidate` metadata with `importance` field (int 1–5, aligns with Module 17 decay model)

#### `00_Project_Instructions-Claude.md`
- Version bump to 6.3.1
- Module Reference updated for Modules 17, 18, 21

### Upgrade Guide (v6.3.0 → v6.3.1)

1. **Replace three module files** — Upload updated `17_Temporal_Knowledge.md`, `18_Salience_Allocation.md`, `21_Knowledge_Accretion.md`
2. **Replace orchestrator** — Upload updated `00_Project_Instructions-Claude.md`
3. **No behavior change for most interactions** — Changes affect knowledge base maintenance behavior; mode routing and output format unchanged

---

## [6.3.0] - 2026-04-05

### 🏗️ Infrastructure Planning — First-Class Triggers, Templates, and Domain Checklists

KnowledgeForge 6.3 adds infrastructure planning as a native capability. Four new mode triggers route infrastructure design, hosting audits, model deployment, and moat analysis to appropriate chains. Two new specification templates provide structured scaffolding. Three new Expert domain adaptations enforce adversarial depth on infrastructure-specific failure modes.

### Added

- **Infrastructure planning mode triggers** in `00_Project_Instructions-Claude.md`:
  - Infrastructure architecture design → Expert (infra domain) → Builder chain
  - Hosting audit / SPOF analysis / decomposition readiness → Critic (audit variant)
  - Self-hosted model deployment / GPU sizing / inference serving → Expert → Strategist → Builder chain
  - Competitive moat / defensibility analysis → Expert → Strategist chain

- **Infrastructure chain patterns** in Mode Chaining section:
  - "Audit infrastructure and design architecture" → Critic (audit) → Expert (infra) → Builder
  - "Plan model deployment and validate" → Expert → Strategist → Builder → Critic (adversarial)
  - "Design for competitive moat" → Expert → Strategist
  - "Inventory and decompose" → Critic (audit) → Strategist → Builder
  - "Size hardware for models" → Expert (ML infra) → Strategist

- **Infrastructure Architecture Specification template** in `04_Specification_Templates.md`:
  - Service catalog with criticality, model dependency, failover strategy, decomposition readiness
  - Networking topology (internal communication, auth, public/private surface, DNS)
  - Hardware plan (current + planned, with phase tracking and monthly cost)
  - Model-to-hardware mapping (VRAM, latency, throughput, time-sharing, fallback)
  - Hot-swap / failover strategies with revenue-critical pattern
  - Phased deployment with rollback plans per phase
  - Security model with sensitive data classification and tracking data isolation
  - Competitive moat analysis section (optional — for "hard to copy" architectures)
  - Monitoring per service and infrastructure

- **Hosting Audit & Decomposition Readiness template** in `04_Specification_Templates.md`:
  - Server inventory (specs, networking, services, cost, redundancy, backups)
  - Networking topology audit (private network, VPN, DNS, firewalls, TLS)
  - Database & state inventory with backup status and last tested restore date
  - Traffic & load profiling (requests/day, peak patterns, resource profile, capacity limits)
  - SPOF analysis — critical SPOFs, knowledge SPOFs, monitoring gaps
  - Decomposition readiness ratings: Ready / Needs Work / Tightly Coupled / Unknown
  - Extraction priority ranking (failure impact × extraction ease × resource benefit)
  - Provider capabilities assessment (private networking, internal-only servers, GPU, cost model)
  - Cost estimates for expansion options

- **Infrastructure domain adaptations for Expert** in `05_Expert_Agent_Example.md`:
  - `infrastructure_architecture` domain: compound failures (simultaneous host failures, GPU/CPU resource contention), blast radius (inference server loss, model weight corruption, network partition), assumption inversions (co-location, VRAM time-sharing, batch tolerance, internal auth), design implications (coupling that survives decomposition, hot-swap hidden dependencies, worse intermediate states)
  - `ml_infrastructure` domain: compound failures (routing model misclassification + API rate limit, VRAM competition under load), blast radius (fine-tuned model drift detection lag, inference engine crash failover latency), assumption inversions (CPU vs GPU latency, quantized VRAM at max context, batch latency tolerance), design implications (tier cliff, routing model as single point of intellectual failure)
  - `hosting_audit` domain: compound failures (shared server/db failure cascades), blast radius (actual vs documented recovery time, "non-critical" service reclassification), assumption inversions (backups never tested, hardcoded localhost, provider private networking cost), design implications (accidental vs deliberate colocation, untested service independence)

### Changed

#### `06_Quick_Reference.md`
- Added Expert (infra) row to Agent Modes table
- Added infrastructure chain patterns to Mode Combinations (5 new patterns)
- Added infrastructure planning flows to Integration Flows (4 new flows)
- Updated title and version references to 6.3

#### `04_Specification_Templates.md`
- Added Infrastructure Architecture and Hosting Audit rows to Usage Notes table
- Added KF 6.3 field summary (`decomposition_readiness`, `moat`)

### Upgrade Guide (v6.2 → v6.3)

1. **Replace updated files** — Upload updated versions of `00_Project_Instructions-Claude.md`, `04_Specification_Templates.md`, `05_Expert_Agent_Example.md`, `06_Quick_Reference.md` to your Claude Project knowledge base
2. **No new files required** — 6.3 adds content to existing modules, not new module files
3. **New triggers are active immediately** — Infrastructure planning requests will route correctly once the orchestrator file is updated
4. **Templates are available on demand** — The two new templates in Module 04 are used when Expert → Builder chains produce architecture documents

---

## [6.2.0] - 2026-04-04

### 🔁 Knowledge Accretion — Closing the Knowledge Evaporation Loop

KnowledgeForge 6.2 adds Module 21 and extends the memory architecture to four tiers. KF now gets smarter through use: mode outputs that contain reusable knowledge are detected, filed, and available in future sessions.

### Added

- **`21_Knowledge_Accretion.md`** — Cross-cutting knowledge persistence module.
  - Accretion signal detection across all modes (novelty + reuse value conditions)
  - Dual runtime: Claude Code (auto-file to Tier 0) vs. Claude Projects (surface to user as compilation candidate)
  - `ACCRETION_CANDIDATE` flag system with category tagging (patterns, frameworks, diagnostics, configs, domain-knowledge)
  - Knowledge base linter via Critic health check variant (contradiction detection, staleness flagging)
  - Grounding-gated accretion: candidates below 0.6 grounding require caveat before filing (Module 15 integration)
  - Temporal metadata on all accreted entries (Module 17 integration)
  - Permission-aware filing: MEDIUM base, HIGH for customer-facing knowledge bases (Module 20 integration)
  - Over-accretion monitoring via Metacognitive Monitor (Module 14 integration)
  - Tier 0 as accretion target layer, extending Module 19 to four tiers
  - Calibrated accretion quality for production knowledge bases (Module 12 integration)

### Changed

#### `19_Memory_Architecture.md`
- Extended from three-tier to four-tier model
- Added Tier 0 (persistent domain knowledge) as the accretion target layer
- Updated core approach to reflect cross-session knowledge continuity

#### `07_Critic_Agent.md`
- Added knowledge base linter variant for health checks
- Linter detects contradictions and staleness across accumulated knowledge
- Linter contradictions feed back as accretion candidates (self-correcting loop)

#### `08_Synthesizer_Agent.md`
- Added accretion check in Phase 4 — novel patterns flagged as ACCRETION_CANDIDATE

#### `12_Calibration_Layer.md`
- Added knowledge base accretion to always_calibrate triggers

#### `14_Metacognitive_Monitor.md`
- Added positive novelty detection — accretion signal (novel reusable output) complements existing confidence_degradation
- Added accretion monitoring profile (over-accretion, accretion drift)

#### `15_Grounding_Scores.md`
- Grounding scores gate accretion quality — candidates below 0.6 require caveat
- Added accretion-specific grounding rules

#### `17_Temporal_Knowledge.md`
- Accreted entries carry temporal metadata and staleness_risk scores

#### `20_Permission_Model.md`
- Added accretion permission rules (MEDIUM base, HIGH for customer-facing knowledge bases)

#### `02_Builder_Agent.md`, `05_Expert_Agent_Example.md`, `09_Debugger_Agent.md`, `10_Strategist_Agent.md`, `11_Calibrator_Agent.md`
- Added accretion checks — novel outputs flagged as ACCRETION_CANDIDATE (Module 21 integration)

#### `06_Quick_Reference.md`
- Added Module 21 (Knowledge Accretion) to module reference table
- Added KF-10 shorthand mapping (21_Knowledge_Accretion)
- Updated integration flows for accretion (Mode output → KF-10 accretion check → Tier 0 / surface / skip)
- Updated cross-linking matrix for Module 21

#### All Remaining Modules (01, 03, 04, 13, 16, 18)
- Version bumped to 6.2.0

### ChatGPT Support Discontinued

`00_Project_Instructions-ChatGPT.md` is no longer maintained. The 21-module framework exceeds ChatGPT Projects' 8,000 character limit for Project Instructions. Use Claude Projects with `00_Project_Instructions-Claude.md`.

### Upgrade Guide (v6.1 → v6.2)

1. **Add new file** — Upload `21_Knowledge_Accretion.md` to your Claude Project knowledge base
2. **Replace updated files** — Replace modules 19, 20, 07, 08, 12, 14, 15, 17 and all mode agents with updated versions
3. **Update Project Instructions** — Copy the new `00_Project_Instructions-Claude.md` content
4. **No behavior change for simple interactions** — Accretion signals fire only when novel, reusable knowledge is produced

---

## [6.1.0] - 2026-04-01

### 🏗️ Production-Tested Orchestration Architecture

KnowledgeForge 6.1 is the most comprehensive update since v4's simplification. Every module updated, two new modules added, and the orchestrator completely rewritten as a behavioral prompt.

The architectural directives implemented in this release come from analysis of production-tested patterns in Anthropic's own Claude Code infrastructure — the same orchestration architecture running at scale. The core insight: the moat in compound AI systems is the harness, not the model. Getting the routing logic, memory architecture, and verification patterns right is what separates systems that work from systems that degrade.

Every directive was right-sized for KF's use case, not cloned from Anthropic's scale.

### Added

- **`19_Memory_Architecture.md`** — Three-tier memory system for long-session routing accuracy.
  - Tier 1 (routing index): always loaded, ~150 chars/entry, max 30 entries — modes engaged, decisions made, task state, artifacts, expertise level, open items
  - Tier 2 (mode state): loaded on demand when a mode activates, swapped on transitions, one mode at a time
  - Tier 3 (history): never re-read in full — grep-only for specific identifiers
  - Skeptical verification rule: treat accumulated context as hints, not facts. Verify before acting on stale data.
  - Consolidation cycle: Orient → Gather → Consolidate → Prune. Output is a diff, not a silent rewrite.
  - Context pressure response at 75% / 80% / 85% utilization thresholds
  - Implements Directive 2 (Three-Tier Memory Architecture)

- **`20_Permission_Model.md`** — Layered risk classification and capability gates.
  - LOW (reckonings, routing, formatting): auto-approve
  - MEDIUM (evaluative judgments, 2-mode chains, artifact drafts): auto-approve with logging
  - HIGH (novel judgments, 3+ mode chains, irreversible recommendations): human confirmation required
  - Risk escalation rules: chain length ≥ 3 → minimum MEDIUM; confidence < 0.5 → tier +1; adversarial finding → HIGH
  - Capability profiles per mode for sub-agent deployment (read/write/escalate/restriction)
  - Sub-agent inheritance: cannot escalate own permissions
  - ODS-specific permission rules (profile read/update/assert/bridge tiers)
  - Circuit breakers: 3-failure threshold and 2-chain-step threshold
  - Blocking budgets for autonomous operation modes
  - Implements Directives 5 and 6 (Permission Model + Fork-Join Capabilities)

### Changed

#### `00_Project_Instructions-Claude.md` — Orchestrator
- Complete rewrite as behavioral prompt instructions. The orchestrator is now a single behavioral prompt with zero programmatic routing code — all classification, routing, and chaining decisions made by the model reading the prompt.
- Static/dynamic prompt boundary established: static zone (core rules, decision classification, mode triggers, quality gates, routing index) stays identical across all modes for cache preservation; dynamic zone changes per mode transition.
- Automatic adversarial verification added to qualifying chains: Builder output, Strategist recommendations, ODS profiles, any 3+ mode chain. Critic framed as "find what the producing agent missed — assume at least one significant flaw."
- Circuit breakers: mode fails 3 consecutive times → halt + surface diagnostics. Chain fails at same step twice → abort + surface partials.
- Routing index integration: every routing decision reads the index first; every completion updates it.
- Permission-aware output framing: LOW → direct answer, MEDIUM → confidence + assumptions, HIGH → explicit human-review flag.
- Implements Directives 1, 3, 4 (Prompt-Based Orchestration, Cache-Aware Switching, Adversarial Verification)

#### `03_Coordination_Patterns.md`
- Added automatic adversarial verification section with `verification_required` flag
- Yield tracking metric: healthy 20–80% range; below 20% = framing too soft; above 80% = rebuild not patch
- Added capability restrictions per mode in chains: per-mode read/write/escalate/restriction boundaries; cross-mode modification goes through orchestrator only
- Added mode transition cost heuristic: switch value should exceed context/cache cost
- Integrated with Module 19 (routing index for handoff context) and Module 20 (chain risk escalation)

#### `04_Specification_Templates.md`
- Added `capabilities_when_subagent` field to agent spec template (read/write/create/modify/escalate/restriction)
- Added `risk_tier` field to agent spec
- Added `verification_required` field for chain output specs
- Updated KF field summary table for modules 19–20

#### `06_Quick_Reference.md`
- Added Memory Architecture (Module 19) quick reference section
- Added Permission Model (Module 20) quick reference section
- Added anti-patterns section: don't build decoy/anti-distillation; don't optimize cache before correctness; don't copy exact gate counts; right-size everything to actual scale
- Updated integration flows with auto-verification chain patterns
- Updated cross-linking matrix for modules 19–20
- Added 4 new operational metrics: cache hit rate (≥80%), circuit breaker status (<3 failures), mode transition cost (<15% chain cost), consolidation efficiency (≥20% reduction)

#### `07_Critic_Agent.md`
- Added adversarial variant protocol: distinct activation triggers, framing ("assume at least one significant flaw exists, find it"), severity 2+ filter, yield tracking
- Healthy yield range 20–80%: below 20% = framing too soft, tighten; above 80% = artifact quality too low, flag for rebuild
- Integrated with Module 20 for risk tier escalation on findings

#### `14_Metacognitive_Monitor.md`
- Added user-side session health monitoring (Directive 7):
  - Repetition detection: user asks same question differently (routing wrong or answer insufficient)
  - Escalation signals: caps, emphasis, explicit dissatisfaction markers
  - Correction frequency: >2 corrections = mode selection or depth miscalibrated
- Response protocol: acknowledge + surface routing decision + offer alternative mode or depth. Shifts to shorter, more direct responses.
- Skeptical verification integration from Module 19

#### `16_Operational_Bounds.md`
- Added 4 new operational metrics with corrective actions:
  - Cache hit rate: target ≥80%; below → audit prompt changes for static-zone violations
  - Circuit breaker status: target <3 consecutive failures; triggered → halt, surface diagnostics
  - Mode transition cost: target <15% of chain cost; high → review chain design or handle inline
  - Consolidation efficiency: target ≥20% context reduction; low → close completed work, check Tier 2 retention

#### All Remaining Modules (01, 02, 05, 08, 09, 10, 11, 12, 13, 15, 17, 18)
- Version bumped to 6.1.0 across all modules
- Cross-links updated to reference Modules 19 and 20 where relevant
- Changelog entries added to module metadata
- Behavioral refinements aligned with meta-principle and new architectural patterns

### Architecture Directives Implemented

| Directive | What It Does | Module(s) |
|-----------|-------------|-----------|
| D1: Prompt-Based Orchestration | Orchestrator is a behavioral prompt — no code routing | 00 |
| D2: Three-Tier Memory | Routing index + mode state + history tiers | 19 |
| D3: Cache-Aware Mode Switching | Static/dynamic boundary preserves cache prefix | 00, 03 |
| D4: Adversarial Verification | Auto-fires on qualifying chains | 00, 03, 07 |
| D5: Permission Model | LOW/MEDIUM/HIGH risk tiers with human gates | 20 |
| D6: Fork-Join Capabilities | Least-privilege capability profiles per mode | 03, 04, 20 |
| D7: User-Side Health Monitoring | Frustration/repetition/correction detection | 14 |

### Anti-Patterns Documented (Not Implemented)

Per Directive 9 — patterns from the source analysis that don't apply to our use case:
- **Decoy/anti-distillation** — competitive defense, not applicable to B2B products
- **Cache optimization before correctness** — our scale doesn't justify the complexity
- **Exact six-layer permission gates** — Claude Code's threat surface (arbitrary bash exec) ≠ our threat surface (bad recommendations)
- **15-second blocking budget specifically** — right-size to your interaction patterns, not Anthropic's terminal UX

### Philosophy

> "The moat in compound AI systems is the orchestration harness, not the model."

---

## [6.0.0] - 2026-03-28

### 🧠 Cognitive Architecture Overhaul

KnowledgeForge's most significant architectural shift since v4's simplification. This release adds 7 cognitive infrastructure modules, redesigns the Navigator for precision firing, and establishes the meta-principle that KF modes patch weaknesses — not scaffold strengths.

### Added
- **12_Calibration_Layer.md** — Multi-run stability scoring and bias detection for high-stakes outputs
- **13_Decision_Classification.md** — Reckoning / evaluative / novel judgment routing (the Ozymandias Test)
- **14_Metacognitive_Monitor.md** — Self-monitoring, stuck state detection, and confidence tracking
- **15_Grounding_Scores.md** — Evidence quality scoring (0.0–1.0) and citation grounding
- **16_Operational_Bounds.md** — Scope constraints, guard rails, and context utilization targets (40–80%)
- **17_Temporal_Knowledge.md** — Knowledge cutoff awareness and recency weighting
- **18_Salience_Allocation.md** — Attention and detail weighting across response components

### Changed
- **Meta-principle established:** KF modes patch Claude's weaknesses, not scaffold its strengths — modes only activate when they prevent a known failure mode
- **Navigator redesigned** — Now fires only on genuine ambiguity; clear intents bypass entirely (eliminates unnecessary routing overhead)
- All agents updated to align with meta-principle: add overhead only when it prevents skipping hypotheses, hiding trade-offs, missing gaps, or over-engineering
- Decision classification runs on every request before routing: reckoning → direct answer < 50 tokens; evaluative/predictive → mode activation; novel → expanded reasoning + human review flag

### Philosophy
> "KF modes patch Claude's weaknesses, not scaffold its strengths."

---

## [5.1.0] - 2026-01-XX

### Calibrator Agent

### Added
- **11_Calibrator_Agent.md** — Generates complexity-appropriate AI coder configuration files (CLAUDE.md, .cursorrules, .windsurfrules); right-sizes guardrails so hobby projects don't get enterprise scaffolding

### Changed
- Refined existing agent modules based on real-world usage patterns
- Mode trigger documentation improved for Calibrator: "setup project", "CLAUDE.md", "configure AI"

---

## [5.0.0] - 2026-01-XX

### Expanded Agent Platform

### Added
- **07_Critic_Agent.md** — Systematic quality assurance; surfaces gaps, contradictions, unstated assumptions, and edge cases; read-only reviewer
- **08_Synthesizer_Agent.md** — Extracts reusable patterns from examples; every pattern requires anti-patterns; creates frameworks with applicability boundaries
- **09_Debugger_Agent.md** — Systematic problem diagnosis through hypothesis generation, testing, and elimination; requires >0.8 confidence before declaring root cause
- **10_Strategist_Agent.md** — Evaluates options with explicit trade-offs and reversibility assessment; forces prioritization — never recommends "do everything"

### Changed
- Expanded mode trigger table to cover new agents
- Mode trigger documentation updated to cover new agents

---

## [4.0.0] - 2024-01-XX

### 🎯 The Great Simplification

A complete architectural overhaul that proves less is more. Consolidated from 41 files down to 7, focusing on essential patterns that deliver maximum value.

### Added
- Unified agent mode structure across Navigator, Builder, QA, and Strategist
- Clear usage scenarios and examples in documentation
- Consistent UNDERSTAND → REASON → SPECIFY → NAVIGATE workflow
- Streamlined quick-start experience

### Changed
- **Major:** Consolidated 41 files into 7 focused components
- Simplified agent definitions to core behaviors only
- Restructured documentation for better scannability
- Refined core philosophy to emphasize practical application

### Removed
- Redundant configuration files
- Overlapping agent variations
- Excessive abstraction layers
- Documentation that restated rather than clarified

### Philosophy
> "Perfection is achieved not when there is nothing more to add, but when there is nothing left to take away." — Antoine de Saint-Exupéry

---

## [3.1.0] - Previous Release

### Overview
The comprehensive multi-file architecture. While feature-complete, real-world usage revealed opportunities for significant simplification.

### Structure
- 41 files across multiple directories
- Granular agent configurations
- Extensive documentation per component
- Multiple abstraction layers

### What We Learned
- More files ≠ more capability
- Users need guidance, not options
- Consistency beats flexibility
- Documentation should guide, not document

---

## [3.0.0] - Foundation Release

### Added
- Initial multi-agent framework
- Core reasoning patterns (UNDERSTAND → REASON → SPECIFY → NAVIGATE)
- Navigator, Builder, QA, and Strategist modes
- Claude Projects integration

### Notes
- Established the foundational concepts that remain central to v4+
- First implementation of specialized agent modes
- Proved the value of structured reasoning workflows

---

## [2.x] - Early Iterations

### Key Learnings
- Identified the four core agent modes that users actually need
- Discovered the importance of clear routing (Navigator)
- Established that quality review (QA) should be separate from creation (Builder)
- Recognized strategic thinking as a distinct mode, not a feature

---

## [1.0.0] - Initial Concept

### Added
- First proof of concept
- Single-agent reasoning enhancement
- Basic structured output patterns

### Notes
Where it all began — a simple idea that AI interactions could be more structured and consistent.

---

## Version Philosophy

| Version | Files | Focus |
|---------|-------|-------|
| 1.0 | ~3 | Proof of concept |
| 2.x | ~15 | Feature exploration |
| 3.0 | ~30 | Comprehensive coverage |
| 3.1 | 41 | Maximum features |
| **4.0** | **7** | **Essential simplicity** |
| **5.0** | **11** | **Expanded agent modes** |
| **5.1** | **12** | **Calibrator + refinements** |
| **6.0** | **19** | **Cognitive architecture overhaul** |
| **6.1** | **22** | **Production-tested orchestration** |
| **6.2** | **23** | **Knowledge Accretion — cross-session learning** |
| **6.3** | **23** | **Infrastructure Planning — first-class triggers, templates, Expert domain adaptations** |
| **6.3.1** | **23** | **Knowledge Maintenance — decay model, pinning, autonomous maintenance cycle** |
| **6.4** | **23** | **Neuro-symbolic identity — empirical validation, token cost observability, first wiki accretion** |
| **6.5** | **24** | **Memory upgrade — semantic wiki search, taxonomy enforcement, verbatim history mining** |
| **6.6** | **24** | **Navigator polish — loop detection, kf-fit-check skill, user quickstart** |
| **7.0** | **24** | **Compiler pipeline — single source of truth in core, hook-driven routing, CI automation, decomposed skills/docs, model profiles** |
| **7.0.x** | **24** | **Module completions — pre-registration git, dual fingerprinting, loop exit protocol, accretion dedup** |
| **7.1** | **25** | **Module 25 (ERA) — entity relationship analysis, inhibition-first salience framing** |

The journey from v1 to v7.1 shows that the best frameworks aren't built by adding — they're refined by removing everything that isn't essential, then expanded only when each addition patches a real failure mode.

---

## Upgrade Guide

### From v6.1 to v6.2

1. **Add new file** — Upload `21_Knowledge_Accretion.md` to your Claude Project knowledge base
2. **Replace updated files** — Replace all module files that have been updated (see [6.2.0] Changed section above)
3. **Update Project Instructions** — Copy the new `00_Project_Instructions-Claude.md` content
4. **Note:** ChatGPT variant is discontinued; use Claude Projects only

### From v6.0 to v6.1

1. **Add two new files** — Upload `19_Memory_Architecture.md` and `20_Permission_Model.md` to your Claude Project knowledge base
2. **Replace all existing files** — All 20 existing module files have been updated; replace them in your project
3. **Update Project Instructions** — Copy the new `00_Project_Instructions-Claude.md` content
4. **No behavior change for simple interactions** — The new architecture fires automatically; reckonings and simple requests are unaffected

### From v3.x to v4.0

1. **Replace all files** — v4 is a clean slate, not a patch
2. **Review new structure** — Familiarize yourself with the 7-file architecture
3. **Update prompts** — Agent modes work the same, but invocation may differ slightly

---

[7.1.0]: https://github.com/internexio/knowledgeforge-cp/compare/v7.0.5...v7.1.0
[7.0.5]: https://github.com/internexio/knowledgeforge-cp/compare/v7.0.4...v7.0.5
[7.0.4]: https://github.com/internexio/knowledgeforge-cp/compare/v7.0.3...v7.0.4
[7.0.3]: https://github.com/internexio/knowledgeforge-cp/compare/v7.0.2...v7.0.3
[7.0.2]: https://github.com/internexio/knowledgeforge-cp/compare/v7.0.1...v7.0.2
[7.0.1]: https://github.com/internexio/knowledgeforge-cp/compare/v7.0.0...v7.0.1
[7.0.0]: https://github.com/internexio/knowledgeforge-cp/compare/v6.6.3...v7.0.0
[6.6.3]: https://github.com/internexio/knowledgeforge-cp/compare/v6.6.2...v6.6.3
[6.6.2]: https://github.com/internexio/knowledgeforge-cp/compare/v6.6.1...v6.6.2
[6.6.1]: https://github.com/internexio/knowledgeforge-cp/compare/v6.5.0...v6.6.1
[6.5.0]: https://github.com/internexio/knowledgeforge-cp/compare/v6.4.0...v6.5.0
[6.4.0]: https://github.com/internexio/knowledgeforge-cp/releases/tag/v6.4.0
[6.3.2]: https://github.com/internexio/knowledgeforge-cp/releases/tag/v6.3.2
[6.3.1]: https://github.com/internexio/knowledgeforge-cp/releases/tag/v6.3.1
[6.3.0]: https://github.com/internexio/knowledgeforge-cp/releases/tag/v6.3.0
[6.2.0]: https://github.com/internexio/knowledgeforge-cp/releases/tag/v6.2.0
[6.1.0]: https://github.com/internexio/knowledgeforge-cp/releases/tag/v6.1.0
[6.0.0]: https://github.com/internexio/knowledgeforge-cp/releases/tag/v6.0.0
[5.1.0]: https://github.com/internexio/knowledgeforge-cp/releases/tag/v5.1.0
[5.0.0]: https://github.com/internexio/knowledgeforge-cp/releases/tag/v5.0.0
[4.0.0]: https://github.com/internexio/knowledgeforge-cp/releases/tag/v4.0.0
[3.1.0]: https://github.com/internexio/knowledgeforge-cp/releases/tag/v3.1.0
[3.0.0]: https://github.com/internexio/knowledgeforge-cp/releases/tag/v3.0.0
