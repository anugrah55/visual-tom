---
license: other
license_name: all-rights-reserved
license_link: https://github.com/anugrah55/visual-tom/blob/main/LICENSE
pretty_name: VisualToM-Gym
tags:
- rl-environment
- openenv
- theory-of-mind
- vision-language-models
---

# VisualToM-Gym

An [OpenEnv](https://pypi.org/project/openenv-core/) environment where a vision-language model answers visual
theory-of-mind questions and gets an exact reward. It is built on the probe generator of *Perception, Not Reasoning,
Limits Visual Theory of Mind* (Barhdadi et al., NeurIPS 2026, arXiv 2611.10694), reused unchanged (MIT, vendored in
`vtom/third_party/`), and adds the two controls that benchmark lacks.

**Episode.** One 5- or 6-panel image: two characters, an object, two containers and a door. One character moves the
object while the other is either out of the room (false belief) or watching (true belief). The question is the paper's
image-only question, e.g. *"Where does the blue character believe the yellow object is, left or right? Answer ONLY
'left' or 'right'."* The agent answers once; reward is 1.0 for the correct committed answer and 0.0 otherwise.

**Why the balance matters.** In the paper's 500 probes every template has one fixed answer (the object always starts
on the left, the protagonist is always absent), so "always answer left" scores 100% there. Here each episode draws
false or true belief and left/right mirroring independently, so fixed-answer policies score about 50%.

| | |
|---|---|
| Task prompt | the paper's condition A question (image only), or condition B_percept (image + the paper's panel-by-panel description) |
| Templates | `sally_anne_belief`, `sally_anne_search`, `reality_vs_belief`, `knowledge_belief`, `perspectives_differ`, `sally_anne_reality` |
| Splits | `train` seeds 1,000-899,999 on 4 templates; `eval` seeds 900,000-999,999 on all 6 (2 held out from training); `test-paper` = the paper's seeds 0-49 |
| Verifier | `vtom/grading.py:strict_correct`: the first answer word must be the expected one; naming both options ("left or right") scores 0 |
| Environment | `Dockerfile` (exact versions from `uv.lock`), FastAPI server `server/app.py` |

## Run it

```bash
docker build -t visualtom-gym . && docker run -p 8000:8000 visualtom-gym
# or without Docker:  uv sync && uv run uvicorn server.app:app --port 8000
```
```python
from visualtom_env import VisualToMEnv, VisualToMAction   # pip install -e .
with VisualToMEnv(base_url="http://localhost:8000").sync() as env:
    r = env.reset(seed=900_001, split="eval")          # r.observation.images[0]: base64 PNG
    r = env.step(VisualToMAction(answer="left"))
    print(r.reward, r.observation.info["expected"])
```
`reset(seed, split, template, belief, mirror, condition)` fixes any of the episode factors; without them they are
drawn from the seed. `openenv validate .` passes; `pytest tests` covers the grader, splits, fixed-answer baselines
and an HTTP round trip.

## Baselines and a trained model (image only, strict grader)

| Model | eval split (600) | held-out templates (221) | balanced set on paper seeds (1,100) |
|---|---|---|---|
| fixed answer | ~50 | ~50 | ~50 |
| Qwen2.5-VL-3B-Instruct | 49.0 | 52.5 | 44.6 |
| [Qwen2.5-VL-3B + GRPO, 300 steps](https://huggingface.co/anugrah55/visualtom-qwen2.5-vl-3b-grpo) | **81.7** | **77.8** | **78.5** |
| Ministral-3-8B / Qwen2.5-VL-72B-AWQ (no training) | - | - | 45.1 / 51.3 |

Reward-hacking checks for the trained model (answer balance, hedging, response length, per-cell accuracy) are in its
model card. Reproduction of the paper and how these controls change its conclusions:
[github.com/anugrah55/visual-tom](https://github.com/anugrah55/visual-tom).

License: all rights reserved, with a judging-only exception for the NeurIPS 2026 ML Intern Reproductions organizers.
The vendored renderer keeps its MIT license (`vtom/third_party/LICENSE-perception-not-reasoning`).

AI disclosure: built with Claude Code.
