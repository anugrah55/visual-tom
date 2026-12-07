"""Summarize the self-hosted re-run: paper's 500 probes (vs Table S9) and the balanced controls.

  python scripts/summarize_rerun.py --runs runs --out results/rerun
expects runs/<model>/original.jsonl and runs/<model>/balanced.jsonl (from scripts/run_eval.py) and the probe files
(paper probes.json and data/balanced/probes.json) for strict re-grading.
"""
import argparse, ast, collections, json, math, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "env"))
from vtom.grading import parse_answer, strict_correct  # noqa: E402

PAPER_S9 = {  # Table S9 / Table 3 (paper), per model: A, Bp, D_mismatch, D_noise, D_shuffled
    "ministral": {"A": 53.6, "B_percept": 88.4, "D_mismatch": 71.0, "D_noise": 79.6, "D_shuffled": 86.6},
    "qwen72": {"A": 79.2, "B_percept": 90.0, "D_mismatch": 83.0, "D_noise": 87.6, "D_shuffled": 87.2},
}
NAMES = {"ministral": "Ministral-3-8B (paper: ministral-8b-2512)", "qwen72": "Qwen2.5-VL-72B (AWQ here; paper: bf16 API)",
         "qwen3b": "Qwen2.5-VL-3B (not in the paper)"}
CONDS = ["A", "B_percept", "D_mismatch", "D_noise", "D_shuffled"]


def se(p, n):
    return 100 * math.sqrt(p * (1 - p) / n) if n else float("nan")


def mcnemar(b, c):
    if b + c == 0:
        return 1.0
    chi2 = (b - c) ** 2 / (b + c)
    return math.erfc(math.sqrt(chi2 / 2))


def load_probes(path):
    ps = {}
    for p in json.loads(Path(path).read_text()):
        for k in ("expected_aliases", "actual_aliases"):
            if isinstance(p.get(k), str) and p[k].startswith("["):
                p[k] = ast.literal_eval(p[k])
        ps[p["id"]] = p
    return ps


def load_runs(path):
    recs = {}
    if not Path(path).exists():
        return recs
    for line in Path(path).read_text().splitlines():
        r = json.loads(line)
        if str(r["response"]).startswith("ERROR"):
            continue
        recs[(r["probe_id"], r["condition"])] = r
    return recs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="runs")
    ap.add_argument("--paper-probes", default=str(Path.home() / "code/hf-perception-not-reasoning/probes.json"))
    ap.add_argument("--balanced-probes", default="data/balanced/probes.json")
    ap.add_argument("--out", default="results/rerun")
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    pp, bp = load_probes(a.paper_probes), load_probes(a.balanced_probes)
    L = ["# Self-hosted re-run", ""]
    summary = {}
    for m in sorted(p.name for p in Path(a.runs).iterdir() if p.is_dir()):
        orig = load_runs(Path(a.runs) / m / "original.jsonl")
        bal = load_runs(Path(a.runs) / m / "balanced.jsonl")
        bal.update(load_runs(Path(a.runs) / m / "balanced_text.jsonl"))  # C and B_full, if run
        if not orig and not bal:
            continue
        L += [f"## {NAMES.get(m, m)}", ""]
        # --- original 500 probes
        L += ["Paper's 500 Stage 3 probes. Paper grader (strict grader in brackets). ± is one binomial SE.", "",
              "| Condition | n | ours | [strict] | paper | gain over A (ours) | paired McNemar vs A |", "|---|---|---|---|---|---|---|"]
        acc = {}
        for c in CONDS:
            rs = {pid: r for (pid, cc), r in orig.items() if cc == c and str(pp[pid]["stage"]) == "3"}
            if not rs:
                continue
            n = len(rs); k = sum(r["correct"] for r in rs.values())
            ks = sum(strict_correct(pp[pid], r["response"]) for pid, r in rs.items())
            acc[c] = (k / n, rs)
            gain = p = ""
            if c != "A" and "A" in acc:
                A = acc["A"][1]
                b = sum(1 for pid, r in rs.items() if pid in A and not A[pid]["correct"] and r["correct"])
                cc_ = sum(1 for pid, r in rs.items() if pid in A and A[pid]["correct"] and not r["correct"])
                gain = f"{100*(k/n - acc['A'][0]):+.1f}"; p = f"b={b}, c={cc_}, p={mcnemar(b, cc_):.2g}"
            L.append(f"| {c} | {n} | {100*k/n:.1f} ± {se(k/n, n):.1f} | [{100*ks/n:.1f}] | "
                     f"{PAPER_S9.get(m, {}).get(c, '-')} | {gain} | {p} |")
        summary[m] = {c: round(100 * v[0], 1) for c, v in acc.items()}
        if "A" in acc and "B_percept" in acc:
            g = acc["B_percept"][0] - acc["A"][0]
            shares = {c: (acc[c][0] - acc["A"][0]) / g for c in ("D_mismatch", "D_noise", "D_shuffled") if c in acc and g > 0}
            if shares:
                L.append("")
                L.append("Share of the Bp gain recovered by each corrupted scaffold: " +
                         ", ".join(f"{c} {100*s:.0f}%" for c, s in shares.items()))
        # --- balanced controls
        if bal:
            BC = [c for c in ("A", "B_percept", "B_full", "C") if any(cc == c for (_, cc) in bal)]
            L += ["", "Balanced controls (same seeds; strict grader). FB = false belief (the paper's design), "
                  "TB = true belief (protagonist watches the move); orig / mirror = left/right flipped. "
                  "C = text narration only (no image); B_full = scaffold plus explicit visibility statements.", "",
                  "| Template | cell | n | " + " | ".join(BC) + " |", "|---" * (len(BC) + 3) + "|"]
            cells = collections.defaultdict(lambda: collections.defaultdict(list))
            for (pid, c), r in bal.items():
                p = bp[pid]
                cell = ("TB" if p["belief"] == "true" else "FB") + "/" + ("mirror" if p["mirrored"] else "orig")
                cells[(p["template"], cell)][c].append(strict_correct(p, r["response"]))
            agg = collections.defaultdict(lambda: collections.defaultdict(list))
            pct = lambda v: f"{100*sum(v)/len(v):.0f}" if v else "-"  # noqa: E731
            for (t_, cell), d in sorted(cells.items()):
                L.append(f"| {t_} | {cell} | {len(d['A'])} | " + " | ".join(pct(d[c]) for c in BC) + " |")
                if t_ != "sally_anne_reality":
                    for c in BC:
                        agg[cell][c] += d[c]
            L += ["", "Pooled over the five belief templates (± one binomial SE; templates are not independent, see REPRO.md):", "",
                  "| cell | n | " + " | ".join(BC) + " |", "|---" * (len(BC) + 2) + "|"]
            bal_acc = {}
            for cell, d in sorted(agg.items()):
                bal_acc[cell] = {c: sum(d[c]) / len(d[c]) for c in BC if d[c]}
                L.append(f"| {cell} | {len(d['A'])} | " + " | ".join(
                    f"{100*bal_acc[cell][c]:.1f} ± {se(bal_acc[cell][c], len(d[c])):.1f}" if c in bal_acc[cell] else "-" for c in BC) + " |")
            if bal_acc:
                means = {c: sum(v[c] for v in bal_acc.values() if c in v) / sum(1 for v in bal_acc.values() if c in v) for c in BC}
                L.append("| **balanced (mean of cells)** | | " + " | ".join(f"{100*means[c]:.1f}" for c in BC) + " |")
                summary[m]["balanced"] = {"mean": {c: round(100 * v, 1) for c, v in means.items()},
                                          "cells": {k: {c: round(100 * x, 1) for c, x in v.items()} for k, v in bal_acc.items()}}
            # answer bias under A on left/right templates
            ans = collections.Counter()
            for (pid, c), r in bal.items():
                if c == "A" and bp[pid]["answer_kind"] == "left_right":
                    ans[parse_answer("left_right", r["response"])] += 1
            L.append("")
            L.append("Condition A answers on left/right questions (balanced set): " + ", ".join(f"{k}: {v}" for k, v in ans.most_common()))
        L.append("")
    (out / "rerun_summary.md").write_text("\n".join(L) + "\n")
    (out / "rerun_summary.json").write_text(json.dumps(summary, indent=1))
    print("\n".join(L))


if __name__ == "__main__":
    main()
