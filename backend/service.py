from datetime import datetime
from .models import CombinedReading
from .repository import InMemoryRepository, get_repository


class ReadingService:
    def __init__(self, repo: InMemoryRepository):
        self._repo = repo

    def save_reading(self, reading: CombinedReading) -> CombinedReading:
        # business rules could be expanded here; model validation already applied
        return self._repo.add(reading)

    def find_nearest(self, timestamp: datetime) -> CombinedReading | None:
        return self._repo.get_nearest(timestamp)


_service_singleton: ReadingService | None = None


def get_service() -> ReadingService:
    global _service_singleton
    if _service_singleton is None:
        _service_singleton = ReadingService(get_repository())
    return _service_singleton
