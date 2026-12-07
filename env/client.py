"""VisualToM-Gym client (persistent WebSocket session to a VisualToM-Gym server)."""

from typing import Dict

from openenv.core import EnvClient
from openenv.core.client_types import StepResult
from openenv.core.env_server.types import State

from .models import VisualToMAction, VisualToMObservation


class VisualToMEnv(EnvClient[VisualToMAction, VisualToMObservation, State]):
    """
    >>> with VisualToMEnv(base_url="http://localhost:8000").sync() as env:
    ...     r = env.reset(seed=900001, split="eval")
    ...     r = env.step(VisualToMAction(answer="left"))
    ...     r.reward, r.observation.info["expected"]
    """

    def _step_payload(self, action: VisualToMAction) -> Dict:
        return {"answer": action.answer}

    def _parse_result(self, payload: Dict) -> StepResult[VisualToMObservation]:
        o = payload.get("observation", {})
        obs = VisualToMObservation(text=o.get("text", ""), images=o.get("images", []), info=o.get("info", {}),
                                   done=payload.get("done", False), reward=payload.get("reward"),
                                   metadata=o.get("metadata", {}))
        return StepResult(observation=obs, reward=payload.get("reward"), done=payload.get("done", False))

    def _parse_state(self, payload: Dict) -> State:
        return State(**payload)
