#!/usr/bin/env python3
"""
KnowledgeForge Eval — Report generator.

Reads the latest (or specified) results JSON and prints:
  - Routing accuracy summary
  - Per-mode precision / recall / F1
  - Full confusion matrix
  - Mismatch detail list
  - Token overhead analysis
  - Reckoning quality breakdown
  - A/B win rates (if run with --ab)
  - Modes that should be killed (F1 < 0.5 with ≥3 test cases)
  - Markdown report saved to results/

Usage:
    python report.py                         # Report from latest run
    python report.py results/run_20260331_*.json  # Specific file
    python report.py --markdown              # Also write Markdown file
"""

from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box

RESULTS_DIR = Path(__file__).parent / "results"
console = Console()

MODES = [
    "none", "builder", "critic", "debugger", "strategist",
    "synthesizer", "expert", "calibrator", "coordinator", "navigator",
]


# ── Load results ─────────────────────────────────────────────────────────────

def latest_results_file() -> Path:
    files = sorted(RESULTS_DIR.glob("run_*.json"))
    if not files:
        console.print("[red]No results files found in eval/results/. Run runner.py first.[/red]")
        sys.exit(1)
    return files[-1]


def load_results(path: Path) -> dict:
    return json.loads(path.read_text())


# ── Rich report ───────────────────────────────────────────────────────────────

def render_report(data: dict) -> None:
    metrics  = data["metrics"]
    results  = data["results"]
    run_at   = data.get("run_at", "unknown")
    model    = data.get("model", "unknown")
    ab_mode  = data.get("ab", False)

    console.print()
    console.rule("[bold cyan]KnowledgeForge Routing Eval Report[/bold cyan]")
    console.print(f"  Run:    [dim]{run_at}[/dim]")
    console.print(f"  Model:  [bold]{model}[/bold]")
    console.print(f"  Cases:  [bold]{metrics['total']}[/bold]")
    console.print()

    # ── Overall accuracy ──
    acc    = metrics["accuracy"]
    colour = "green" if acc >= 0.85 else "yellow" if acc >= 0.70 else "red"
    console.print(
        Panel(
            f"[{colour}]{acc:.1%}[/{colour}]  "
            f"({metrics['correct']}/{metrics['total']} correct)",
            title="Routing Accuracy",
            expand=False,
        )
    )
    console.print()

    # ── Per-mode table ──
    pm_table = Table(
        title="Per-Mode Performance",
        box=box.SIMPLE_HEAD,
        show_lines=False,
    )
    pm_table.add_column("Mode",      style="cyan",  no_wrap=True, min_width=12)
    pm_table.add_column("Precision", justify="right", min_width=9)
    pm_table.add_column("Recall",    justify="right", min_width=7)
    pm_table.add_column("F1",        justify="right", min_width=5)
    pm_table.add_column("Notes",     style="dim")

    for mode in MODES:
        stats = metrics["per_mode"].get(mode, {})
        if not stats:
            continue
        prec   = stats.get("precision", 0.0)
        rec    = stats.get("recall",    0.0)
        f1_val = stats.get("f1",        0.0)
        # Skip modes with no test cases (all zeros but also zero TP+FP+FN)
        if prec == 0.0 and rec == 0.0 and f1_val == 0.0:
            note = "no cases"
            pm_table.add_row(mode, "—", "—", "—", note)
            continue
        f1_colour = "green" if f1_val >= 0.85 else "yellow" if f1_val >= 0.60 else "red"
        kill_flag = " ⚠ consider killing" if f1_val < 0.50 else ""
        pm_table.add_row(
            mode,
            f"{prec:.2f}",
            f"{rec:.2f}",
            f"[{f1_colour}]{f1_val:.2f}[/{f1_colour}]",
            kill_flag,
        )
    console.print(pm_table)
    console.print()

    # ── Confusion matrix ──
    confusion = metrics.get("confusion", {})
    active_modes = [
        m for m in MODES
        if any(confusion.get(m, {}).get(p, 0) > 0 for p in MODES)
        or any(confusion.get(a, {}).get(m, 0) > 0 for a in MODES)
    ]
    if active_modes and len(active_modes) > 1:
        cm_table = Table(
            title="Confusion Matrix  (rows=actual, cols=predicted)",
            box=box.SIMPLE,
            show_lines=True,
        )
        cm_table.add_column("actual \\ pred", style="cyan", no_wrap=True)
        for m in active_modes:
            cm_table.add_column(m[:8], justify="center", min_width=6)

        for actual in active_modes:
            row_vals = []
            for pred in active_modes:
                count = confusion.get(actual, {}).get(pred, 0)
                if actual == pred:
                    cell = f"[green]{count}[/green]" if count > 0 else "[dim]0[/dim]"
                elif count > 0:
                    cell = f"[red]{count}[/red]"
                else:
                    cell = "[dim]·[/dim]"
                row_vals.append(cell)
            cm_table.add_row(actual, *row_vals)
        console.print(cm_table)
        console.print()

    # ── Misrouted cases ──
    misrouted = [r for r in results if not r.get("routing_correct", True)]
    if misrouted:
        console.print(f"[yellow]Misrouted cases ({len(misrouted)}):[/yellow]")
        for r in misrouted:
            inp = r["input"][:65].replace("\n", " ") + ("…" if len(r["input"]) > 65 else "")
            console.print(
                f"  [dim]{r['id']:<15}[/dim]"
                f"  expected=[cyan]{r['expected_mode']:<12}[/cyan]"
                f"  got=[red]{r['detected_mode']:<12}[/red]"
                f"  [dim]{inp}[/dim]"
            )
        console.print()
    else:
        console.print("[green]  All cases routed correctly.[/green]\n")

    # ── Chain accuracy ──
    chain_acc = metrics.get("chain_accuracy")
    if chain_acc is not None:
        colour = "green" if chain_acc >= 0.85 else "yellow" if chain_acc >= 0.60 else "red"
        console.print(f"Chain accuracy:  [{colour}]{chain_acc:.1%}[/{colour}]")
        chain_results = [r for r in results if "chain_correct" in r]
        for r in chain_results:
            status = "[green]✓[/green]" if r.get("chain_correct") else "[red]✗[/red]"
            console.print(
                f"  {status}  {r['id']:<15}  "
                f"expected={r.get('expected_chain')}  "
                f"got={r.get('detected_chain', [])}"
            )
        console.print()

    # ── Token overhead ──
    tok = metrics.get("token_overhead", {})
    if tok.get("avg_kf") is not None:
        overhead = tok.get("overhead", 0)
        sign     = "+" if overhead >= 0 else ""
        pct      = (overhead / tok["avg_vanilla"] * 100) if tok.get("avg_vanilla") else 0
        console.print(
            f"Token overhead:  "
            f"KF avg={tok['avg_kf']}  "
            f"vanilla avg={tok['avg_vanilla']}  "
            f"delta=[yellow]{sign}{overhead} ({sign}{pct:.1f}%)[/yellow]"
        )
        console.print()

    # ── Reckoning quality ──
    rq = metrics.get("reckoning_quality")
    if rq:
        console.print("Reckoning quality (avg 1–5):")
        console.print(
            f"  accuracy={rq.get('accuracy','?')}  "
            f"conciseness={rq.get('conciseness','?')}  "
            f"no_ceremony={rq.get('no_ceremony','?')}"
        )
        console.print()

    # ── A/B win rates ──
    ab = metrics.get("ab_win_rate")
    if ab:
        console.print("A/B win rates:")
        kf_w      = ab.get("kf", 0)
        vanilla_w = ab.get("vanilla", 0)
        tie_w     = ab.get("tie", 0)
        winner_label = (
            "[green]KF wins[/green]"   if kf_w > vanilla_w
            else "[yellow]Tie[/yellow]" if kf_w == vanilla_w
            else "[red]Vanilla wins[/red]"
        )
        console.print(
            f"  KF={kf_w:.0%}  vanilla={vanilla_w:.0%}  tie={tie_w:.0%}  → {winner_label}"
        )
        console.print()

    # ── Kill candidates ──
    kill_candidates = [
        mode for mode in MODES
        if metrics["per_mode"].get(mode, {}).get("f1", 1.0) < 0.50
        and metrics["per_mode"].get(mode, {}).get("f1", 1.0) > 0.0  # skip zero-case modes
    ]
    if kill_candidates:
        console.print("[red]Kill candidates (F1 < 0.50):[/red]")
        for m in kill_candidates:
            stats = metrics["per_mode"][m]
            console.print(
                f"  [red]{m}[/red]  "
                f"F1={stats['f1']:.2f}  "
                f"precision={stats['precision']:.2f}  "
                f"recall={stats['recall']:.2f}"
            )
        console.print(
            "\n  [dim]These modes don't measurably improve routing over vanilla Claude.[/dim]\n"
            "  [dim]Tighten trigger patterns or remove from routing table.[/dim]"
        )
        console.print()

    console.rule()


# ── Markdown report ────────────────────────────────────────────────────────────

def render_markdown(data: dict, out_path: Path) -> None:
    metrics  = data["metrics"]
    results  = data["results"]
    run_at   = data.get("run_at", "unknown")
    model    = data.get("model", "unknown")

    lines = [
        f"# KnowledgeForge Routing Eval Report",
        f"",
        f"**Run:** {run_at}  ",
        f"**Model:** {model}  ",
        f"**Total cases:** {metrics['total']}  ",
        f"",
        f"## Routing Accuracy",
        f"",
        f"**{metrics['accuracy']:.1%}** ({metrics['correct']}/{metrics['total']})",
        f"",
        f"## Per-Mode Performance",
        f"",
        f"| Mode | Precision | Recall | F1 |",
        f"|------|-----------|--------|----|",
    ]
    for mode in MODES:
        stats = metrics["per_mode"].get(mode, {})
        if not stats or (stats["precision"] == 0 and stats["recall"] == 0 and stats["f1"] == 0):
            lines.append(f"| {mode} | — | — | — |")
        else:
            flag = " ⚠" if stats["f1"] < 0.50 else ""
            lines.append(
                f"| {mode} | {stats['precision']:.2f} | {stats['recall']:.2f} | {stats['f1']:.2f}{flag} |"
            )

    lines += ["", "## Misrouted Cases", ""]
    misrouted = [r for r in results if not r.get("routing_correct", True)]
    if misrouted:
        lines.append("| ID | Expected | Got | Input |")
        lines.append("|----|----------|-----|-------|")
        for r in misrouted:
            inp = r["input"][:60].replace("\n", " ").replace("|", "\\|")
            lines.append(f"| {r['id']} | {r['expected_mode']} | {r['detected_mode']} | {inp}… |")
    else:
        lines.append("_All cases routed correctly._")

    chain_acc = metrics.get("chain_accuracy")
    if chain_acc is not None:
        lines += ["", f"## Chain Accuracy", "", f"**{chain_acc:.1%}**", ""]

    tok = metrics.get("token_overhead", {})
    if tok.get("avg_kf") is not None:
        overhead = tok.get("overhead", 0)
        pct = (overhead / tok["avg_vanilla"] * 100) if tok.get("avg_vanilla") else 0
        sign = "+" if overhead >= 0 else ""
        lines += [
            "", "## Token Overhead", "",
            f"| | Avg tokens |",
            f"|---|---|",
            f"| KF | {tok['avg_kf']} |",
            f"| Vanilla | {tok['avg_vanilla']} |",
            f"| Delta | {sign}{overhead} ({sign}{pct:.1f}%) |",
            "",
        ]

    rq = metrics.get("reckoning_quality")
    if rq:
        lines += [
            "## Reckoning Quality (avg 1–5)", "",
            f"| Axis | Score |",
            f"|------|-------|",
            f"| Accuracy | {rq.get('accuracy', '?')} |",
            f"| Conciseness | {rq.get('conciseness', '?')} |",
            f"| No ceremony | {rq.get('no_ceremony', '?')} |",
            "",
        ]

    ab = metrics.get("ab_win_rate")
    if ab:
        lines += [
            "## A/B Win Rates", "",
            f"KF: {ab.get('kf',0):.0%}  Vanilla: {ab.get('vanilla',0):.0%}  Tie: {ab.get('tie',0):.0%}",
            "",
        ]

    kill_candidates = [
        m for m in MODES
        if 0 < metrics["per_mode"].get(m, {}).get("f1", 1.0) < 0.50
    ]
    if kill_candidates:
        lines += [
            "## Kill Candidates (F1 < 0.50)", "",
            "These modes don't improve routing over vanilla Claude. Tighten triggers or remove.", "",
        ]
        for m in kill_candidates:
            stats = metrics["per_mode"][m]
            lines.append(f"- **{m}**: F1={stats['f1']:.2f} precision={stats['precision']:.2f} recall={stats['recall']:.2f}")
        lines.append("")

    out_path.write_text("\n".join(lines))
    console.print(f"  Markdown report → [dim]{out_path}[/dim]")


# ── Main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    import argparse
    p = argparse.ArgumentParser(description="KF eval report generator")
    p.add_argument("results_file", nargs="?", help="Path to results JSON (default: latest)")
    p.add_argument("--markdown", action="store_true", help="Also write Markdown report")
    args = p.parse_args()

    results_path = Path(args.results_file) if args.results_file else latest_results_file()
    if not results_path.exists():
        console.print(f"[red]File not found: {results_path}[/red]")
        sys.exit(1)

    data = load_results(results_path)
    render_report(data)

    if args.markdown:
        md_path = results_path.with_suffix(".md")
        render_markdown(data, md_path)


if __name__ == "__main__":
    main()
