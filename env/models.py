"""Action / observation types for VisualToM-Gym (OpenEnv)."""

from typing import Any, Dict, List

from openenv.core.env_server.types import Action, Observation
from pydantic import Field


class VisualToMAction(Action):
    """The agent's answer, e.g. "left", "same" or "Actually: right. Belief: left."."""

    answer: str = Field(..., description="Answer text; graded strictly (hedges like 'left or right' score 0)")


class VisualToMObservation(Observation):
    """The question (and on reset the multi-panel image as base64 PNG); after the answer, the grade."""

    text: str = Field(default="", description="Question on reset; 'correct' / 'incorrect' after the answer")
    images: List[str] = Field(default_factory=list, description="Base64-encoded PNG images")
    info: Dict[str, Any] = Field(default_factory=dict, description="Episode spec; expected answer only once done")
