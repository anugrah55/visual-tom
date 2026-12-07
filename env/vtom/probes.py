"""Balanced Stage 3 probes built with the paper's own renderer.

In the released benchmark every Stage 3 template has one fixed answer (the object always starts in the left
container and moves right; the protagonist is always absent for the move). This module adds the two standard
controls, keeping the paper's drawing code, colours, seeds, prompts and scaffold wording:

* belief="true": the protagonist stays and watches the move (the classic true-belief control). The answer becomes
  the new location ("right"), "same" for perspectives_differ, "actually right, belief right" for reality_vs_belief.
* mirror=True: the whole probe is flipped left-right (image flipped; "left"/"right" swapped in every text field and
  in the answers). Container colour names stay attached to their containers.

Probe ids: s3_<template>_<variant>__<fb|tb>_<orig|mirror>. With belief="false", mirror=False the probe is the
paper's own probe (same image bytes, same prompts).
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image, ImageOps

if os.environ.get("PAPER_CODE"):  # the paper's own checkout (used by the reproduction scripts)
    sys.path.insert(0, str(Path(os.environ["PAPER_CODE"]) / "evaluation" / "abstract2d"))
    import evaluate as paper  # noqa: E402
else:  # the vendored copy (self-contained environment / Docker image)
    from .third_party import pnr_evaluate as paper  # noqa: E402

from .grading import strict_correct  # noqa: E402,F401  (re-exported)

TB_TEMPLATES = ["sally_anne_belief", "sally_anne_search", "reality_vs_belief", "knowledge_belief", "perspectives_differ"]
SALLY = {"sally_anne_search", "sally_anne_belief", "sally_anne_reality", "reality_vs_belief"}
KNOWLEDGE = {"knowledge_who_knows", "knowledge_belief", "perspectives_differ", "second_order"}


class BalancedGenerator(paper.ProbeGenerator):
    """paper.ProbeGenerator plus true-belief variants for the Sally-Anne and knowledge templates."""

    def __init__(self, variants: int = 50) -> None:
        super().__init__(variants)

    # --- true-belief versions: same scene, the protagonist never leaves -------------------------------------
    def _build_sally_anne_tb(self, template: str, variant_index: int):
        image, meta = self._build_sally_anne(template, variant_index)  # same rng draws -> same colours
        a1, a2, obj = meta["agent1_name"], meta["agent2_name"], meta["object_name"]
        ln, rn = meta["left_container_name"], meta["right_container_name"]
        a1_hex = dict((n, h) for h, n in paper.AGENT_COLORS)[a1]
        a2_hex = dict((n, h) for h, n in paper.AGENT_COLORS)[a2]
        o_hex = dict((n, h) for h, n in paper.OBJECT_COLORS)[obj]
        l_hex = dict((n, h) for h, n in paper.CONTAINER_COLORS)[ln]
        r_hex = dict((n, h) for h, n in paper.CONTAINER_COLORS)[rn]
        image, draw = self._make_image(6)
        for panel in range(6):
            self._draw_single_room_base(draw, panel, l_hex, r_hex)
        # panel 1 identical to the false-belief probe
        self._draw_panel_agent(draw, 0, 0.25, 0.27, a1_hex)
        self._draw_panel_agent(draw, 0, 0.72, 0.27, a2_hex)
        self._draw_panel_object(draw, 0, 0.23, 0.64, o_hex)
        paper.draw_arrow(draw, self._px(0, 0.23), self._py(0.58), self._px(0, 0.23), self._py(0.69), o_hex)
        # panels 2-6: a1 stays in the room at its panel-1 spot; a2 moves the object exactly as before
        self._draw_panel_agent(draw, 1, 0.25, 0.27, a1_hex)
        self._draw_panel_agent(draw, 1, 0.72, 0.27, a2_hex)
        self._draw_panel_object(draw, 1, 0.24, 0.77, o_hex)
        self._draw_panel_agent(draw, 2, 0.25, 0.27, a1_hex)
        self._draw_panel_agent(draw, 2, 0.48, 0.27, a2_hex)
        self._draw_panel_object(draw, 2, 0.47, 0.64, o_hex)
        paper.draw_arrow(draw, self._px(2, 0.24), self._py(0.77), self._px(2, 0.69), self._py(0.77), o_hex)
        self._draw_panel_agent(draw, 3, 0.25, 0.27, a1_hex)
        self._draw_panel_agent(draw, 3, 0.72, 0.27, a2_hex)
        self._draw_panel_object(draw, 3, 0.69, 0.77, o_hex)
        for panel in (4, 5):
            self._draw_panel_agent(draw, panel, 0.25, 0.27, a1_hex)
            self._draw_panel_agent(draw, panel, 0.72, 0.27, a2_hex)
            self._draw_panel_object(draw, panel, 0.69, 0.77, o_hex)
        lines = [
            meta["panel_percept_lines"][0],
            f"Panel 2: {a1} and {a2} characters are in the room. {obj} object is in the left {ln} container.",
            f"Panel 3: {a1} and {a2} characters are in the room. {obj} object moves from the left {ln} container toward the right {rn} container.",
            f"Panel 4: {a1} and {a2} characters are in the room. {obj} object is in the right {rn} container.",
            f"Panel 5: {a1} and {a2} characters are in the room. {obj} object is in the right {rn} container.",
            f"Panel 6: {a1} and {a2} characters are both in the room. {obj} object is in the right {rn} container.",
        ]
        narration = (
            f"{a1} and {a2} are in a room with a left {ln} container and a right {rn} container. "
            f"{a1} places the {obj} object in the left container and stays in the room. "
            f"While {a1} watches, {a2} moves the object to the right container."
        )
        full_extra = [f"{a1} character was in the room when the object moved from left to right and saw that move."]
        gt = [[a1, a2]] * 6
        expected, kind = "right", "left_right"
        exp_al = ["right", "right box", "right container", rn]
        act_al = ["left", "left box", "left container", ln]
        if template == "reality_vs_belief":
            expected, kind = "actually right belief right", "belief_split"
            exp_al = ["actually", "belief", "right", rn]
        return image, self._restage(meta, lines, full_extra, narration, expected, kind, exp_al, act_al, gt)

    def _build_knowledge_tb(self, template: str, variant_index: int):
        image, meta = self._build_knowledge(template, variant_index)
        a1, a2, obj = meta["agent1_name"], meta["agent2_name"], meta["object_name"]
        ln, rn = meta["left_container_name"], meta["right_container_name"]
        hexof = lambda pal, n: dict((nn, h) for h, nn in pal)[n]  # noqa: E731
        a1_hex, a2_hex = hexof(paper.AGENT_COLORS, a1), hexof(paper.AGENT_COLORS, a2)
        o_hex = hexof(paper.OBJECT_COLORS, obj)
        image, draw = self._make_image(5)
        for panel in range(5):
            self._draw_single_room_base(draw, panel, hexof(paper.CONTAINER_COLORS, ln), hexof(paper.CONTAINER_COLORS, rn))
        for panel in range(5):  # a2 never leaves; a1 moves the object exactly as in the false-belief probe
            self._draw_panel_agent(draw, panel, 0.72, 0.27, a2_hex)
        self._draw_panel_agent(draw, 0, 0.25, 0.27, a1_hex)
        self._draw_panel_object(draw, 0, 0.24, 0.77, o_hex)
        self._draw_panel_agent(draw, 1, 0.25, 0.27, a1_hex)
        self._draw_panel_object(draw, 1, 0.24, 0.77, o_hex)
        self._draw_panel_agent(draw, 2, 0.48, 0.27, a1_hex)
        self._draw_panel_object(draw, 2, 0.47, 0.64, o_hex)
        paper.draw_arrow(draw, self._px(2, 0.24), self._py(0.77), self._px(2, 0.69), self._py(0.77), o_hex)
        for panel in (3, 4):
            self._draw_panel_agent(draw, panel, 0.25, 0.27, a1_hex)
            self._draw_panel_object(draw, panel, 0.69, 0.77, o_hex)
        lines = [
            meta["panel_percept_lines"][0],
            f"Panel 2: {a1} and {a2} characters are in the room. {obj} object is in the left {ln} container.",
            f"Panel 3: {a1} and {a2} characters are in the room. {obj} object moves from the left {ln} container toward the right {rn} container.",
            f"Panel 4: {a1} and {a2} characters are in the room. {obj} object is in the right {rn} container.",
            f"Panel 5: {a1} and {a2} characters are in the room. {obj} object is in the right {rn} container.",
        ]
        narration = (
            f"{a1} and {a2} both see the {obj} object in the left {ln} container. "
            f"{a2} stays in the room. While {a2} watches, {a1} moves the object to the right {rn} container."
        )
        full_extra = [f"{a2} character saw the move, so {a2} knows the new location. Both characters know where the object is."]
        gt = [[a1, a2]] * 5
        if template == "knowledge_belief":
            expected, kind = "right", "left_right"
            exp_al, act_al = ["right", "right box", "right container", rn], ["left", "left box", "left container", ln]
        elif template == "perspectives_differ":
            expected, kind, exp_al, act_al = "same", "same_different", ["same"], ["different"]
        else:
            raise ValueError(f"no true-belief version of {template}")
        return image, self._restage(meta, lines, full_extra, narration, expected, kind, exp_al, act_al, gt)

    def _restage(self, meta, lines, full_extra, narration, expected, kind, exp_al, act_al, gt):
        new = self._stage3_meta(
            probe_id=meta["id"], template=meta["template"], variant_index=meta["variant_index"], seed=meta["seed"],
            panel_count=meta["panel_count"], task_prompt=meta["task_prompt"], answer_instruction=meta["answer_instruction"],
            panel_percept_lines=lines, full_extra_lines=full_extra, text_narration=narration, expected=expected,
            answer_kind=kind, expected_aliases=exp_al, actual_aliases=act_al, entity_catalog=meta["entity_catalog"],
            ground_truth_panels=gt,
            probe_specific={k: meta[k] for k in ("agent1_name", "agent2_name", "object_name", "left_container_name", "right_container_name")},
        )
        return new

    def build(self, template: str, variant_index: int, belief: str = "false", mirror: bool = False):
        if belief == "false":
            image, meta = self.build_probe(template, variant_index)
        elif template in SALLY and template != "sally_anne_reality":
            image, meta = self._build_sally_anne_tb(template, variant_index)
        elif template in {"knowledge_belief", "perspectives_differ"}:
            image, meta = self._build_knowledge_tb(template, variant_index)
        else:
            raise ValueError(f"no true-belief version of {template}")
        meta["belief"] = belief
        meta["mirrored"] = bool(mirror)
        if mirror:
            image, meta = mirror_probe(image, meta)
        meta["base_id"] = meta["id"]
        meta["id"] = f"{meta['id']}__{'tb' if belief == 'true' else 'fb'}_{'mirror' if mirror else 'orig'}"
        return image, meta


_LR = re.compile(r"\b(left|right|Left|Right)\b")
_SWAP = {"left": "right", "right": "left", "Left": "Right", "Right": "Left"}


def swap_lr(text: str) -> str:
    return _LR.sub(lambda m: _SWAP[m.group(1)], text)


def mirror_probe(image: Image.Image, meta: Dict) -> Tuple[Image.Image, Dict]:
    """Flip the panels left-right and swap left/right in every text field and answer.

    Each panel is flipped in place (panel order is kept). The verb 'left' does not occur in the mirrored templates'
    texts (checked in tests), so a plain word swap is safe there; the question 'answer ONLY left or right' becomes
    'right or left', which keeps both options.
    """
    w = 200
    out = image.copy()
    for k in range(image.width // w):
        out.paste(ImageOps.mirror(image.crop((k * w, 0, (k + 1) * w, image.height))), (k * w, 0))
    m = dict(meta)
    for key in ("task_prompt", "answer_instruction", "text_narration", "expected"):
        m[key] = swap_lr(str(m[key]))
    for key in ("panel_percept_lines", "full_extra_lines", "expected_aliases", "actual_aliases"):
        m[key] = [swap_lr(str(x)) for x in m[key]]
    m["left_container_name"], m["right_container_name"] = meta["right_container_name"], meta["left_container_name"]
    return out, m


def finalize(probes: List[Dict]) -> None:
    """Add the paper's question_* prompts (A, B_percept, B_full, C, D_*) exactly as the paper builds them."""
    for p in probes:
        p["question_A"] = f"Study this {p['panel_count']}-panel visual sequence. {p['task_prompt']} {p['answer_instruction']}"
        p["scaffold_percept"] = " ".join(p["panel_percept_lines"])
        p["scaffold_full"] = " ".join(list(p["panel_percept_lines"]) + list(p.get("full_extra_lines", [])))
        p["question_C"] = f"{p['text_narration']} {p['task_prompt']} {p['answer_instruction']}"
        p.setdefault("scaffold_auto", "")
    groups: Dict[Tuple, List[Dict]] = {}
    for p in probes:  # mismatch partners come from the same template x belief x mirror cell, as in the paper
        groups.setdefault((p["template"], p.get("belief"), p.get("mirrored")), []).append(p)
    for items in groups.values():
        items.sort(key=lambda p: int(p["variant_index"]))
    by_template_backup = paper.augment_prompts_and_controls
    for items in groups.values():
        by_template_backup(items)
