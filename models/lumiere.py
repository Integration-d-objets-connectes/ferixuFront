from datetime import datetime

from pydantic import BaseModel


class Lumiere(BaseModel):
    """Une mesure de lumière, renvoyée par GET /api/plantes/{id}/lumiere."""

    plante_id: int
    horodatage: datetime
    lux: float
