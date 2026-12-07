# Reproduction: "Perception, Not Reasoning, Limits Visual Theory of Mind" (NeurIPS 2026 ML Intern Reproductions)

Paper: Barhdadi, Wasim, Gall, Serpedin, Kurban. *Perception, Not Reasoning, Limits Visual Theory of Mind*,
NeurIPS 2026 (Evaluations & Datasets), arXiv [2611.10694](https://arxiv.org/abs/2611.10694).
Code: https://github.com/KurbanIntelligenceLab/perception-not-reasoning at commit `68d6fb9`.
Data and the authors' saved model responses: [`bmrayan/perception-not-reasoning`](https://huggingface.co/datasets/bmrayan/perception-not-reasoning).

## Verdict: pending

## Claim under test (Table 6, abstract 2D Stage 3, 7 models x 500 probes)

| Condition | What the model gets | 7-model mean accuracy |
|---|---|---|
| A | image only | 73.9% |
| Bp | image + programmatic panel-by-panel scene narration (never states who did not see what) | **88.8%** (+14.9 pp) |
| D_mismatch | image + a length-matched narration from another probe variant | 74.7% (+0.8 pp, n.s.) |
| D_noise / D_shuffled | image + corrupted Bp | at most 80.6% |

Falsification criterion (hackathon claim card): re-running Stage 3 with the released generator, the Bp gain over A
is small (under ~7 pp in the 7-model mean, or absent for most models), or a length-matched corrupted scaffold
(especially D_mismatch) recovers a similar share of the gain as the correct Bp scaffold.

## Scope

The paper queried 7 models through the OpenRouter API (GPT-4o, Gemini 2.5 Pro Preview, Claude Sonnet 4,
Qwen2.5-VL-72B-Instruct, Llama 4 Maverick, GPT-4.1-mini, Ministral 3 8B). This reproduction:

1. **Re-analysis (all 7 models):** recomputes Table 6 and the McNemar tests from the authors' saved responses.
   This checks the analysis and grading, not the models.
2. **Re-run (open-weight models only):** the two open-weight models of the paper, self-hosted on vLLM, on all 500
   Stage 3 probes under A, Bp, D_mismatch, D_noise and D_shuffled, plus Qwen2.5-VL-3B (the base model of the RL
   environment built on top). The five closed models are not re-run (no API budget), so the 7-model mean is not
   re-measured; the verdict is per model and on the open-weight subset.

## Deviations from the paper (kept up to date)

| # | Paper | Here | Why |
|---|---|---|---|
| 1 | 7 models via OpenRouter | 2 open-weight models self-hosted on vLLM (+ Qwen2.5-VL-3B) | No API budget; open weights make the run re-runnable by judges. |
| 2 | Substring grader | Paper's grader reported, plus a strict grader (first committed answer, hedges wrong) and a final-answer grader (last stated answer, cut-off responses unanswered) | Finding 1. |
| 3 | 500 false-belief probes, fixed answers | Adds true-belief and mirrored versions of the same seeds, rendered with the paper's generator (`vtom/probes.py`) | Finding 3. Mirroring flips each panel in place; the paper's door arrow spills 2-3 px into the next panel, and that sliver moves with the flip (cosmetic). |

## Results

### 1. Re-analysis of the authors' saved responses (all 7 models, no model calls)

Script: [`scripts/reanalyze_saved.py`](scripts/reanalyze_saved.py); outputs in [`results/`](results/).

**The paper's arithmetic checks out.** Re-grading all 35,000 saved Stage 3 responses with the paper's own grader
reproduces Table 6 exactly for A (73.9), Bp (88.8), B_full (98.4) and C (94.5), and the McNemar test for Bp vs A
(3,500 pairs, p = 4e-63). The three D rows come out 0.3 pp higher than printed (75.0 / 79.8 / 80.9 vs 74.7 / 79.5 / 80.6)
because Table S9's Ministral-8B D values are 2.0-2.4 pp below the released Ministral run.

**Finding 1: the grader credits answers that were never given.** The paper calls each model with `max_tokens=200`
and grades with a substring check (`answer_correct`: is any expected alias, e.g. "left" or the container's colour,
anywhere in the response). Claude Sonnet 4 answers condition A with step-by-step reasoning; 312 of its 500 A responses
hit the 200-token limit (`finish_reason: length`) before stating an answer, and so did 240 of Llama 4 Maverick's and
most of Gemini 2.5 Pro's. The grader still marks most of these correct, because the reasoning mentions "left"
somewhere. With a grader that reads the model's last stated answer and counts cut-off responses as unanswered,
Claude's A accuracy is 30.8% (paper: 78.8%) and Llama's 46.2% (paper: 87.0%).

**Finding 2: with committed answers, the corrupted scaffolds recover most of the gain.** The claim's control is that
length-matched corrupted scaffolds help little (+0.8 / +5.6 / +6.7 pp vs +14.9 for Bp). On the four models that are
(almost) never cut off, where the paper's grader is unaffected (GPT-4o, Qwen2.5-VL-72B, GPT-4.1-mini, Ministral-8B,
2,000 pairs):

| Condition | Accuracy | Gain over A | Share of the Bp gain | McNemar vs A |
|---|---|---|---|---|
| A | 69.9 | - | - | - |
| Bp | 87.2 | +17.3 | 100% | p = 1e-45 |
| D_mismatch | 79.1 | +9.2 | 53% | p = 6e-14 |
| D_noise | 84.4 | +14.5 | 84% | p = 7e-33 |
| D_shuffled | 86.1 | +16.2 | 94% | p = 1e-37 |

The same holds for all 7 models on the 2,325 (model, probe) pairs where no condition was cut off (gain over A:
Bp +13.6, D_mismatch +5.5 (p = 2e-12), D_noise +10.2, D_shuffled +12.8). In the paper, the "+0.8 pp, not
significant" D_mismatch result and the "small" D_noise/D_shuffled gains come from the truncated A responses of
Claude, Llama and Gemini being graded as mostly correct.

**Finding 3: every Stage 3 template has a single fixed answer.** In all 500 probes the object starts in the left
container and moves right, and the protagonist is always absent for the move, so `sally_anne_belief` is always
"left", `second_order` always "yes", `perspectives_differ` always "different", and so on. Answering each template's
fixed answer scores 100%. There is no true-belief control and no left/right counterbalancing, so part of any
accuracy change can be a change in answer bias. (Bp moves the share of "yes" answers on `second_order` from 69%
to 98%.) The re-run below adds both controls.

**What still holds:** under every grader, the correct scaffold Bp beats image-only A by 13-27 pp on the 7-model mean
and beats D_mismatch. Per model, Bp beats A for 6 of 7 models under the paper's grader (Llama 4 Maverick is the
exception: 87.0 vs 85.0) and for all 7 under the final-answer grader.

### 2. Re-run on open-weight models (self-hosted vLLM)

Pending.

## Log

- 2026-12-07: paper chosen; code cloned at `68d6fb9`; dataset and saved responses downloaded.
- 2026-12-07: re-analysis of the saved responses (findings 1-3). The authors' `analysis/reproduce.py` matches
  162/168 cells of its tables (6 differ by 0.1, rounding) but does not cover Table 6, so Table 6 was recomputed
  independently. Balanced generator written; its false-belief/original probes are pixel-identical to the released
  images and their prompts are identical to the released ones.
