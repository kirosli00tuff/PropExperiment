"""The local API of the native app.

One FastAPI process on 127.0.0.1 that adds no engine and no rule: everything that runs a strategy, appends to
the ledger or touches git goes through pfb.dash.actions (the one writer and spawner, children through the pfb
CLI); everything read-only calls pfb.app, pfb.dash.data and pfb.dash.windows in process. Start it with `pfb
app` (browser) or `python -P -m pfb.api` (the desktop shell: token on stdin).
"""

from pfb.api.server import create_app

__all__ = ["create_app"]
