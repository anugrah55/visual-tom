"""Independent re-analysis of the paper's Table 6 from the authors' saved responses (no model calls).

Reads the saved Stage 3 responses in bmrayan/perception-not-reasoning, re-grades every response with the
paper's own grader (evaluation/abstract2d/evaluate.py:answer_correct), and recomputes per-model and mean
accuracy for A, B_percept (Bp), D_mismatch, D_noise and D_shuffled, McNemar tests, and answer-bias checks.

  PERCEPTION_DATA_DIR=<dataset dir> PAPER_CODE=<repo dir> python scripts/reanalyze_saved.py --out results/reanalysis
"""
import argparse, ast, collections, json, math, os, sys
from pathlib import Path

DATA = Path(os.environ.get("PERCEPTION_DATA_DIR", "../hf-perception-not-reasoning"))
CODE = Path(os.environ.get("PAPER_CODE", "../perception-not-reasoning"))
sys.path.insert(0, str(CODE / "evaluation" / "abstract2d"))
import evaluate as paper  # noqa: E402  (the paper's module: grader and constants)
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "env"))
from vtom.grading import final_correct, strict_correct  # noqa: E402

PAPER_MODELS = ["gpt-4o-2024-11-20", "gemini-2.5-pro-preview", "claude-sonnet-4", "qwen-2.5-vl-72b-instruct",
                "llama-4-maverick", "gpt-4.1-mini", "ministral-8b-2512"]
CONDS = ["A", "B_percept", "D_mismatch", "D_noise", "D_shuffled", "B_full", "C"]


def load(path: Path):
    m = json.loads(path.read_text())
    if isinstance(m, dict) and "shards" in m:
        out = []
        for s in m["shards"]:
            out.extend(json.loads((path.parent / s).read_text()))
        return out
    return m


def mcnemar(b, c):
    """Uncorrected McNemar chi-square (as in the paper) and its p-value (1 dof)."""
    if b + c == 0:
        return 0.0, 1.0
    chi2 = (b - c) ** 2 / (b + c)
    return chi2, math.erfc(math.sqrt(chi2 / 2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results/reanalysis")
    ap.add_argument("--mini-source", default="original", choices=["original", "smalltier"],
                    help="gpt-4.1-mini was run twice (original and smalltier); which run to use")
    ap.add_argument("--grader", default="paper", choices=["paper", "final", "final_excl_trunc", "strict"],
                    help="paper: the paper's substring grader; final: last answer word, cut-off responses count as "
                         "wrong; final_excl_trunc: same but cut-off responses (finish_reason=length) are left out; "
                         "strict: first answer word, hedges wrong")
    ap.add_argument("--models", nargs="*", default=PAPER_MODELS, help="models in the mean (default: the paper's 7)")
    args = ap.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    probes = {p["id"]: p for p in json.loads((DATA / "probes.json").read_text())}
    for p in probes.values():  # stringified lists/dicts in the release
        for k in ("expected_aliases", "actual_aliases"):
            if isinstance(p.get(k), str) and p[k].startswith("["):
                p[k] = ast.literal_eval(p[k])

    recs = []
    base = DATA / "results/reference/abstract"
    for sub in ("original", "smalltier"):
        for ph in ("v5_phase1_results.json", "v5_phase2_results.json"):
            f = base / sub / ph
            if not f.exists():
                f = base / sub / (ph + ".gz")
            for r in load(f):
                if str(r.get("stage")) == "3":
                    r["_source"] = sub
                    recs.append(r)

    # one record per (model, probe, condition); smalltier duplicates gpt-4.1-mini from original
    by = {}
    dup = collections.Counter()
    for r in recs:
        k = (r["model"], r["probe_id"], r["condition"])
        if k in by:
            dup[(r["model"], r["_source"])] += 1
            if r["_source"] != args.mini_source:
                continue
        by[k] = r
    models = [m for m in args.models if any(k[0] == m for k in by)]
    by = {k: v for k, v in by.items() if k[0] in models}

    # re-grade with the paper's grader; count disagreements with the stored label
    regrade_diff = collections.Counter(); errors = collections.Counter()
    for (m, pid, c), r in by.items():
        resp = str(r["response"])
        if resp.startswith("ERROR"):
            errors[(m, c)] += 1
        ok = paper.answer_correct(probes[pid], resp)
        if ok != (str(r["correct"]) == "True"):
            regrade_diff[(m, c)] += 1
        r["_trunc"] = "'finish_reason': 'length'" in str(r.get("raw_api", ""))
        if args.grader == "strict":
            ok = strict_correct(probes[pid], resp)
        elif args.grader.startswith("final"):
            ok = (not r["_trunc"]) and final_correct(probes[pid], resp)
        r["_ok"] = ok
    if args.grader == "final_excl_trunc":
        # keep a (model, probe) only if none of A, Bp, D_* was cut off, so every condition is scored on the same pairs
        keep = {(m, pid) for (m, pid, c) in by
                if all(not by.get((m, pid, cc), {"_trunc": True})["_trunc"] for cc in CONDS[:5])}
        by = {k: r for k, r in by.items() if (k[0], k[1]) in keep}

    acc = {}
    for m in models:
        for c in CONDS:
            rs = [r for (mm, _, cc), r in by.items() if mm == m and cc == c]
            if rs:
                acc[(m, c)] = (sum(r["_ok"] for r in rs), len(rs))

    lines = ["# Table 6 re-analysis from the authors' saved responses", "", f"gpt-4.1-mini run used: {args.mini_source}; grader: {args.grader}", ""]
    trunc = collections.Counter((k[0], k[2]) for k, r in by.items() if r["_trunc"])
    lines.append("Responses cut off at max_tokens=200 (finish_reason=length): " + json.dumps({f"{a}|{b}": n for (a, b), n in sorted(trunc.items())}))
    lines.append("Duplicate records (model, source) skipped/overridden: " + json.dumps({f"{a}|{b}": n for (a, b), n in dup.items()}))
    lines.append("Responses that are API errors: " + json.dumps({f"{a}|{b}": n for (a, b), n in errors.items() if n}))
    lines.append("Stored label != paper grader re-grade: " + json.dumps({f"{a}|{b}": n for (a, b), n in regrade_diff.items() if n}))
    lines.append("")
    lines.append("| Model | " + " | ".join(CONDS) + " |")
    lines.append("|---" * (len(CONDS) + 1) + "|")
    for m in models:
        cells = []
        for c in CONDS:
            if (m, c) in acc:
                k, n = acc[(m, c)]; cells.append(f"{100*k/n:.1f}")
            else:
                cells.append("-")
        lines.append(f"| {m} | " + " | ".join(cells) + " |")
    means = {}
    for c in CONDS:
        v = [100 * acc[(m, c)][0] / acc[(m, c)][1] for m in models if (m, c) in acc]
        means[c] = sum(v) / len(v) if v else float("nan")
    lines.append(f"| **mean ({len(models)} models)** | " + " | ".join(f"{means[c]:.1f}" for c in CONDS) + " |")

    # paired McNemar vs A, pooled over models
    lines += ["", "## Paired McNemar vs A (pooled over models x probes)", "", "| Condition | n pairs | A wrong->right | A right->wrong | chi2 | p |", "|---|---|---|---|---|---|"]
    for c in CONDS[1:]:
        b = cc_ = n = 0
        for (m, pid, cond), r in by.items():
            if cond != c: continue
            a = by.get((m, pid, "A"))
            if not a: continue
            n += 1
            if (not a["_ok"]) and r["_ok"]: b += 1
            if a["_ok"] and not r["_ok"]: cc_ += 1
        chi2, p = mcnemar(b, cc_)
        lines.append(f"| {c} | {n} | {b} | {cc_} | {chi2:.1f} | {p:.2g} |")

    # answer-bias checks: majority-answer baseline per template, and yes-rate per condition
    lines += ["", "## Answer-bias checks", ""]
    tmpl = collections.defaultdict(list)
    for p in probes.values():
        if str(p["stage"]) == "3":
            tmpl[p["template"]].append(p)
    maj_correct = 0; total = 0
    lines.append("| Template | answer kind | expected answers (count) | majority baseline |")
    lines.append("|---|---|---|---|")
    for t, ps in sorted(tmpl.items()):
        cnt = collections.Counter(str(p["expected"]) for p in ps)
        top = cnt.most_common(1)[0][1]
        maj_correct += top; total += len(ps)
        lines.append(f"| {t} | {ps[0]['answer_kind']} | {dict(cnt)} | {100*top/len(ps):.0f}% |")
    lines.append(f"\nAlways answering each template's most common answer scores **{100*maj_correct/total:.1f}%** on the 500 Stage 3 probes.")

    lines += ["", "Share of yes/no responses that start with 'yes', per condition (mean over models):", ""]
    for c in CONDS:
        ys = []
        for (m, pid, cond), r in by.items():
            if cond == c and probes[pid]["answer_kind"] == "yes_no":
                ys.append(paper.normalize_text(str(r["response"])).startswith("yes"))
        if ys:
            lines.append(f"- {c}: {100*sum(ys)/len(ys):.1f}% yes (n={len(ys)})")

    lines += ["", "## Per template (mean over models)", "", "| Template | constant expected answer | A | Bp | D_mismatch | C |", "|---|---|---|---|---|---|"]
    lines += ["| " + " | ".join(r) + " |" for r in per_template(by, probes, models)]
    lines += ["", "## Gains with template-clustered 95% CIs (bootstrap over the 10 Stage 3 templates)", "",
              "| Contrast | gain (pp) | 95% CI | per-template gains |", "|---|---|---|---|"]
    for cond, ref in [("B_percept", "A"), ("D_mismatch", "A"), ("D_noise", "A"), ("D_shuffled", "A"),
                      ("B_percept", "D_mismatch"), ("B_percept", "D_noise"), ("B_percept", "D_shuffled")]:
        pt, lo, hi, per = cluster_bootstrap(by, probes, models, cond, ref)
        lines.append(f"| {cond} - {ref} | {pt:+.1f} | [{lo:+.1f}, {hi:+.1f}] | {json.dumps(per)} |")
    (out / "table6_reanalysis.md").write_text("\n".join(lines) + "\n")
    json.dump({f"{m}|{c}": v for (m, c), v in acc.items()}, open(out / "table6_counts.json", "w"), indent=1)
    print("\n".join(lines))


def per_template(by, probes, models, conds=("A", "B_percept", "D_mismatch", "C")):
    """Mean-over-models accuracy per Stage 3 template and condition."""
    rows = []
    tmpls = sorted({p["template"] for p in probes.values() if str(p["stage"]) == "3"})
    for t in tmpls:
        row = [t, str(probes[next(pid for pid in probes if probes[pid]["template"] == t)]["expected"])]
        for c in conds:
            v = [r["_ok"] for (m, pid, cc), r in by.items() if cc == c and probes[pid]["template"] == t]
            row.append(f"{100*sum(v)/len(v):.1f}" if v else "-")
        rows.append(row)
    return rows


def cluster_bootstrap(by, probes, models, cond, ref="A", n_boot=10_000, seed=0):
    """Gain of `cond` over `ref` (7-model mean), with a 95% CI from resampling the 10 templates.

    The 50 variants of a template share scene, question and answer (only colours differ), so they are not
    independent: a model's answer usually flips for the whole template at once. Resampling templates gives an
    honest interval; the per-probe McNemar test in the paper treats 3,500 pairs as independent.
    """
    import random
    tmpls = sorted({probes[pid]["template"] for (_, pid, _) in by if str(probes[pid]["stage"]) == "3"})
    per_t = {}
    for t in tmpls:
        diffs = []
        for m in models:
            a = [r["_ok"] for (mm, pid, c), r in by.items() if mm == m and c == ref and probes[pid]["template"] == t]
            b = [r["_ok"] for (mm, pid, c), r in by.items() if mm == m and c == cond and probes[pid]["template"] == t]
            if a and b:
                diffs.append(sum(b) / len(b) - sum(a) / len(a))
        per_t[t] = sum(diffs) / len(diffs)
    point = 100 * sum(per_t.values()) / len(per_t)
    rng = random.Random(seed); vals = list(per_t.values()); boots = []
    for _ in range(n_boot):
        s = [rng.choice(vals) for _ in vals]; boots.append(100 * sum(s) / len(s))
    boots.sort()
    return point, boots[int(0.025 * n_boot)], boots[int(0.975 * n_boot)], {k: round(100 * v, 1) for k, v in per_t.items()}


if __name__ == "__main__":
    main()

