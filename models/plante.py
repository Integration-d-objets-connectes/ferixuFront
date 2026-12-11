# @author Félix Lachapelle

from datetime import datetime

from pydantic import BaseModel


class Plante(BaseModel):
    """État courant de la plante, renvoyé par GET /api/plantes/{id}.

    Les dates sont en UTC; les convertir à l'heure locale pour l'affichage.
    """

    id: int
    nom: str | None = None
    temperature_c: float | None = None
    humidite_brut: float | None = None
    humidite_pct: float | None = None
    lux: float | None = None
    eau_vide: bool | None = None
    utilisateur_id: int | None = None
    intervalle_arrosage: int = 30
    seuil_humidite: float | None = None
    seuil_luminosite: float | None = None
    duree_arrosage: float | None = None
    automatique: bool | None = None
    dernier_arrosage: datetime | None = None
    arrosages_en_24h: int = 0
    horodatage: datetime | None = None
