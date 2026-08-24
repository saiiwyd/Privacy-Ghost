"""Privacy Ghost backend package.

Layered intentionally:

    settings.py    runtime config (env-driven, no module-level side effects)
    catalog.py     service catalog loader + validator (no DB, no network)
    submission.py  pure request assembly + correlation IDs (no I/O)
    mailer.py      I/O boundary — dry-run by default
    models.py      SQLAlchemy ORM
    db.py          engine + session
    api.py         FastAPI routes (thin; orchestrates above)

Anything that emits real mail, talks to a DB, or hits a network goes through
mailer.py, db.py, or an explicit dependency injected into api.py. This keeps
the threat-model-sensitive operations in known places.
"""

__version__ = "0.1.0"
