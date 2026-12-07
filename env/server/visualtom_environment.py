"""OpenEnv adapter around :class:`vtom.core.VisualToMCore`."""

from typing import Optional
from uuid import uuid4

from openenv.core.env_server.interfaces import Environment
from openenv.core.env_server.types import State

try:
    from ..models import VisualToMAction, VisualToMObservation
    from ..vtom.core import VisualToMCore
except ImportError:
    from models import VisualToMAction, VisualToMObservation
    from vtom.core import VisualToMCore


class VisualToMEnvironment(Environment):
    """Visual false-belief / true-belief questions rendered with the paper's generator, graded exactly.

    reset(seed=None, split="train", template=None, belief=None, mirror=None, condition="A")
        split      train | eval | test-paper   (disjoint seed ranges; test-paper = the paper's own variants 0-49)
        template   sally_anne_belief | sally_anne_search | reality_vs_belief | knowledge_belief |
                   perspectives_differ | sally_anne_reality   (train excludes sally_anne_search, perspectives_differ)
        belief     false | true   (protagonist absent for / present at the move)
        mirror     left/right flipped
        condition  A (image only) | B_percept (image + the paper's perceptual scaffold)
    step(VisualToMAction(answer=...))  -> reward 1.0 if correct else 0.0; the episode ends.
    """

    SUPPORTS_CONCURRENT_SESSIONS: bool = True

    def __init__(self):
        self.core = VisualToMCore()
        self._state = State(episode_id=str(uuid4()), step_count=0)

    def reset(self, seed: Optional[int] = None, episode_id: Optional[str] = None, split: str = "train",
              template: Optional[str] = None, belief: Optional[str] = None, mirror: Optional[bool] = None,
              condition: str = "A") -> VisualToMObservation:
        self._state = State(episode_id=episode_id or str(uuid4()), step_count=0)
        o = self.core.reset(seed=seed, split=split, template=template, belief=belief, mirror=mirror, condition=condition)
        return VisualToMObservation(text=o["text"], images=o["images"], info=o["info"], done=False, reward=0.0)

    def step(self, action: VisualToMAction) -> VisualToMObservation:  # type: ignore[override]
        self._state.step_count += 1
        o = self.core.step(action.answer)
        return VisualToMObservation(text=o["text"], images=o["images"], info=o["info"], done=o["done"], reward=o["reward"])

    @property
    def state(self) -> State:
        return self._state

    def close(self):
        self.core.close()
