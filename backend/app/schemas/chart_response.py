from pydantic import BaseModel


class PlanetPlacement(BaseModel):
    sign: str
    house: str

class ChartData(BaseModel):
    sun: PlanetPlacement
    moon: PlanetPlacement
    ascendant: str
    latitude: float
    longitude: float
    timezone: str

class ChartResponse(BaseModel):
    success: bool
    error: str | None
    data: ChartData | None




