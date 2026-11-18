"""
CASE STORE  (owner: Person B)
In-memory for now. Swap for SQLite/Postgres keeping the same function signatures,
so nothing else has to change.
"""
from typing import Optional

from shared.schemas import Case

_CASES: dict[str, Case] = {}


def save(case: Case) -> Case:
    _CASES[case.id] = case
    return case


def get(case_id: str) -> Optional[Case]:
    return _CASES.get(case_id)


def list_all() -> list[Case]:
    return sorted(_CASES.values(), key=lambda c: c.created_at, reverse=True)
