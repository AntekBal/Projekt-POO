from typing import List, Optional
from datetime import datetime
from .models import CombinedReading


class InMemoryRepository:
    def __init__(self):
        self._store: List[CombinedReading] = []

    def add(self, reading: CombinedReading) -> CombinedReading:
        self._store.append(reading)
        return reading

    def list_all(self) -> List[CombinedReading]:
        return list(self._store)

    def get_nearest(self, timestamp: datetime) -> Optional[CombinedReading]:
        if not self._store:
            return None
        best = min(self._store, key=lambda r: abs((r.timestamp - timestamp).total_seconds()))
        return best


_repo_singleton: Optional[InMemoryRepository] = None


def get_repository() -> InMemoryRepository:
    global _repo_singleton
    if _repo_singleton is None:
        _repo_singleton = InMemoryRepository()
    return _repo_singleton
