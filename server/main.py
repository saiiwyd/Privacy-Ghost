"""Privacy Ghost API entrypoint.

Run locally:
    cd server
    uvicorn main:app --reload

All real wiring lives in privacy_ghost.api.create_app — this module is just
the WSGI/ASGI anchor that uvicorn expects.
"""

from privacy_ghost.api import create_app

app = create_app()
