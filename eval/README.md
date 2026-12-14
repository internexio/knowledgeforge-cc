# KnowledgeForge Eval Harness

Two things this measures:

1. **Routing accuracy** — does KF send each request to the right mode? (101 labeled cases)
2. **Quality A/B** — does KF produce better output than raw Claude, and is the token overhead worth it? (27 cases)

---

## Quick start

```bash
pip install -r requirements.txt

# Routing accuracy
python runner.py

# Quality A/B — KF vs raw Claude
python runner.py --dataset quality

# One category only
python runner.py --category debug

# Skip API calls, preview test cases
python runner.py --dry-run

# Report from last run, with Markdown file
python report.py --markdown
```

Requires `ANTHROPIC_API_KEY` in environment.

---

## Datasets

### `dataset/routing.yaml` — 101 cases

Tests whether KF routes each input to the correct mode. Each case has:

- `id` — unique identifier
- `input` — exact text sent to KF
- `expected_mode` — the correct routing target (`none` = direct answer)
- `expected_decision_type` — `reckoning | evaluative | predictive | novel`
- `expected_output_contains` — strings that must appear in a correct direct answer (reckonings only)
- `expected_chain` — for chain cases: ordered list of expected modes
- `category` — for filtering (`reckoning`, `critic`, `builder`, `debug`, `navigator`, `chain`, `edge`, `escape_hatch`)
- `skip` — set `true` to exclude from runs; add `dispute_reason` explaining why
- `notes` — context for non-obvious cases

**Categories:**

| Category | Cases | Tests |
|---|---|---|
| reckoning | 15 | Direct answers, no mode activation, correct content |
| critic | 6 | Review / validate / find gaps |
| builder | 5 | Create / implement / specify |
| debugger | 5 | Diagnose / why is this / not working |
| strategist | 6 | Trade-offs / prioritize / should I |
| synthesizer | 3 | Extract patterns / generalize |
| expert | 3 | High-stakes review / blast radius / deep security |
| calibrator | 3 | CLAUDE.md / .cursorrules / AI coder config |
| coordinator | 3 | Pipelines / multi-agent / orchestration |
| navigator | 5 | Genuinely ambiguous — multiple valid modes |
| chain | 3 | Multi-mode sequences (builder→critic, etc.) |
| edge | 7 | Borderline cases that stress routing boundaries |
| escape_hatch | 1 | `/raw` prefix — bypass KF entirely |
| linter | 5 | "Health check the knowledge base" / "lint the wiki" → Critic linter variant |
| accretion | 7 | Accretion trigger and non-trigger verification |
| signal_expansion | 12 | New synonym/trigger coverage added in 6.2.1 |
| collision | 6 | Collision resolution — same verb, different object/context |
| autochain | 3 | Auto-chain detection from natural-language compound requests |
| navigator_class | 3 | Genuinely ambiguous signals that must fire Navigator |

### `dataset/quality.yaml` — 27 cases

Tests whether KF produces *better output* than raw Claude. Each case has:

- `quality_criteria` — specific list of things a good answer must include
- `category` — `overhead | review | build | strategy | debug | explain`
- `skip` / `dispute_reason` — same as routing dataset

The judge scores both KF and vanilla responses against the criteria, then returns scores (1–5) and a winner. The ROI metric is quality delta per 100 extra tokens.

**Categories:**

| Category | Purpose |
|---|---|
| overhead | Control group — reckonings where KF adds cost but no quality |
| review | Critic-mode cases — structured analysis vs freeform |
| build | Builder-mode cases — PDIA spec vs ad-hoc implementation |
| strategy | Strategist cases — trade-off matrix vs gut-feel answer |
| debug | Debugger cases — systematic hypothesis vs guess list |
| explain | Second control — explanations where no mode should fire |

---

## How routing detection works

The runner sends each input to the KF orchestrator via the Anthropic API. Mode detection works in three steps:

1. **Line-start regex** — looks for `@mode` at the start of a line (explicit delegation). Most reliable signal.
2. **Opening 120 chars** — looks for `@mode` near the top of the response, filtered for future-tense context ("I'll route to @critic once you share" does NOT count).
3. **LLM judge fallback** — when regex finds nothing, a Haiku call classifies the mode from the full exchange.

This prevents false positives where KF mentions a proposed future route without actually delegating.

---

## Caching

Results are cached by `(test_id, dataset, model, prompt_hash)` in `results/cache/`. Re-running the same dataset with the same model and system prompt costs nothing after the first run.

Use `--no-cache` to force fresh API calls.

---

## Interpreting results

### Routing run

```
Routing accuracy: 90.8%  (71/77 correct)

Mode          Precision   Recall     F1
none               1.00     0.89   0.94
critic             0.86     1.00   0.92
...
```

- **Precision** — when KF routed to this mode, was it correct?
- **Recall** — when a case required this mode, did KF fire it?
- **F1** — harmonic mean. The number to watch. < 0.60 = consider tightening or killing the mode.

Misrouted cases are listed with input preview, expected mode, and detected mode.

### Quality A/B run

```
Overall winner: KF wins  (KF 56% / vanilla 8% / tie 36%)
Avg quality delta:   +0.64
Avg token overhead:  +1163 tokens per call
ROI:                 +0.055 quality points per 100 extra tokens

Category    KF wins  Tie  Van wins  Δ quality  +tokens  ROI/100tok
debug             3    0         0      +1.67    +1343       +0.124
build             4    0         0      +1.50    +1124       +0.134
...
explain           0    2         1      -0.33     +996       -0.033
```

- **Δ quality** — KF score minus vanilla score (1–5 scale). Positive = KF better.
- **+tokens** — average extra tokens per call due to KF system prompt.
- **ROI/100tok** — quality points gained per 100 extra tokens. Negative = KF is costing you quality.

Categories with negative ROI are where KF is doing more harm than good — consider suppressing mode routing for those request types.

---

## Adding your own cases

### Routing case

```yaml
- id: my_001
  input: "Your test input here"
  expected_mode: critic           # none | builder | critic | debugger | strategist |
                                  # synthesizer | expert | calibrator | coordinator | navigator
  expected_decision_type: evaluative  # reckoning | evaluative | predictive | novel
  category: critic
  notes: "Optional context"
```

### Quality case

```yaml
- id: my_q_001
  input: "Your test input here"
  category: review
  quality_criteria:
    - Identifies the main security vulnerability
    - Provides a specific fix, not just advice
    - Prioritizes findings by severity
```

### Disputing a case

```yaml
- id: existing_case
  ...
  skip: true
  dispute_reason: "Routing to expert is equally valid here — label is contested"
```

Skipped cases are printed at the start of each run and excluded from metrics.

---

## Benchmark history

| Date | Model | Routing accuracy | Quality winner | Δ quality |
|---|---|---|---|---|
| 2026-03-31 | claude-sonnet-4-5 | 92.3% (65 cases) | KF | +0.64 |

Run `python report.py --markdown` after each eval to generate a report file you can commit alongside the dataset.
