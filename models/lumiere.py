# @author Eric

from datetime import datetime

from pydantic import BaseModel


class Lumiere(BaseModel):
    """Une mesure de lumière, renvoyée par GET /api/plantes/{id}/lumiere."""

    horodatage: datetime
    lux: float
    plante_id: int | None = None
