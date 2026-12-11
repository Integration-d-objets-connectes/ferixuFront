# @author Félix Lachapelle

from datetime import datetime

from pydantic import BaseModel


class TemperatureHumidite(BaseModel):
    """Une mesure du sol, renvoyée par GET /api/plantes/{id}/temperature-humidite."""

    horodatage: datetime
    temperature_c: float
    humidite_brut: float
    humidite_pct: float | None = None
    plante_id: int | None = None
