# @author Félix Lachapelle

from datetime import datetime

from pydantic import BaseModel


class Arrosage(BaseModel):
    """Un arrosage, renvoyé par GET /api/plantes/{id}/arrosages."""

    plante_id: int
    horodatage: datetime
    auto: bool
    mode: str | None = None
