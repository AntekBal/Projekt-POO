from fastapi import FastAPI
from .controllers import router

app = FastAPI(title="Air Readings API")

app.include_router(router)
