"""Pydantic models for pyjil.

Provides a simple `Person` model and helper to demonstrate Pydantic usage.
"""
from __future__ import annotations

from pydantic import BaseModel


class Person(BaseModel):
    name: str = "world"
    age: int | None = None


def person_greeting(person: Person) -> str:
    """Return a greeting for a `Person` instance."""
    return f"Hello, {person.name}!"


__all__ = ["Person", "person_greeting"]
