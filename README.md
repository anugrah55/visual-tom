<div align="center">

# Visual ToM: reproduction and VisualToM-Gym

### Reproducing *Perception, Not Reasoning, Limits Visual Theory of Mind* (NeurIPS 2026, arXiv 2611.10694), adding the true-belief control it lacks, and turning its probe generator into an RL environment.

[![Verdict](https://img.shields.io/badge/verdict-inconclusive-d29922?style=for-the-badge)](REPRO.md)
[![OpenEnv](https://img.shields.io/badge/OpenEnv-validated-7c3aed?style=for-the-badge)](env/)
[![TRL GRPO](https://img.shields.io/badge/TRL-GRPO-ff9d00?style=for-the-badge)](train/grpo_visualtom.py)
[![License](https://img.shields.io/badge/license-all_rights_reserved-cf222e?style=for-the-badge)](LICENSE)

[![Space](https://img.shields.io/badge/%F0%9F%A4%97_Space-visual--tom-FFD21E)](https://huggingface.co/spaces/anugrah55/visual-tom)
[![Environment](https://img.shields.io/badge/%F0%9F%A4%97_Dataset-VisualToM--Gym-FFD21E)](https://huggingface.co/datasets/anugrah55/visualtom-gym)
[![Model](https://img.shields.io/badge/%F0%9F%A4%97_Model-Qwen2.5--VL--3B_GRPO-FFD21E)](https://huggingface.co/anugrah55/visualtom-qwen2.5-vl-3b-grpo)
[![Runs](https://img.shields.io/badge/%F0%9F%A4%97_Dataset-all_runs_and_logs-FFD21E)](https://huggingface.co/datasets/anugrah55/visual-tom-repro)
[![Agent trace](https://img.shields.io/badge/%F0%9F%A4%97_Dataset-agent_trace-FFD21E)](https://huggingface.co/datasets/anugrah55/visual-tom-agent-trace)
[![arXiv](https://img.shields.io/badge/arXiv-2611.10694-b31b1b)](https://arxiv.org/abs/2611.10694)

</div>

<table>
<tr>
<td align="center" width="25%"><h2>73.9 → 88.8</h2><b>Table 6 recomputed exactly</b><br><sub>from the authors' 35,000 saved responses</sub></td>
<td align="center" width="25%"><h2>62%</h2><b>Claude's image-only replies cut off</b><br><sub>at 200 tokens, mostly graded correct anyway</sub></td>
<td align="center" width="25%"><h2>100% vs 2%</h2><b>Qwen2.5-VL-72B, story as text</b><br><sub>false belief vs our true-belief control</sub></td>
<td align="center" width="25%"><h2>49 → 82</h2><b>Qwen2.5-VL-3B after GRPO</b><br><sub>VisualToM-Gym eval, image only</sub></td>
</tr>
</table>

## The paper's claim

Vision-language models fail visual false-belief tasks ("where will Sally look for the ball?") but pass the same tasks
told as text. The paper argues the bottleneck is **perception**: give the model a correct panel-by-panel description
of the image (no belief stated) and accuracy rises from 73.9% to 88.8% over 7 models, while a length-matched
description of a different probe adds only 0.8 pp. Text-only narration (94.5%) is the "reasoning ceiling".

## What we found

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/probes-dark.png">
  <img src="docs/assets/probes-light.png" width="100%" alt="The same scene twice: in the paper's false-belief probe purple leaves while green moves the yellow object from the left to the right container; in our true-belief control purple stays and watches. The question is the same.">
</picture>

1. **The arithmetic reproduces, and so does Ministral.** Table 6 recomputes exactly from the authors' saved responses.
   Our self-hosted re-run of Ministral-3-8B matches Table S9 within about one standard error in all five conditions.
   Qwen2.5-VL-72B (4-bit here) matches on A, and its whole Bp shortfall is one template.
2. **The grader credits answers that were never given.** Replies are capped at 200 tokens and graded by substring
   ("left" anywhere in the reply). Claude Sonnet 4 reasons step by step under image-only A and is cut off in 312 of
   500 replies, most of them graded correct. How much the corrupted descriptions help depends on how such replies are
   graded. On the four models that are never cut off, the shuffled and noisy descriptions recover 84-94% of the gain
   and the mismatched one 53% (+9.2 pp, p = 6e-14, not "+0.8, n.s.").
3. **Every probe has a fixed answer.** All 500 Stage 3 probes are false-belief stories in which the object starts on the
   left. "Always answer left" scores 100%, and under image-only A the models answer "left" 79-96% of the time.
4. **The text-only ceiling does not measure belief reasoning.** We rendered the same scenes with the standard
   true-belief control (the protagonist watches the move) using the paper's own generator. Told as text, the open
   models still give the false-belief answer:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/results-dark.png">
  <img src="docs/assets/results-light.png" width="100%" alt="Left: with the story as text only, Ministral-3-8B, Qwen2.5-VL-72B and Qwen2.5-VL-3B score 99, 100 and 87 percent on false-belief stories but 15, 2 and 1 percent on true-belief stories. Right: Qwen2.5-VL-3B image-only accuracy rises from 49 to 82 on the VisualToM-Gym eval split, 52 to 78 on held-out templates and 45 to 78 on the balanced set after GRPO.">
</picture>

**Verdict: inconclusive.** The numbers and the scaffold gain reproduce. The control result depends on grading, and
without a true-belief control the design cannot tell perception from a false-belief script, at least for the open
models we could run. The five closed models were not re-run (no API budget). Details, deviations and the dated log:
[REPRO.md](REPRO.md).

| Ministral-3-8B, the paper's 500 probes | A | Bp | D_mismatch | D_noise | D_shuffled |
|---|---|---|---|---|---|
| paper (Table S9) | 53.6 | 88.4 | 71.0 | 79.6 | 86.6 |
| this reproduction | 51.2 ± 2.2 | 88.0 ± 1.5 | 74.0 ± 2.0 | 81.6 ± 1.7 | 85.4 ± 1.6 |

## VisualToM-Gym: the build entry

An [OpenEnv](https://pypi.org/project/openenv-core/) environment ([`env/`](env/), on the Hub as
[`anugrah55/visualtom-gym`](https://huggingface.co/datasets/anugrah55/visualtom-gym)). Each episode is one image
rendered with the paper's generator. False or true belief and left/right mirroring are drawn at random, so no fixed
answer scores above about 50%. The reward is exact, and hedges such as "left or right" score 0. Splits are disjoint
by seed, and two templates are held out of training. `openenv validate` passes, the Docker image serves, and the
WebSocket client is tested.

We trained Qwen2.5-VL-3B-Instruct with GRPO (TRL, LoRA, 300 steps, one A100) inside it:

| Image only, strict grader | base | GRPO |
|---|---|---|
| eval split, 600 fresh seeds | 49.0 | **81.7** (+32.7, clustered 95% CI [+22.0, +44.8]) |
| held-out templates (never trained on) | 52.5 | **77.8** |
| balanced set on the paper's seeds | 44.6 | **78.5** (base *with* the paper's description: 62.3) |
| the paper's 500 probes (all "left"-biased false belief) | 59.0 | 65.8 |

Reward-hacking checks (answer balance, hedging, length, per-cell accuracy) and the remaining left bias are documented
in the [model card](https://huggingface.co/anugrah55/visualtom-qwen2.5-vl-3b-grpo) and in
[`results/grpo/grpo_summary.md`](results/grpo/grpo_summary.md).

## Re-run it

```bash
bash run_all.sh reanalysis   # CPU, ~1 min: Table 6 from the authors' saved responses (3 graders, clustered CIs)
bash run_all.sh gpu          # one 80 GB GPU, ~1.5 h: self-hosted re-run, text-only pass, GRPO, evaluation
bash run_all.sh summarize    # CPU: every table in results/ from the run logs
```

Exact versions: [`env/uv.lock`](env/uv.lock) and [`repro/env/`](repro/env/) (pip freeze of the vLLM and TRL venvs:
vLLM 0.34.0, TRL 1.19.0, torch 2.14.0, transformers 5.22.2). Every model call (prompt, reply, grade), training log and
completion, the failed first GRPO attempt included, is in
[`anugrah55/visual-tom-repro`](https://huggingface.co/datasets/anugrah55/visual-tom-repro). Total GPU cost: $13.22 on Lor.

| Path | What |
|---|---|
| [`scripts/reanalyze_saved.py`](scripts/reanalyze_saved.py) | Table 6 from the saved responses: paper / strict / final-answer graders, McNemar, template-clustered bootstrap |
| [`env/vtom/probes.py`](env/vtom/probes.py) | true-belief and mirrored probes on the paper's renderer (false-belief probes pixel-identical to the release) |
| [`env/vtom/grading.py`](env/vtom/grading.py) | strict and final-answer graders |
| [`scripts/run_eval.py`](scripts/run_eval.py) | the paper's request (image + text, temperature 0, 200 tokens) against a vLLM server, resumable |
| [`repro/vm_repro.sh`](repro/vm_repro.sh), [`repro/vm_extra.sh`](repro/vm_extra.sh) | the GPU re-run and the text-only pass |
| [`train/grpo_visualtom.py`](train/grpo_visualtom.py), [`train/vm_train.sh`](train/vm_train.sh) | GRPO and the base-vs-trained evaluation |

## License

All rights reserved; the organizers and judges of the NeurIPS 2026 ML Intern Reproductions hackathon may run and
evaluate this work to judge it ([LICENSE](LICENSE)). The vendored renderer
(`env/vtom/third_party/pnr_evaluate.py`) is the paper authors' code under MIT.

AI disclosure: built with Claude Code.
