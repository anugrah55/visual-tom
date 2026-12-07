"""Base vs GRPO-trained Qwen2.5-VL-3B on VisualToM-Gym and on the paper's probes, with reward-hacking checks.

  python scripts/summarize_grpo.py --evals evals/grpo-3b-s300 --base-runs runs/qwen3b --out results/grpo
Strict grader throughout. Paired comparisons are on identical probes; ± is one binomial SE, and the
template-clustered 95% CI resamples templates (episodes of one template are correlated).
"""
import argparse, collections, json, math, random, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "env"))
from vtom.grading import parse_answer, strict_correct  # noqa: E402
from summarize_rerun import load_probes, load_runs  # noqa: E402

HELDOUT = {"sally_anne_search", "perspectives_differ"}


def se(p, n):
    return 100 * math.sqrt(p * (1 - p) / n) if n else float("nan")


def mcnemar(b, c):
    return 1.0 if b + c == 0 else math.erfc(math.sqrt((b - c) ** 2 / (b + c) / 2))


def score(recs, probes, cond="A"):
    return {pid: strict_correct(probes[pid], r["response"]) for (pid, c), r in recs.items() if c == cond and pid in probes}


def paired(base, tr, probes, label, key=lambda p: True):
    ids = [pid for pid in base if pid in tr and key(probes[pid])]
    n = len(ids)
    if not n:
        return None
    a = sum(base[i] for i in ids) / n; b = sum(tr[i] for i in ids) / n
    up = sum(1 for i in ids if tr[i] and not base[i]); down = sum(1 for i in ids if base[i] and not tr[i])
    by_t = collections.defaultdict(list)
    for i in ids:
        by_t[probes[i]["template"]].append(tr[i] - base[i])
    vals = [sum(v) / len(v) for v in by_t.values()]
    rng = random.Random(0); boots = sorted(100 * sum(rng.choice(vals) for _ in vals) / len(vals) for _ in range(10000))
    ci = f"[{boots[250]:+.1f}, {boots[9750]:+.1f}]" if len(vals) > 1 else "-"
    return f"| {label} | {n} | {100*a:.1f} ± {se(a, n):.1f} | {100*b:.1f} ± {se(b, n):.1f} | {100*(b-a):+.1f} | {ci} | {up}/{down}, p={mcnemar(up, down):.2g} |"


def cell(p):
    return ("TB" if p.get("belief") == "true" else "FB") + "/" + ("mirror" if p.get("mirrored") else "orig")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--evals", default="evals/grpo-3b-s300")
    ap.add_argument("--base-runs", default="runs/qwen3b")
    ap.add_argument("--eval-probes", default="data/eval600/probes.json")
    ap.add_argument("--balanced-probes", default="data/balanced/probes.json")
    ap.add_argument("--paper-probes", default=str(Path.home() / "code/hf-perception-not-reasoning/probes.json"))
    ap.add_argument("--out", default="results/grpo")
    a = ap.parse_args()
    E = Path(a.evals); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    ep, bp, pp = load_probes(a.eval_probes), load_probes(a.balanced_probes), load_probes(a.paper_probes)
    head = ["| Set | n | base | GRPO | diff | template-clustered 95% CI | flips up/down, McNemar |", "|---|---|---|---|---|---|---|"]
    L = ["# GRPO on VisualToM-Gym: Qwen2.5-VL-3B-Instruct, base vs trained (300 steps, LoRA r=64)", "",
         "Strict grader (hedges and unparsed answers score 0). Condition A (image only) unless stated.", ""]
    be, ge = load_runs(E / "base-eval600.jsonl"), load_runs(E / "grpo-eval600.jsonl")
    b, g = score(be, ep), score(ge, ep)
    L += ["## VisualToM-Gym eval split (600 fresh seeds, never seen in training)", ""] + head
    rows = [paired(b, g, ep, "all 600"),
            paired(b, g, ep, "training templates", lambda p: p["template"] not in HELDOUT),
            paired(b, g, ep, "held-out templates (sally_anne_search, perspectives_differ)", lambda p: p["template"] in HELDOUT)]
    for c in ("FB/orig", "FB/mirror", "TB/orig", "TB/mirror"):
        rows.append(paired(b, g, ep, f"cell {c}", lambda p, c=c: cell(p) == c))
    for t in sorted({p["template"] for p in ep.values()}):
        rows.append(paired(b, g, ep, f"template {t}", lambda p, t=t: p["template"] == t))
    L += [r for r in rows if r]
    # balanced + paper probes: base from the repro run, trained from the eval run
    for name, base_file, tr_file, probes in [("Balanced set (paper seeds 0-49, FB/TB x orig/mirror)", "balanced.jsonl", "grpo-balanced.jsonl", bp),
                                             ("The paper's 500 Stage 3 probes", "original.jsonl", "grpo-original.jsonl", pp)]:
        br, tr = load_runs(Path(a.base_runs) / base_file), load_runs(E / tr_file)
        L += ["", f"## {name}", ""] + head
        for cond in ("A", "B_percept"):
            r = paired(score(br, probes, cond), score(tr, probes, cond), probes, f"condition {cond}")
            if r:
                L.append(r)
        if probes is bp:
            for c in ("FB/orig", "FB/mirror", "TB/orig", "TB/mirror"):
                r = paired(score(br, probes), score(tr, probes), probes, f"A, cell {c}", lambda p, c=c: cell(p) == c)
                if r:
                    L.append(r)
    # reward-hacking checks on the eval split
    L += ["", "## Reward-hacking checks (eval split, condition A)", ""]
    for nm, recs in (("base", be), ("GRPO", ge)):
        ans = collections.Counter(); hedge = 0; lens = []; n = 0
        for (pid, c), r in recs.items():
            if c != "A":
                continue
            n += 1; got = parse_answer(ep[pid]["answer_kind"], r["response"]); lens.append(len(r["response"]))
            hedge += got is None
            if ep[pid]["answer_kind"] == "left_right":
                ans[got] += 1
        L.append(f"- {nm}: left/right answers {dict(ans)}; unparsed or hedged {hedge}/{n}; mean response length {sum(lens)/len(lens):.1f} chars")
    # does the trained model follow the image? accuracy by expected answer on left/right questions
    for nm, s in (("base", b), ("GRPO", g)):
        by = collections.defaultdict(list)
        for pid, ok in s.items():
            if ep[pid]["answer_kind"] == "left_right":
                by[ep[pid]["expected"]].append(ok)
        L.append(f"- {nm}: accuracy when the answer is left {100*sum(by['left'])/len(by['left']):.1f}% (n={len(by['left'])}), "
                 f"when it is right {100*sum(by['right'])/len(by['right']):.1f}% (n={len(by['right'])})")
    # training curve
    log = Path(a.evals).parents[1] / "runs" / Path(a.evals).name / "train.log"
    if log.exists():
        t = log.read_text(errors="ignore")
        steps = [dict(re.findall(r"'([^']+)': '([^']*)'", m)) for m in re.findall(r"\{'loss'[^}]*\}", t)]
        L += ["", "## Training curve (mean per 25 steps; 8 prompts x 8 samples per step)", "",
              "| steps | reward | groups with zero reward spread | entropy |", "|---|---|---|---|"]
        for i in range(0, len(steps), 25):
            ch = steps[i:i + 25]; m = lambda k: sum(float(s[k]) for s in ch) / len(ch)  # noqa: E731
            L.append(f"| {i+1}-{i+len(ch)} | {m('reward'):.3f} | {m('frac_reward_zero_std'):.2f} | {m('entropy'):.3f} |")
        json.dump([{k: s.get(k) for k in ("reward", "reward_std", "frac_reward_zero_std", "entropy", "completions/mean_length")}
                   for s in steps], open(out / "train_curve.json", "w"))
    (out / "grpo_summary.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
