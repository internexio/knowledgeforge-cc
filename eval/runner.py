#!/usr/bin/env python3
"""
KnowledgeForge Eval Harness — Routing accuracy and quality A/B testing.

Usage:
    # Routing accuracy (default)
    python runner.py
    python runner.py --category critic
    python runner.py --no-cache
    python runner.py --dry-run

    # Quality A/B: KF vs raw Claude — is the token overhead worth it?
    python runner.py --dataset quality --ab
    python runner.py --dataset quality --ab --category review

    # Options
    python runner.py --model claude-sonnet-4-5   # model under test (default)
    python runner.py --judge-model claude-haiku-4-5  # cheaper model for judging
    python runner.py --list-categories           # show available categories

Outputs:
    eval/results/run_YYYYMMDD_HHMMSS.json  — full results
    Printed summary to terminal
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Optional

import yaml
from anthropic import Anthropic
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.table import Table
from rich import box

sys.path.insert(0, str(Path(__file__).parent))
from judge import detect_mode, detect_chain, score_reckoning, compare_ab, compare_quality

REPO_ROOT   = Path(__file__).parent.parent
AGENTS_DIR  = REPO_ROOT / ".claude" / "agents"
DATASET_DIR = Path(__file__).parent / "dataset"
RESULTS_DIR = Path(__file__).parent / "results"
CACHE_DIR   = RESULTS_DIR / "cache"

console = Console()


# ── Helpers ───────────────────────────────────────────────────────────────────

def load_agent_prompt(agent: str = "kf") -> str:
    path = AGENTS_DIR / f"{agent}.md"
    text = path.read_text()
    if text.startswith("---"):
        end = text.index("---", 3)
        text = text[end + 3:].strip()
    return text


def prompt_hash(text: str) -> str:
    return hashlib.md5(text.encode()).hexdigest()[:8]


def load_test_cases(dataset: str = "routing", category: Optional[str] = None) -> list[dict]:
    path = DATASET_DIR / f"{dataset}.yaml"
    if not path.exists():
        console.print(f"[red]Dataset not found: {path}[/red]")
        sys.exit(1)
    with open(path) as f:
        data = yaml.safe_load(f)
    cases = data["test_cases"]
    # Respect skip flag
    skipped = [c for c in cases if c.get("skip")]
    active  = [c for c in cases if not c.get("skip")]
    if skipped:
        console.print(
            f"  [dim]Skipping {len(skipped)} disputed case(s): "
            f"{', '.join(c['id'] for c in skipped)}[/dim]"
        )
    if category:
        active = [c for c in active if c.get("category") == category]
    return active


def call_claude(
    client: Anthropic,
    user_input: str,
    model: str,
    system: Optional[str] = None,
) -> dict:
    kwargs: dict = {
        "model": model,
        "max_tokens": 1024,
        "messages": [{"role": "user", "content": user_input}],
    }
    if system:
        kwargs["system"] = system
    t0   = time.time()
    resp = client.messages.create(**kwargs)
    return {
        "text":          resp.content[0].text,
        "input_tokens":  resp.usage.input_tokens,
        "output_tokens": resp.usage.output_tokens,
        "total_tokens":  resp.usage.input_tokens + resp.usage.output_tokens,
        "elapsed_ms":    int((time.time() - t0) * 1000),
    }


def cache_path(test_id: str, dataset: str, model: str, phash: str, ab: bool) -> Path:
    ab_tag = "_ab" if ab else ""
    return CACHE_DIR / f"{dataset}__{test_id}__{model}__{phash}{ab_tag}.json"


def load_cache(test_id: str, dataset: str, model: str, phash: str, ab: bool) -> Optional[dict]:
    p = cache_path(test_id, dataset, model, phash, ab)
    return json.loads(p.read_text()) if p.exists() else None


def save_cache(result: dict, test_id: str, dataset: str, model: str, phash: str, ab: bool) -> None:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_path(test_id, dataset, model, phash, ab).write_text(json.dumps(result, indent=2))


# ── Test execution ────────────────────────────────────────────────────────────

def run_routing_test(
    client: Anthropic,
    test: dict,
    kf_prompt: str,
    kf_prompt_hash: str,
    dataset: str,
    model: str,
    judge_model: str,
    ab: bool,
    no_cache: bool,
) -> dict:
    """Routing accuracy test: did KF route to the right mode?"""
    test_id    = test["id"]
    user_input = test["input"]

    if not no_cache:
        cached = load_cache(test_id, dataset, model, kf_prompt_hash, ab)
        if cached:
            cached["from_cache"] = True
            return cached

    result: dict = {
        "id":                     test_id,
        "input":                  user_input,
        "category":               test.get("category", "unknown"),
        "expected_mode":          test.get("expected_mode", "none"),
        "expected_decision_type": test.get("expected_decision_type"),
        "expected_chain":         test.get("expected_chain"),
        "from_cache":             False,
    }

    kf = call_claude(client, user_input, model, system=kf_prompt)
    result["kf"] = kf

    detected = detect_mode(client, user_input, kf["text"], judge_model)
    result["detected_mode"]   = detected
    result["routing_correct"] = detected == test.get("expected_mode", "none")

    if test.get("expected_chain"):
        result["detected_chain"] = detect_chain(kf["text"])
        result["chain_correct"]  = result["detected_chain"] == test["expected_chain"]

    if test.get("expected_mode") == "none":
        result["kf_quality"] = score_reckoning(
            client, user_input, kf["text"],
            test.get("expected_output_contains"), judge_model,
        )

    if ab:
        vanilla = call_claude(client, user_input, model, system=None)
        result["vanilla"] = vanilla
        result["ab"] = compare_ab(client, user_input, kf["text"], vanilla["text"], judge_model)
        if test.get("expected_mode") == "none":
            result["vanilla_quality"] = score_reckoning(
                client, user_input, vanilla["text"],
                test.get("expected_output_contains"), judge_model,
            )

    save_cache(result, test_id, dataset, model, kf_prompt_hash, ab)
    return result


def run_quality_test(
    client: Anthropic,
    test: dict,
    kf_prompt: str,
    kf_prompt_hash: str,
    dataset: str,
    model: str,
    judge_model: str,
    no_cache: bool,
) -> dict:
    """Quality A/B test: does KF produce better output than raw Claude?"""
    test_id    = test["id"]
    user_input = test["input"]

    if not no_cache:
        cached = load_cache(test_id, dataset, model, kf_prompt_hash, ab=True)
        if cached:
            cached["from_cache"] = True
            return cached

    result: dict = {
        "id":          test_id,
        "input":       user_input,
        "category":    test.get("category", "unknown"),
        "from_cache":  False,
    }

    # Both calls in parallel would be ideal; sequential here for simplicity
    kf      = call_claude(client, user_input, model, system=kf_prompt)
    vanilla = call_claude(client, user_input, model, system=None)
    result["kf"]      = kf
    result["vanilla"] = vanilla

    # Detect which mode KF activated (informational)
    result["detected_mode"] = detect_mode(client, user_input, kf["text"], judge_model)

    # Quality comparison using the case's specific criteria
    criteria = test.get("quality_criteria", [])
    result["ab"] = compare_quality(
        client, user_input, kf["text"], vanilla["text"], criteria, judge_model
    )

    # Token overhead
    result["token_overhead"] = kf["total_tokens"] - vanilla["total_tokens"]

    save_cache(result, test_id, dataset, model, kf_prompt_hash, ab=True)
    return result


# ── Metrics ───────────────────────────────────────────────────────────────────

def routing_metrics(results: list[dict]) -> dict:
    from collections import defaultdict
    modes = [
        "none", "builder", "critic", "debugger", "strategist",
        "synthesizer", "expert", "calibrator", "coordinator", "navigator",
    ]
    confusion = {m: {p: 0 for p in modes} for m in modes}
    tp = defaultdict(int); fp = defaultdict(int); fn = defaultdict(int)

    for r in results:
        actual    = r.get("expected_mode", "none")
        predicted = r.get("detected_mode", "none")
        if actual in confusion and predicted in confusion[actual]:
            confusion[actual][predicted] += 1
        if actual == predicted: tp[actual] += 1
        else: fp[predicted] += 1; fn[actual] += 1

    per_mode = {}
    for m in modes:
        p = tp[m] / (tp[m] + fp[m]) if (tp[m] + fp[m]) > 0 else 0.0
        r = tp[m] / (tp[m] + fn[m]) if (tp[m] + fn[m]) > 0 else 0.0
        per_mode[m] = {"precision": round(p,3), "recall": round(r,3),
                       "f1": round(2*p*r/(p+r),3) if (p+r)>0 else 0.0}

    total   = len(results)
    correct = sum(1 for r in results if r.get("routing_correct", False))

    chain_results = [r for r in results if "chain_correct" in r]
    chain_acc = (
        round(sum(1 for r in chain_results if r["chain_correct"]) / len(chain_results), 3)
        if chain_results else None
    )

    kf_tokens      = [r["kf"]["total_tokens"]     for r in results if "kf"      in r]
    vanilla_tokens = [r["vanilla"]["total_tokens"] for r in results if "vanilla" in r]
    avg_kf      = round(sum(kf_tokens)      / len(kf_tokens),      1) if kf_tokens      else None
    avg_vanilla = round(sum(vanilla_tokens) / len(vanilla_tokens), 1) if vanilla_tokens else None

    reck_quality = [r["kf_quality"] for r in results if "kf_quality" in r]
    avg_quality: dict = {}
    if reck_quality:
        for key in ("accuracy", "conciseness", "no_ceremony"):
            vals = [q[key] for q in reck_quality if key in q]
            avg_quality[key] = round(sum(vals)/len(vals), 2) if vals else None

    ab_results = [r["ab"] for r in results if "ab" in r]
    ab_wins    = {"kf": 0, "vanilla": 0, "tie": 0}
    for ab in ab_results:
        winner = ab.get("winner", "tie")
        if winner in ab_wins: ab_wins[winner] += 1
    ab_win_rate = (
        {k: round(v/len(ab_results),3) for k,v in ab_wins.items()} if ab_results else None
    )

    return {
        "total": total, "correct": correct,
        "accuracy": round(correct/total, 3) if total > 0 else 0.0,
        "per_mode": per_mode, "confusion": confusion,
        "chain_accuracy": chain_acc,
        "token_overhead": {"avg_kf": avg_kf, "avg_vanilla": avg_vanilla,
                           "overhead": round(avg_kf-avg_vanilla,1) if (avg_kf and avg_vanilla) else None},
        "reckoning_quality": avg_quality,
        "ab_win_rate": ab_win_rate,
    }


def quality_metrics(results: list[dict]) -> dict:
    """Metrics for quality A/B runs: win rates, quality delta, ROI by category."""
    from collections import defaultdict

    ab_wins = {"kf": 0, "vanilla": 0, "tie": 0}
    score_deltas: list[float] = []
    token_overheads: list[int] = []
    by_category: dict = defaultdict(lambda: {"kf":0,"vanilla":0,"tie":0,"deltas":[],"overhead":[]})

    for r in results:
        ab  = r.get("ab", {})
        cat = r.get("category", "unknown")
        winner = ab.get("winner", "tie")
        if winner in ab_wins:
            ab_wins[winner] += 1
            by_category[cat][winner] += 1

        try:
            sk = float(ab.get("score_kf", 3))
            sv = float(ab.get("score_vanilla", 3))
            delta = sk - sv
            score_deltas.append(delta)
            by_category[cat]["deltas"].append(delta)
        except (TypeError, ValueError):
            pass

        overhead = r.get("token_overhead")
        if overhead is not None:
            token_overheads.append(overhead)
            by_category[cat]["overhead"].append(overhead)

    total = len(results)
    avg_delta    = round(sum(score_deltas)/len(score_deltas), 3) if score_deltas else None
    avg_overhead = round(sum(token_overheads)/len(token_overheads), 1) if token_overheads else None

    # ROI: quality points gained per 100 extra tokens
    roi = round(avg_delta / avg_overhead * 100, 3) if (avg_delta and avg_overhead and avg_overhead != 0) else None

    # Per-category summary
    cat_summary = {}
    for cat, data in by_category.items():
        d = data["deltas"]
        o = data["overhead"]
        avg_d = round(sum(d)/len(d), 3) if d else None
        avg_o = round(sum(o)/len(o), 1) if o else None
        cat_roi = round(avg_d/avg_o*100, 3) if (avg_d and avg_o and avg_o != 0) else None
        cat_summary[cat] = {
            "wins": {"kf": data["kf"], "vanilla": data["vanilla"], "tie": data["tie"]},
            "avg_quality_delta": avg_d,
            "avg_token_overhead": avg_o,
            "roi_per_100_tokens": cat_roi,
        }

    ab_win_rate = {k: round(v/total,3) for k,v in ab_wins.items()} if total > 0 else {}

    return {
        "total": total,
        "ab_win_rate": ab_win_rate,
        "avg_quality_delta": avg_delta,
        "avg_token_overhead": avg_overhead,
        "roi_per_100_tokens": roi,
        "by_category": cat_summary,
    }


# ── Terminal summary ──────────────────────────────────────────────────────────

def print_routing_summary(metrics: dict, results: list[dict]) -> None:
    console.print()
    console.rule("[bold cyan]KnowledgeForge Eval Results — Routing[/bold cyan]")
    acc    = metrics["accuracy"]
    colour = "green" if acc >= 0.85 else "yellow" if acc >= 0.70 else "red"
    console.print(
        f"\n  Routing accuracy: [{colour}]{acc:.1%}[/{colour}]  "
        f"({metrics['correct']}/{metrics['total']} correct)"
    )
    if metrics.get("chain_accuracy") is not None:
        console.print(f"  Chain accuracy:   {metrics['chain_accuracy']:.1%}")

    table = Table(title="Per-Mode Precision / Recall / F1", box=box.SIMPLE_HEAD)
    table.add_column("Mode", style="cyan", no_wrap=True)
    table.add_column("Precision", justify="right")
    table.add_column("Recall", justify="right")
    table.add_column("F1", justify="right")
    for mode, stats in metrics["per_mode"].items():
        if stats["f1"] == 0.0 and stats["precision"] == 0.0 and stats["recall"] == 0.0:
            continue
        c = "green" if stats["f1"] >= 0.85 else "yellow" if stats["f1"] >= 0.60 else "red"
        table.add_row(mode, f"{stats['precision']:.2f}", f"{stats['recall']:.2f}",
                      f"[{c}]{stats['f1']:.2f}[/{c}]")
    console.print(table)

    misrouted = [r for r in results if not r.get("routing_correct", True)]
    if misrouted:
        console.print(f"\n[yellow]Misrouted ({len(misrouted)}):[/yellow]")
        for r in misrouted:
            inp = r["input"][:60].replace("\n"," ") + "…"
            console.print(
                f"  [dim]{r['id']:<15}[/dim]"
                f"  expected=[cyan]{r['expected_mode']:<12}[/cyan]"
                f"  got=[red]{r['detected_mode']:<12}[/red]"
                f"  [dim]{inp}[/dim]"
            )

    rq = metrics.get("reckoning_quality")
    if rq:
        console.print(
            f"\n  Reckoning quality (1–5):  "
            f"accuracy={rq.get('accuracy','?')}  "
            f"conciseness={rq.get('conciseness','?')}  "
            f"no_ceremony={rq.get('no_ceremony','?')}"
        )

    ab = metrics.get("ab_win_rate")
    if ab:
        console.print(
            f"\n  A/B win rate:  "
            f"KF={ab.get('kf',0):.0%}  vanilla={ab.get('vanilla',0):.0%}  "
            f"tie={ab.get('tie',0):.0%}"
        )
    console.print()


def print_quality_summary(metrics: dict, results: list[dict]) -> None:
    console.print()
    console.rule("[bold cyan]KnowledgeForge Eval Results — Quality A/B[/bold cyan]")

    ab  = metrics["ab_win_rate"]
    d   = metrics.get("avg_quality_delta", 0) or 0
    tok = metrics.get("avg_token_overhead", 0) or 0
    roi = metrics.get("roi_per_100_tokens")

    winner_str = (
        "[green]KF wins[/green]"   if ab.get("kf",0) > ab.get("vanilla",0)
        else "[red]Vanilla wins[/red]" if ab.get("vanilla",0) > ab.get("kf",0)
        else "[yellow]Tie[/yellow]"
    )
    console.print(
        f"\n  Overall winner: {winner_str}  "
        f"(KF {ab.get('kf',0):.0%} / vanilla {ab.get('vanilla',0):.0%} / tie {ab.get('tie',0):.0%})"
    )
    sign = "+" if d >= 0 else ""
    console.print(f"  Avg quality delta:   [{('green' if d>0 else 'red')}]{sign}{d:.2f}[/{'green' if d>0 else 'red'}] (KF − vanilla, scale 1–5)")
    console.print(f"  Avg token overhead:  [yellow]+{tok:.0f}[/yellow] tokens per call")
    if roi is not None:
        console.print(
            f"  ROI:                 "
            f"[{'green' if roi>0 else 'red'}]{roi:+.3f}[/{'green' if roi>0 else 'red'}] quality points per 100 extra tokens"
        )

    # Per-category breakdown
    console.print()
    cat_table = Table(title="By Category", box=box.SIMPLE_HEAD)
    cat_table.add_column("Category",   style="cyan", no_wrap=True)
    cat_table.add_column("KF wins",    justify="right")
    cat_table.add_column("Tie",        justify="right")
    cat_table.add_column("Van wins",   justify="right")
    cat_table.add_column("Δ quality",  justify="right")
    cat_table.add_column("+tokens",    justify="right")
    cat_table.add_column("ROI/100tok", justify="right")

    for cat, data in sorted(metrics["by_category"].items()):
        wins = data["wins"]
        d_   = data.get("avg_quality_delta")
        o_   = data.get("avg_token_overhead")
        r_   = data.get("roi_per_100_tokens")
        d_str = f"{d_:+.2f}" if d_ is not None else "—"
        o_str = f"+{o_:.0f}"  if o_ is not None else "—"
        r_str = f"{r_:+.3f}" if r_ is not None else "—"
        d_col = "green" if (d_ or 0) > 0 else "red" if (d_ or 0) < 0 else "dim"
        cat_table.add_row(
            cat,
            str(wins["kf"]), str(wins["tie"]), str(wins["vanilla"]),
            f"[{d_col}]{d_str}[/{d_col}]", o_str, r_str,
        )
    console.print(cat_table)

    # Highlight where KF hurts
    losing_cats = [
        cat for cat, data in metrics["by_category"].items()
        if (data.get("avg_quality_delta") or 0) < -0.2
    ]
    if losing_cats:
        console.print(f"\n  [red]KF degrades quality in:[/red] {', '.join(losing_cats)}")
        console.print("  [dim]Consider suppressing mode routing for these request types.[/dim]")

    console.print()


# ── Main ──────────────────────────────────────────────────────────────────────

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="KnowledgeForge eval harness",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    p.add_argument("--dataset",      default="routing",
                   choices=["routing", "quality"],
                   help="Dataset to use (default: routing)")
    p.add_argument("--ab",           action="store_true",
                   help="Run A/B comparison vs raw Claude (required for quality dataset)")
    p.add_argument("--category",     metavar="CAT",
                   help="Filter to one category")
    p.add_argument("--dry-run",      action="store_true",
                   help="Print test cases without calling API")
    p.add_argument("--no-cache",     action="store_true",
                   help="Ignore cached results and re-run")
    p.add_argument("--model",        default="claude-sonnet-4-5",
                   help="Model under test (default: claude-sonnet-4-5)")
    p.add_argument("--judge-model",  default="claude-haiku-4-5",
                   help="Model for judge calls (default: claude-haiku-4-5)")
    p.add_argument("--list-categories", action="store_true",
                   help="List available categories and exit")
    return p.parse_args()


def main() -> None:
    args    = parse_args()
    dataset = args.dataset
    ab      = args.ab or (dataset == "quality")  # quality always needs ab

    test_cases = load_test_cases(dataset, args.category)

    if args.list_categories:
        cats = sorted({c.get("category","?") for c in load_test_cases(dataset)})
        console.print(f"Categories in [cyan]{dataset}[/cyan]:", cats)
        return

    if args.dry_run:
        table = Table(title=f"{dataset} cases ({len(test_cases)})", show_lines=True)
        table.add_column("ID",        style="cyan",   no_wrap=True)
        table.add_column("Category",  style="yellow")
        table.add_column("Expected",  style="green")
        table.add_column("Input",     max_width=60)
        for tc in test_cases:
            inp = tc["input"][:60].replace("\n"," ") + ("…" if len(tc["input"])>60 else "")
            table.add_row(
                tc["id"], tc.get("category","?"),
                tc.get("expected_mode", "—"),
                inp,
            )
        console.print(table)
        return

    api_key = os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("CLAUDE_API_KEY")
    if not api_key:
        console.print("[red]Error: ANTHROPIC_API_KEY not set[/red]")
        sys.exit(1)
    client = Anthropic(api_key=api_key)

    kf_prompt      = load_agent_prompt("kf")
    kf_prompt_hash = prompt_hash(kf_prompt)

    console.print(f"\n[cyan]KnowledgeForge Eval Harness[/cyan]")
    console.print(f"  Dataset:     [bold]{dataset}[/bold]")
    console.print(f"  Model:       [bold]{args.model}[/bold]")
    console.print(f"  Judge:       [bold]{args.judge_model}[/bold]")
    console.print(f"  Test cases:  [bold]{len(test_cases)}[/bold]"
                  + (f"  (category: {args.category})" if args.category else ""))
    console.print(f"  A/B mode:    [bold]{'yes — KF vs raw Claude' if ab else 'no'}[/bold]")
    console.print(f"  Cache:       [bold]{'disabled' if args.no_cache else 'enabled'}[/bold]")
    console.print()

    results: list[dict] = []

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console,
        transient=True,
    ) as progress:
        task = progress.add_task("Running…", total=len(test_cases))

        for tc in test_cases:
            progress.update(task, description=f"[cyan]{tc['id']}[/cyan]")
            if dataset == "quality":
                result = run_quality_test(
                    client, tc, kf_prompt, kf_prompt_hash,
                    dataset, args.model, args.judge_model, args.no_cache,
                )
            else:
                result = run_routing_test(
                    client, tc, kf_prompt, kf_prompt_hash,
                    dataset, args.model, args.judge_model, ab, args.no_cache,
                )
            results.append(result)
            progress.advance(task)

    metrics = quality_metrics(results) if dataset == "quality" else routing_metrics(results)

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    ts       = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = RESULTS_DIR / f"run_{dataset}_{ts}.json"
    out_path.write_text(json.dumps({
        "run_at": datetime.now().isoformat(),
        "dataset": dataset, "model": args.model,
        "judge_model": args.judge_model, "ab": ab,
        "category": args.category,
        "metrics": metrics, "results": results,
    }, indent=2))
    console.print(f"  Results → [dim]{out_path}[/dim]")

    if dataset == "quality":
        print_quality_summary(metrics, results)
    else:
        print_routing_summary(metrics, results)


if __name__ == "__main__":
    main()
