from fastapi import APIRouter, Depends, HTTPException, Query
from datetime import datetime
from .models import CombinedReading
from .service import get_service, ReadingService

router = APIRouter()


class ReadingsView:
    async def create(self, payload: CombinedReading, service: ReadingService = Depends(get_service)) -> CombinedReading:
        saved = service.save_reading(payload)
        return saved

    async def nearest(self, timestamp: str = Query(..., description="ISO timestamp e.g. 2026-06-01T12:00:00"), service: ReadingService = Depends(get_service)) -> CombinedReading:
        try:
            ts = datetime.fromisoformat(timestamp)
        except Exception:
            raise HTTPException(status_code=400, detail="timestamp must be ISO format")
        found = service.find_nearest(ts)
        if found is None:
            raise HTTPException(status_code=404, detail="no readings available")
        return found


_view = ReadingsView()
router.add_api_route("/readings", _view.create, methods=["POST"], response_model=CombinedReading)
router.add_api_route("/readings/nearest", _view.nearest, methods=["GET"], response_model=CombinedReading)
