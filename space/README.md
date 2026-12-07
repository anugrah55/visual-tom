---
title: Visual ToM reproduction + VisualToM-Gym
emoji: 🧠
colorFrom: blue
colorTo: yellow
sdk: static
pinned: false
license: other
license_name: all-rights-reserved
license_link: https://github.com/anugrah55/visual-tom/blob/main/LICENSE
short_description: Reproduction of arXiv 2611.10694 and an OpenEnv RL env
tags:
- reproduction
- theory-of-mind
- rl-environment
- openenv
---

# Visual ToM: reproduction of arXiv 2611.10694 + VisualToM-Gym

NeurIPS 2026 ML Intern Reproductions entry for *Perception, Not Reasoning, Limits Visual Theory of Mind*
(Barhdadi et al., [arXiv 2611.10694](https://arxiv.org/abs/2611.10694)). **Verdict: inconclusive.** The page
(`index.html`) summarizes the results; [`REPRO.md`](REPRO.md) has the claim, scope, deviations, results and dated log.

| Required | Where |
|---|---|
| One script that runs the experiment end to end | [`run_all.sh`](run_all.sh) |
| Exact software versions | [`repro/env/`](repro/env/) (pip freeze of the vLLM and TRL venvs), [`env/uv.lock`](env/uv.lock) |
| Paper number vs our number | [`REPRO.md`](REPRO.md), [`results/`](results/) |
| Full logs of every run, failed ones included | [`logs/`](logs/) (also in [`anugrah55/visual-tom-repro`](https://huggingface.co/datasets/anugrah55/visual-tom-repro)) |
| Verdict | inconclusive: [`REPRO.md`](REPRO.md) |
| Agent trace | [`anugrah55/visual-tom-agent-trace`](https://huggingface.co/datasets/anugrah55/visual-tom-agent-trace) |
| Build entry (RL environment) | [`anugrah55/visualtom-gym`](https://huggingface.co/datasets/anugrah55/visualtom-gym) + trained model [`anugrah55/visualtom-qwen2.5-vl-3b-grpo`](https://huggingface.co/anugrah55/visualtom-qwen2.5-vl-3b-grpo) |

Code: [github.com/anugrah55/visual-tom](https://github.com/anugrah55/visual-tom). Agent: Claude Code (Claude Opus 5.5).

License: all rights reserved, with a judging-only exception for the hackathon organizers ([LICENSE](LICENSE)).
AI disclosure: built with Claude Code.
