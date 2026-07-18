"""
FastAPI dependency providers.

Routes declare these as Depends() injections so they never
instantiate repositories directly — making them trivially testable.
"""
from __future__ import annotations

from functools import lru_cache

from repository.db import get_engine
from repository.results_repo import ResultsRepository
from repository.submissions_repo import SubmissionsRepository


@lru_cache(maxsize=1)
def get_submissions_repo() -> SubmissionsRepository:
    return SubmissionsRepository(engine=get_engine())


@lru_cache(maxsize=1)
def get_results_repo() -> ResultsRepository:
    return ResultsRepository(engine=get_engine())
