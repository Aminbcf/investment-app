"""Default ASGI app instance for `uvicorn investment_agent.api.server:app`."""

from investment_agent.api.app import create_app

app = create_app()
