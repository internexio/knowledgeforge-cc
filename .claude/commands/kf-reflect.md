---
description: Surface the current session routing index, risk tier state, and accretion candidates from KnowledgeForge's memory architecture (Modules 19, 20, 21). Auto-writes accepted candidates via the knowledge-librarian agent.
---

Produce a structured session reflection report AND auto-file accepted accretion candidates to the wiki. This is introspective-plus-accretion — do not route to any mode, do not start new engineering work, but DO write candidates that pass the novelty + grounding + taxonomy gates.

## Phase 1 — Reflection report

Output this exact structure:

---
## KF Session Reflection

### Routing Index (Tier 1)
List each entry in the current routing index. Format per entry:
`[mode or "direct"] | [decision type] | [task state / what happened] | [open? closed?]`

If no entries yet (early in session): "No routing decisions recorded yet."

### Session Summary
- **Modes activated:** [list, or "none"]
- **Decision types classified:** [reckoning / evaluative / predictive / novel — counts or list]
- **User expertise signal:** [beginner / intermediate / advanced — based on observed vocabulary, question depth, correction frequency]
- **Active chains:** [any in-progress mode chains, or "none"]
- **Context pressure:** [LOW / MEDIUM / HIGH — estimate based on session length and context utilization]

### Risk Tier
- **Current session tier:** [LOW / MEDIUM / HIGH]
- **Basis:** [what set the tier — single-mode reckoning, chain length, novel judgment, adversarial finding, etc.]
- **Escalations this session:** [any tier escalations and what triggered them, or "none"]

### Accretion Status
- **Candidates flagged:** [count and brief description of each, or "none"]
- **Filed this session:** [paths written to wiki/, or "none / n/a (Claude Projects)"]
- **Surfaced to user:** [any candidates presented for manual filing, or "none"]
- **Over-accretion check:** [flag if > 3 candidates in a standard session]

### Memory Health
- **Routing index size:** [estimated entry count vs. 30-entry budget]
- **Consolidation needed?** [yes / no — based on session length and entry count]
- **Stale entries detected?** [any index entries that may no longer reflect current state]

---

Keep each section factual and brief. If a field is unknown or not applicable, say so — do not fabricate state. The routing index should reflect what actually happened in this session, not a hypothetical.

## Phase 2 — Auto-write accretion candidates

After producing the report, run the auto-write phase:

**Rate-limit gate (apply BEFORE any writes):**
- 0 candidates → skip phase entirely. No writes, no agent spawn. Report stands as-is.
- 1–3 candidates → proceed to per-candidate librarian spawn (default path).
- > 3 candidates → STOP. Do NOT auto-write. Surface this exact message to the user:
  > **Over-accretion check:** [N] candidates flagged this session — exceeds the 3-per-session soft cap. Auto-write paused. Review the candidates above and reply with the indices you want filed (e.g., "file 1, 3"), or "all" to override, or "none" to skip.
  Wait for user input. Only file the indices they specify.

**Per-candidate spawn (1–3 candidates path):**

For each candidate, use the Agent tool to spawn `knowledge-librarian` with a self-contained prompt. The librarian will run its own novelty / grounding / taxonomy gates and either file or reject. Do NOT pre-judge novelty yourself; let the librarian own that.

Prompt template for each spawn:

```
File the following accretion candidate to the wiki at ~/.claude/wiki/ (create it if it does not exist).
Follow your standard Filing Protocol — the agent definition has the
authoritative category-selection table and filename/index conventions.

Candidate metadata:
  title:           [one-line descriptive title]
  source_mode:     [direct | builder | critic | expert | debugger | ...]
  source_session:  [short slug describing this session]
  novelty_type:    [new_pattern | reusable_diagnostic | transferable_framework | ...]
  grounding_score: [0.0-1.0 — your estimate of how well-grounded this is]
  staleness_risk:  [stable | slow_decay | fast_decay]
  importance:      [1-5]
  tags:            [comma-separated controlled-vocabulary tags]

Candidate body:
  [Full content — what was learned, when it applies, when it does NOT apply,
   concrete grounding from the session that produced it. Make it self-contained
   so a future reader needs no session context.]

Run your standard protocol:
  1. Search existing wiki entries for overlap (read wiki/index.md if present;
     glob the categorical directories for related files).
  2. Apply the grounding gate (≥ 0.6 to auto-file).
  3. Validate taxonomy (Module 23).
  4. Write the entry. Update the index.
  5. Return a single-line confirmation: either
        "Filed: [path]"
     or
        "Rejected: [reason]"
```

Provide grounding_score honestly. Reuse-value-but-low-grounding candidates (< 0.6)
will be surfaced with a caveat by the librarian instead of auto-filed.

**After all spawns complete:**

Update the "Filed this session" line in the report retroactively with the actual
paths or rejection reasons returned by each librarian invocation. Surface each
librarian's confirmation line below the report.

## Constraints

- This command is **introspective-plus-accretion**, not engineering. Do not start
  new feature work, debug existing code, or modify project files outside the wiki.
- Do not call any KF mode agent (builder, critic, expert, etc.). Knowledge-librarian
  is the only agent invoked from this command.
- If the user follows up with "skip auto-write" or "report only", suppress Phase 2
  and produce only the reflection report.
- Wiki entry writes are reversible (git revert), but try to get them right first
  time — pass full grounding context to the librarian.
