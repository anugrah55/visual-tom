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

## Results

Pending.

## Log

- 2026-12-07: paper chosen; code cloned at `68d6fb9`; dataset and saved responses downloaded.
