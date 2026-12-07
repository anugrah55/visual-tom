---
license: other
license_name: all-rights-reserved
license_link: https://github.com/anugrah55/visual-tom/blob/main/LICENSE
pretty_name: Visual ToM reproduction runs (2611.10694)
tags:
- reproduction
- theory-of-mind
- vision-language-models
---

# Reproduction runs: "Perception, Not Reasoning, Limits Visual Theory of Mind" (arXiv 2611.10694)

Every model call of the re-run, failed runs included, for the NeurIPS 2026 ML Intern Reproductions hackathon.
Code, claim, deviations and verdict: [github.com/anugrah55/visual-tom](https://github.com/anugrah55/visual-tom)
(see `REPRO.md`).

- `runs/<model>/original.jsonl`: the paper's 500 Stage 3 probes, its prompts and conditions, one line per call
  (prompt, raw response, the paper's grade).
- `runs/<model>/balanced.jsonl`: true-belief and mirrored versions of the same seeds (conditions A and Bp).
- `runs/<model>/vllm.log`, `stdout.log`, `pip-freeze.txt`, `vm_repro.sh`: server log, run log, exact package
  versions and the script that produced the run.

Models are self-hosted with vLLM: Ministral-3-8B-Instruct-2512, Qwen2.5-VL-72B-Instruct-AWQ, Qwen2.5-VL-3B-Instruct.

License: all rights reserved, with a judging-only exception for the hackathon organizers (see the LICENSE link).
The probes and images are derived from the authors' release (`bmrayan/perception-not-reasoning`), which keeps its own license.
