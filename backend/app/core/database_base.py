"""
Declarative Base — isolated from engine/session creation so tests can import
Base without triggering the async Postgres engine.
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass
