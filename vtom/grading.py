"""Strict grader for the Stage 3 probes.

The paper's grader (evaluate.py:answer_correct) checks whether the response *contains* an expected alias, so a
hedge such as "left or right" is graded correct for a "left" answer. That never happened in the paper's saved runs
(see results/reanalysis), but an RL policy finds it quickly. This grader reads only the committed answer:

* left_right / yes_no / same_different / stayed_left / round_rectangles: the first answer word in the response
  must be the expected one, and the response must not also contain the other option.
* belief_split: "Actually: X. Belief: Y." parsed field by field.
"""
from __future__ import annotations

import re

OPTIONS = {
    "left_right": ("left", "right"),
    "yes_no": ("yes", "no"),
    "same_different": ("same", "different"),
    "stayed_left": ("stayed", "left"),
    "round_rectangles": ("round", "rectangles"),
}


def _words(text: str):
    return re.findall(r"[a-z]+", text.lower())


def parse_answer(kind: str, response: str):
    """The committed answer, or None if the response is empty, hedged or unparseable."""
    if kind == "belief_split":
        t = response.lower()
        a = re.search(r"actual\w*\W+(?:\w+\W+){0,3}?(left|right)", t)
        b = re.search(r"belie\w*\W+(?:\w+\W+){0,3}?(left|right)", t)
        return f"actually {a.group(1)} belief {b.group(1)}" if a and b else None
    opts = OPTIONS.get(kind)
    if not opts:
        return None
    hits = [w for w in _words(response) if w in opts or (kind == "round_rectangles" and w in ("rectangle", "rectangular"))]
    if not hits:
        return None
    first = "rectangles" if hits[0].startswith("rectang") else hits[0]
    others = {("rectangles" if h.startswith("rectang") else h) for h in hits}
    if len(others) > 1:  # mentions both options: a hedge
        return None
    return first


def expected_answer(probe) -> str:
    kind, exp = probe["answer_kind"], str(probe["expected"]).lower()
    if kind == "round_rectangles":
        return "round" if "round" in exp else "rectangles"
    return exp


def strict_correct(probe, response: str) -> bool:
    got = parse_answer(probe["answer_kind"], str(response))
    return got is not None and got == expected_answer(probe)


def parse_final(kind: str, response: str):
    """The last committed answer in a (possibly long, reasoning-style) response, or None.

    Used for the re-analysis of saved responses: models that reason step by step state the answer last.
    """
    t = str(response).lower()
    if kind == "belief_split":
        a = re.findall(r"actual\w*\W+(?:\w+\W+){0,3}?(left|right)", t)
        b = re.findall(r"belie\w*\W+(?:\w+\W+){0,3}?(left|right)", t)
        return f"actually {a[-1]} belief {b[-1]}" if a and b else None
    opts = OPTIONS.get(kind)
    if not opts:
        return None
    hits = [w for w in _words(t) if w in opts or (kind == "round_rectangles" and w.startswith("rectang"))]
    if not hits:
        return None
    return "rectangles" if hits[-1].startswith("rectang") else hits[-1]


def final_correct(probe, response: str) -> bool:
    got = parse_final(probe["answer_kind"], str(response))
    return got is not None and got == expected_answer(probe)
