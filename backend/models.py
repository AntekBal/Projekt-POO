from __future__ import annotations
from pydantic import BaseModel, Field, validator
from datetime import datetime


class WeatherData(BaseModel):
    temperature_c: float = Field(..., description="Temperature in °C")
    pressure_hpa: float = Field(..., description="Pressure in hPa (mean sea level)")
    humidity_percent: float = Field(..., description="Relative humidity in %")

    @validator("temperature_c")
    def temperature_range(cls, v):
        if v < -90 or v > 60:
            raise ValueError("temperature_c out of realistic range (-90..60)")
        return v

    @validator("pressure_hpa")
    def pressure_range(cls, v):
        if v < 300 or v > 1100:
            raise ValueError("pressure_hpa out of realistic range (300..1100)")
        return v

    @validator("humidity_percent")
    def humidity_range(cls, v):
        if v < 0 or v > 100:
            raise ValueError("humidity_percent must be between 0 and 100")
        return v


class AirQualityData(BaseModel):
    pm2_5: float | None = Field(None, description="PM2.5 in µg/m³")
    pm10: float | None = Field(None, description="PM10 in µg/m³")


class CombinedReading(BaseModel):
    timestamp: datetime
    latitude: float
    longitude: float
    weather: WeatherData
    air_quality: AirQualityData
