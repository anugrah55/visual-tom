"""Collect the headline numbers into one machine-readable results.json.

Every number is read from a file under results/ (nothing typed by hand).
Run from the repo root:  python3 scripts/make_results_json.py
"""
import json
import re

CONDS = ["A", "B_percept", "D_mismatch", "D_noise", "D_shuffled", "B_full", "C"]


def table6_means(path):
    counts = json.load(open(path))
    models = sorted({k.split("|")[0] for k in counts})
    out = {}
    for c in CONDS:
        accs = [100 * counts[f"{m}|{c}"][0] / counts[f"{m}|{c}"][1] for m in models if f"{m}|{c}" in counts]
        out[c] = round(sum(accs) / len(accs), 1)
    return {"models": models, "mean_accuracy_pct": out}


def clustered_gains(path):
    rows = {}
    for line in open(path):
        m = re.match(r"\| (\S+ - \S+) \| ([+-][\d.]+) \| \[([+-][\d.]+), ([+-][\d.]+)\]", line)
        if m:
            rows[m.group(1)] = {"gain_pp": float(m.group(2)), "ci95": [float(m.group(3)), float(m.group(4))]}
    return rows


def grpo_rows(path):
    rows, section = {}, None
    pat = re.compile(r"\| (.+?) \| (\d+) \| ([\d.]+) ± [\d.]+ \| ([\d.]+) ± [\d.]+ \| ([+-][\d.]+) \| (\[.*?\]|-) \|")
    for line in open(path):
        if line.startswith("## "):
            section = line[3:].strip()
        m = pat.match(line)
        if m and section:
            ci = m.group(6)
            rows.setdefault(section, {})[m.group(1)] = {
                "n": int(m.group(2)), "base": float(m.group(3)), "grpo": float(m.group(4)),
                "diff_pp": float(m.group(5)),
                "clustered_ci95": [float(x) for x in ci.strip("[]").split(",")] if ci != "-" else None,
            }
    return rows


pg = table6_means("results/reanalysis-paper/table6_counts.json")["mean_accuracy_pct"]
fg = table6_means("results/reanalysis-final/table6_counts.json")["mean_accuracy_pct"]
rr = json.load(open("results/rerun/rerun_summary.json"))
PAPER_T6 = {"A": 73.9, "B_percept": 88.8}          # REPRO.md, the paper's Table 6
PAPER_S9 = {"A": 53.6, "B_percept": 88.4}          # scripts/summarize_rerun.py, the paper's Table S9 (Ministral)
gain = lambda d: round(d["B_percept"] - d["A"], 1)

res = {
    "claim_id": "2611.10694/table-6",
    "metric": "7-model mean accuracy gain, B_percept minus A (percentage points), from the paper's released logs and grader",
    "reported": gain(PAPER_T6),
    "measured": gain(pg),
    "tolerance": 0.5,
    "entrypoint": "run_all.sh",
    "hardware": "re-analysis: CPU (laptop); re-runs and GRPO: 1x A100-80GB",
    "runtime_min": None,
    "claims": [
        {"claim_id": "2611.10694/table-6/A", "reported": PAPER_T6["A"], "measured": pg["A"], "tolerance": 0.5},
        {"claim_id": "2611.10694/table-6/B_percept", "reported": PAPER_T6["B_percept"], "measured": pg["B_percept"], "tolerance": 0.5},
        {"claim_id": "2611.10694/table-6/gain-final-answer-grader", "reported": gain(PAPER_T6), "measured": gain(fg), "tolerance": 0.5,
         "note": "same logs, graded on the final answer instead of any substring"},
        {"claim_id": "2611.10694/table-s9/ministral/A", "reported": PAPER_S9["A"], "measured": rr["ministral"]["A"], "tolerance": 3.0,
         "note": "re-run with open weights on vLLM"},
        {"claim_id": "2611.10694/table-s9/ministral/B_percept", "reported": PAPER_S9["B_percept"], "measured": rr["ministral"]["B_percept"], "tolerance": 3.0,
         "note": "re-run with open weights on vLLM"},
    ],
    "paper": {"arxiv": "2611.10694", "title": "Perception, Not Reasoning, Limits Visual Theory of Mind"},
    "verdict": "inconclusive",
    "claim_tested": "Table 6: a perception scaffold (B_percept) raises visual ToM accuracy over image-only (A).",
    "reanalysis_of_released_logs": {
        "paper_grader": table6_means("results/reanalysis-paper/table6_counts.json"),
        "final_answer_grader": table6_means("results/reanalysis-final/table6_counts.json"),
        "template_clustered_gains_paper_grader": clustered_gains("results/reanalysis-paper/table6_reanalysis.md"),
    },
    "rerun_open_weights_vllm": json.load(open("results/rerun/rerun_summary.json")),
    "grpo_qwen2.5_vl_3b_visualtom_gym": grpo_rows("results/grpo/grpo_summary.md"),
    "details": {"write_up": "REPRO.md", "grpo": "results/grpo/grpo_summary.md", "rerun": "results/rerun/rerun_summary.md"},
}
json.dump(res, open("results.json", "w"), indent=1)
print("wrote results.json")
