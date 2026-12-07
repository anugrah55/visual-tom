"""VisualToM-Gym core: one visual false-belief / true-belief question per episode, graded exactly.

An episode is one probe rendered with the paper's generator (vtom.probes): a 5- or 6-panel image of two characters,
an object and two containers. The agent answers the paper's image-only question (condition A) or, optionally, the
question with the paper's perceptual scaffold (condition B_percept). Reward is 1.0 for the correct committed answer
and 0.0 otherwise (strict grader: hedges such as "left or right" score 0).

Why the balance matters: in the paper's 500 probes every template has one fixed answer, so a policy that learns
"answer left" scores 100%. Here each episode independently draws belief (false / true: the protagonist is absent
for the move or watches it) and mirroring (left/right flipped), so every template's answer is 50/50 and fixed
answer policies score 50%.

Seed splits (disjoint by construction):
  test-paper   variants 0-49 of the paper's own probes (its 500 false-belief probes and their balanced versions)
  train        seeds 1_000 .. 899_999, templates in TRAIN_TEMPLATES
  eval         seeds 900_000 .. 999_999, all templates (held-out ones included)
"""
from __future__ import annotations

import base64
import io
import random
from typing import Any, Dict, Optional

from .grading import parse_answer, strict_correct
from .probes import BalancedGenerator, finalize

ALL_TEMPLATES = ["sally_anne_belief", "sally_anne_search", "reality_vs_belief", "knowledge_belief",
                 "perspectives_differ", "sally_anne_reality"]
HELDOUT_TEMPLATES = ["sally_anne_search", "perspectives_differ"]  # a held-out question and a held-out answer type
TRAIN_TEMPLATES = [t for t in ALL_TEMPLATES if t not in HELDOUT_TEMPLATES]
SPLITS = {"train": (1_000, 900_000), "eval": (900_000, 1_000_000), "test-paper": (0, 50)}


def sample_spec(seed: int, split: str = "train", template: Optional[str] = None, belief: Optional[str] = None,
                mirror: Optional[bool] = None) -> Dict[str, Any]:
    """Deterministic episode spec from a seed: template, belief, mirror and the renderer's variant index."""
    lo, hi = SPLITS[split]
    if not lo <= seed < hi:
        raise ValueError(f"seed {seed} is outside the {split} range [{lo}, {hi})")
    rng = random.Random(f"vtom-{split}-{seed}")
    pool = TRAIN_TEMPLATES if split == "train" else ALL_TEMPLATES
    t = template or rng.choice(pool)
    b = belief or ("false" if t == "sally_anne_reality" else rng.choice(["false", "true"]))
    m = rng.random() < 0.5 if mirror is None else bool(mirror)
    return {"template": t, "belief": b, "mirror": m, "variant_index": seed, "split": split, "seed": seed}


def build_episode(spec: Dict[str, Any], gen: Optional[BalancedGenerator] = None):
    gen = gen or BalancedGenerator()
    img, probe = gen.build(spec["template"], spec["variant_index"], belief=spec["belief"], mirror=spec["mirror"])
    probe["image_path"] = ""
    finalize([probe])  # adds the paper's prompts (question_A, question_B_percept, ...)
    return img, probe


def png_b64(img) -> str:
    buf = io.BytesIO(); img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode()


class VisualToMCore:
    """reset(...) -> {"text", "images", "info"}; step(answer) -> {"text", "images", "info", "reward", "done"}."""

    def __init__(self):
        self.gen = BalancedGenerator()
        self.probe = None
        self.done = True

    def reset(self, seed: Optional[int] = None, split: str = "train", template: Optional[str] = None,
              belief: Optional[str] = None, mirror: Optional[bool] = None, condition: str = "A") -> Dict[str, Any]:
        if seed is None:
            lo, hi = SPLITS[split]
            seed = random.randrange(lo, hi)
        spec = sample_spec(int(seed), split, template, belief, mirror)
        img, probe = build_episode(spec, self.gen)
        if condition not in ("A", "B_percept"):
            raise ValueError("condition must be A (image only) or B_percept (image + the paper's perceptual scaffold)")
        self.probe, self.done, self.spec = probe, False, spec
        text = probe["question_A"] if condition == "A" else probe["question_B_percept"]
        return {"text": text, "images": [png_b64(img)], "info": {**spec, "condition": condition,
                "answer_kind": probe["answer_kind"], "probe_id": probe["id"]}}

    def step(self, answer: str) -> Dict[str, Any]:
        if self.probe is None or self.done:
            return {"text": "Episode is over; call reset().", "images": [], "info": {}, "reward": 0.0, "done": True}
        ok = strict_correct(self.probe, answer)
        self.done = True
        parsed = parse_answer(self.probe["answer_kind"], answer)
        info = {**self.spec, "expected": self.probe["expected"], "parsed_answer": parsed, "correct": ok,
                "hedged_or_unparsed": parsed is None}
        return {"text": "correct" if ok else "incorrect", "images": [], "info": info,
                "reward": 1.0 if ok else 0.0, "done": True}

    def close(self):
        self.probe = None
