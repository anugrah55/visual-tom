"""FastAPI app for VisualToM-Gym (HTTP + WebSocket endpoints from OpenEnv)."""

import os

from openenv.core.env_server.http_server import create_app

try:
    from ..models import VisualToMAction, VisualToMObservation
    from .visualtom_environment import VisualToMEnvironment
except ImportError:
    from models import VisualToMAction, VisualToMObservation
    from server.visualtom_environment import VisualToMEnvironment

app = create_app(VisualToMEnvironment, VisualToMAction, VisualToMObservation, env_name="visualtom",
                 max_concurrent_envs=int(os.environ.get("VISUALTOM_MAX_SESSIONS", "64")))


def main(host: str = "0.0.0.0", port: int = 8000):
    import uvicorn

    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser()
    p.add_argument("--port", type=int, default=8000)
    main(port=p.parse_args().port)
