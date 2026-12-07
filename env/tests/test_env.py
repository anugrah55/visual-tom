"""VisualToM-Gym tests: grading, balance, reward-hacking baselines, and an in-process OpenEnv round trip."""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vtom.core import ALL_TEMPLATES, HELDOUT_TEMPLATES, VisualToMCore, sample_spec  # noqa: E402
from vtom.grading import parse_answer, strict_correct  # noqa: E402


def test_strict_grader_rejects_hedges():
    p = {"answer_kind": "left_right", "expected": "left"}
    assert strict_correct(p, "left")
    assert strict_correct(p, "Left.")
    assert not strict_correct(p, "left or right")
    assert not strict_correct(p, "The object is in the right container, not the left one")
    assert not strict_correct(p, "")
    b = {"answer_kind": "belief_split", "expected": "actually right belief left"}
    assert strict_correct(b, "Actually: right. Belief: left.")
    assert not strict_correct(b, "Actually: left. Belief: right.")
    assert parse_answer("same_different", "same and different") is None


def test_splits_are_disjoint_and_train_excludes_heldout():
    for s in range(1000, 1300):
        assert sample_spec(s, "train")["template"] not in HELDOUT_TEMPLATES
    seen = {sample_spec(s, "eval")["template"] for s in range(900_000, 900_300)}
    assert seen == set(ALL_TEMPLATES)
    for bad in [(10, "train"), (1000, "eval"), (60, "test-paper")]:
        try:
            sample_spec(*bad)
            raise AssertionError(bad)
        except ValueError:
            pass


def test_fixed_answer_policies_score_about_half():
    core = VisualToMCore()
    answers = {"left_right": ["left", "right"], "same_different": ["same", "different"],
               "belief_split": ["Actually: right. Belief: left.", "Actually: right. Belief: right."]}
    totals = collections.Counter(); n = 0
    for s in range(900_000, 900_600):
        o = core.reset(seed=s, split="eval")
        kind = o["info"]["answer_kind"]
        for i, a in enumerate(answers[kind]):
            core.probe, core.done = core.probe, False
            totals[i] += core.step(a)["reward"]
        n += 1
    for i in totals:
        assert 0.25 < totals[i] / n < 0.75, (i, totals[i] / n)


def test_openenv_round_trip():
    from fastapi.testclient import TestClient
    from server.app import app

    c = TestClient(app)
    r = c.post("/reset", json={"seed": 900_123, "split": "eval"}).json()
    obs = r["observation"]
    assert obs["images"] and "panel visual sequence" in obs["text"]
    # OpenEnv's HTTP endpoints are stateless (a fresh environment per request); full episodes run over the
    # WebSocket client (client.py). Here: one full episode through the environment class the server wraps.
    from models import VisualToMAction
    from server.visualtom_environment import VisualToMEnvironment

    env = VisualToMEnvironment()
    o = env.reset(seed=900_123, split="eval", belief="true", mirror=False, template="knowledge_belief")
    assert o.info["belief"] == "true" and not o.done
    o = env.step(VisualToMAction(answer="right"))
    assert o.done and o.reward == 1.0 and o.info["expected"] == "right"
