---
license: other
license_name: all-rights-reserved
license_link: https://github.com/anugrah55/visual-tom/blob/main/LICENSE
base_model: Qwen/Qwen2.5-VL-3B-Instruct
library_name: peft
pipeline_tag: image-text-to-text
tags:
- grpo
- trl
- theory-of-mind
- rl-environment
- openenv
---

# VisualToM-Gym GRPO: Qwen2.5-VL-3B-Instruct (LoRA)

A LoRA adapter (r=64) for Qwen2.5-VL-3B-Instruct, trained with GRPO for 300 steps in
[VisualToM-Gym](https://huggingface.co/datasets/anugrah55/visualtom-gym), an OpenEnv environment built on the probe
generator of *Perception, Not Reasoning, Limits Visual Theory of Mind* (arXiv 2611.10694). The model sees a 5- or
6-panel image of two characters, an object and two containers and answers the paper's image-only question ("Where does
the blue character believe the yellow object is, left or right?"). Reward: 1 for the correct committed answer, 0
otherwise (hedges such as "left or right" score 0).

Unlike the paper's benchmark (all false-belief stories, one fixed answer per template), every episode draws false or
true belief (the protagonist leaves during the move or watches it) and left/right mirroring at random, so a
fixed-answer policy scores 50%.

## Base vs trained, on episodes never seen in training (strict grader, image only)

| Evaluation set | n | base | trained | difference (template-clustered 95% CI) |
|---|---|---|---|---|
| VisualToM-Gym eval split (seeds 900,000+) | 600 | 49.0 | **81.7** | +32.7 [+22.0, +44.8] |
| ... training templates | 379 | 47.0 | 83.9 | +36.9 |
| ... held-out templates (`sally_anne_search`, `perspectives_differ`, never trained on) | 221 | 52.5 | 77.8 | +25.3 [+15.8, +32.5] |
| Balanced set on the paper's own seeds 0-49 (false/true belief x original/mirrored) | 1,100 | 44.6 | **78.5** | +33.8 [+22.3, +50.0] |
| The paper's 500 Stage 3 probes (all false belief, fixed answers) | 500 | 59.0 | 65.8 | +6.8 [-8.8, +29.6] |

For comparison, the base model *given the paper's perceptual scaffold* (a text description of every panel) scores
62.3 on the balanced set; the trained model, from the image alone, scores 78.5.

Per cell on the eval split (base -> trained): false belief/original 82.5 -> 95.4, false belief/mirrored 4.4 -> 52.5,
true belief/original 29.4 -> 80.7, true belief/mirrored 72.4 -> 98.4.

## Reward-hacking checks

- **Fixed answers:** the environment balances answers by construction (fixed-answer policies score roughly 40-60% depending on the answer chosen; a unit test checks they stay between 25% and 75%).
  The trained model's left/right answers on the eval split are 266 left / 114 right (base: 284 / 96) for a set whose
  correct answers are 205 left / 175 right.
- **Hedging:** 0 of 600 eval answers are hedged or unparsed (base: 0). Answers stay short (8.9 vs 8.2 characters).
- **Grader exploits:** the strict grader scores answers that name both options as wrong; unit tests in the environment
  check this.
- **Residual bias:** accuracy is 96.1% when the correct answer is "left" and 60.6% when it is "right" (base: 75.6 / 26.3).
  The weakest cell is mirrored false belief (52.5%). The model has not fully dropped the base model's left bias.

## Training

TRL 1.19 `GRPOTrainer`, vLLM colocated, LoRA r=64 / alpha 128 on all linear layers, lr 1e-5 constant, 8 prompts x 8
samples per step, 300 steps, temperature 1.0, beta 0, max completion 48 tokens. One A100-80GB on Lor. Train reward
(mean over 25 steps) 0.50 -> 0.92 at steps 126-150, then a plateau around 0.88: after about step 100, more than 95% of
the 8-sample groups had identical rewards (entropy 0.37 -> 0.01), so later steps carried little gradient.
Script: [`train/grpo_visualtom.py`](https://github.com/anugrah55/visual-tom/blob/main/train/grpo_visualtom.py);
logs and every completion: `runs/grpo-3b-s300/` and `evals/grpo-3b-s300/` in
[`anugrah55/visual-tom-repro`](https://huggingface.co/datasets/anugrah55/visual-tom-repro).

## Use

```python
from peft import PeftModel
from transformers import AutoModelForImageTextToText, AutoProcessor
base = AutoModelForImageTextToText.from_pretrained("Qwen/Qwen2.5-VL-3B-Instruct", dtype="auto")
model = PeftModel.from_pretrained(base, "anugrah55/visualtom-qwen2.5-vl-3b-grpo")
processor = AutoProcessor.from_pretrained("Qwen/Qwen2.5-VL-3B-Instruct")
```
or serve with vLLM: `--enable-lora --lora-modules grpo=anugrah55/visualtom-qwen2.5-vl-3b-grpo --max-lora-rank 64`.

License: all rights reserved, with a judging-only exception for the NeurIPS 2026 ML Intern Reproductions organizers
(see the license link). The base model keeps its own license.

AI disclosure: built with Claude Code.
