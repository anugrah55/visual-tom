# Reproduction: "Perception, Not Reasoning, Limits Visual Theory of Mind" (NeurIPS 2026 ML Intern Reproductions)

Paper: Barhdadi, Wasim, Gall, Serpedin, Kurban. *Perception, Not Reasoning, Limits Visual Theory of Mind*,
NeurIPS 2026 (Evaluations & Datasets), arXiv [2611.10694](https://arxiv.org/abs/2611.10694).
Code: https://github.com/KurbanIntelligenceLab/perception-not-reasoning at commit `68d6fb9`.
Data and the authors' saved model responses: [`bmrayan/perception-not-reasoning`](https://huggingface.co/datasets/bmrayan/perception-not-reasoning).

## Verdict: inconclusive

The reported numbers reproduce, and the scaffold gain is real. Whether the corrupted scaffolds "barely help"
depends on how cut-off answers are graded, and true-belief controls show that the paper's design does not isolate
perception from reasoning, at least for the open models we could test.

1. **The numbers reproduce.** Table 6 recomputes exactly from the authors' saved responses. The self-hosted re-run of
   Ministral-3-8B (one of the paper's 7 models) matches Table S9 within about one standard error in all five
   conditions (A 51.2 vs 53.6, Bp 88.0 vs 88.4, D_mismatch 74.0 vs 71.0, D_noise 81.6 vs 79.6, D_shuffled 85.4 vs 86.6).
   Qwen2.5-VL-72B (4-bit AWQ here) matches on A but not on Bp, entirely because of one template.
2. **The scaffold gain (Bp over image-only A) holds under every grader:** +15.0 pp on the paper's 7 models,
   template-clustered 95% CI [+4.9, +24.9], and Bp beats every corrupted scaffold.
3. **The corruption control depends on the grader.** The paper caps replies at 200 tokens and grades by substring. That
   credits most of the cut-off, unanswered image-only replies of Claude Sonnet 4 and Llama 4 Maverick. On the four
   models that are never cut off, the weak corruptions (noise, shuffled) recover 84-94% of the Bp gain and D_mismatch
   53%, so "less than half" fails there (and in our Ministral re-run: 83%, 93%, 62%). Under a final-answer grader on
   all 7 models, the corruptions recover about 35%, consistent with the paper.
4. **Every Stage 3 probe is a false-belief story with a fixed answer** (the object always starts left, the protagonist
   is always absent for the move), so answering each template's fixed answer scores 100% and the 500 probes behave
   like 10 items. Under image-only A the re-run models answer "left" to 80-96% of left/right questions.
5. **True-belief controls** (same scenes, protagonist watches the move; plus left/right mirroring). Given the story as
   text only (condition C, the paper's "reasoning ceiling"), Qwen2.5-VL-72B-AWQ scores 100% on the original
   false-belief stories and 2% on the original true-belief stories, and Qwen2.5-VL-3B (not in the paper) 87% vs 1%.
   Ministral is weaker but in the same direction (99% vs 15%; mirrored: 74% vs 44%). These models answer the stock
   false-belief answer whatever the story says. So the paper's text-only ceiling is not shown to measure belief
   reasoning, and its 'perception, not reasoning' conclusion is not established by this design. The paper's five
   closed models never saw a true-belief probe, so for them this is untested.

What kind of problem it is: an evaluation issue in the official code (replies capped at 200 tokens and graded by
substring) and a design gap in the benchmark (no true-belief control, no counterbalancing).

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
| 4 | Qwen2.5-VL-72B-Instruct (bf16 via OpenRouter, provider Novita) | Qwen2.5-VL-72B-Instruct-AWQ (4-bit) on vLLM | Fits one 80 GB GPU. |
| 5 | Ministral 8B via Mistral API (`ministral-8b-2512`) | `mistralai/Ministral-3-8B-Instruct-2512` on vLLM (mistral tokenizer/format) | Open weights. |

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
hit the 200-token limit (`finish_reason: length`) before stating an answer, and so did 240 of Llama 4 Maverick's.
The grader still marks most of these correct (214 of Claude's 312, 199 of Llama's 240), because the reasoning
mentions "left" somewhere. Gemini 2.5 Pro is cut off less often under A (71 of 500, 23 credited) and more often
under the D conditions, where the grader mostly marks its cut-off responses wrong (187 of 202 under D_mismatch),
so for Gemini the artifact lowers the D numbers instead. With a grader that reads the model's last stated answer and counts cut-off responses as unanswered,
Claude's A accuracy is 30.8% (paper: 78.8%) and Llama's 46.2% (paper: 87.0%).

**Finding 2: how much the corrupted scaffolds help depends on the grader.** The claim's control is that length-matched
corrupted scaffolds help little (+0.8 / +5.6 / +6.7 pp vs +14.9 for Bp). On the four models that are (almost) never
cut off, where the paper's grader is unaffected (GPT-4o, Qwen2.5-VL-72B, GPT-4.1-mini, Ministral-8B, 2,000 pairs):

| Condition | Accuracy | Gain over A | Share of the Bp gain | Bp minus this condition, template-clustered 95% CI |
|---|---|---|---|---|
| A | 69.9 | - | - | - |
| Bp | 87.2 | +17.3 | 100% | - |
| D_mismatch | 79.1 | +9.2 | 53% | +8.1 [+3.5, +13.3] |
| D_noise | 84.4 | +14.5 | 84% | +2.8 [+0.2, +4.9] |
| D_shuffled | 86.1 | +16.2 | 94% | +1.1 [-0.9, +3.1] |

On all 7 models with a grader that reads the last stated answer and counts cut-off replies as unanswered, the picture
is the paper's: A 60.5, Bp 87.0, D_mismatch 69.2, D_noise 70.6, D_shuffled 69.8 (the corruptions recover about 35%
of the gain), because Claude, Llama and Gemini are also often cut off under the D conditions. Neither grading is
clean for those three models: a 200-token cap leaves many of their replies without an answer. What is robust: Bp
beats D_mismatch under every grader; the "+0.8 pp, not significant" for D_mismatch is not (it is +9.2 pp,
p = 6e-14, on the four uncut models). Tables: `results/reanalysis-{paper,final,4-untruncated-models}/`.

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

Script: [`repro/vm_repro.sh`](repro/vm_repro.sh) (one A100-80GB on Lor; vLLM 0.34; the paper's prompts, request
settings and grader via [`scripts/run_eval.py`](scripts/run_eval.py)); summary:
[`results/rerun/rerun_summary.md`](results/rerun/rerun_summary.md); every call is logged in
`runs/<model>/*.jsonl` of the dataset `anugrah55/visual-tom-repro`.

**The paper's 500 probes** (paper's grader; the strict grader agrees to within 3 pp; ± one binomial SE):

| Model | A | Bp | D_mismatch | D_noise | D_shuffled |
|---|---|---|---|---|---|
| Ministral-3-8B, ours | 51.2 ± 2.2 | 88.0 ± 1.5 | 74.0 ± 2.0 | 81.6 ± 1.7 | 85.4 ± 1.6 |
| Ministral-8B, paper (Table S9) | 53.6 | 88.4 | 71.0 | 79.6 | 86.6 |
| Qwen2.5-VL-72B-AWQ, ours | 82.8 ± 1.7 | 80.4 ± 1.8 | 78.0 ± 1.9 | 78.4 ± 1.8 | 77.2 ± 1.9 |
| Qwen2.5-VL-72B, paper (Table S9) | 79.2 | 90.0 | 83.0 | 87.6 | 87.2 |
| Qwen2.5-VL-3B, ours (not in the paper) | 59.0 ± 2.2 | 59.0 ± 2.2 | - | - | - |

Ministral replicates. For Ministral the corrupted scaffolds recover 62% (D_mismatch), 83% (D_noise) and 93%
(D_shuffled) of the Bp gain. Qwen2.5-VL-72B matches on A and on 9 of 10 templates under Bp; the whole Bp gap comes
from one template (`sally_anne_search`: paper 100%, ours 4%). Since the 50 variants of a template differ only in
colours, one template flip moves accuracy by 10 pp. Likely cause: AWQ 4-bit weights here vs the provider's
(Novita) weights in the paper.

**Balanced controls** on the same seeds (five belief templates x {false belief, true belief} x {original,
mirrored}, 50 seeds each, rendered with the paper's generator; strict grader). Mean over the four cells
(chance is 50% for the left/right and same/different questions and 25% for `reality_vs_belief`; a fixed-answer
policy scores 50% on every cell pair):

| Model | A (image) | Bp (image + scaffold) | B_full (+ visibility statements) | C (text only) | C on true-belief cells |
|---|---|---|---|---|---|
| Ministral-3-8B | 45.1 | 62.6 | 89.7 | 58.0 | 15.2 / 44.0 |
| Qwen2.5-VL-72B-AWQ | 51.3 | 51.7 | 93.9 | 50.6 | 2.0 / 0.4 |
| Qwen2.5-VL-3B | 44.4 | 58.5 | 75.8 | 39.1 | 1.2 / 6.0 |

(true-belief cells: original / mirrored.) Under A, the models answer "left" to 80-96% of left/right questions,
which is the paper's answer on every false-belief probe. With explicit visibility statements (B_full) the models
do well, as the paper reports; with the perceptual scaffold alone or with the full story in text they do not.

## Log

- 2026-12-07: paper chosen; code cloned at `68d6fb9`; dataset and saved responses downloaded.
- 2026-12-07: re-analysis of the saved responses (findings 1-3). The authors' `analysis/reproduce.py` matches
  162/168 cells of its tables (6 differ by 0.1, rounding) but does not cover Table 6, so Table 6 was recomputed
  independently. Balanced generator written; its false-belief/original probes are pixel-identical to the released
  images and their prompts are identical to the released ones.
- 2026-12-07: re-run on one Lor A100-80GB (vLLM 0.34): Ministral-3-8B, Qwen2.5-VL-72B-AWQ, Qwen2.5-VL-3B on the
  paper's probes and the balanced set, then C and B_full on the balanced set. No failed runs; one VM, about 50 min.
  The balanced false-belief/original probes give the same answer as the identical paper probes in 597, 598 and 596 of 600 calls (Ministral, Qwen-72B, Qwen-3B)
  (batching nondeterminism). Template-clustered bootstrap added to the re-analysis after noticing that answers flip
  per template.
