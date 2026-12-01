# @author Félix Lachapelle
# @author Claude (coéquipier IA)

from pydantic import BaseModel, ConfigDict, Field


class Configuration(BaseModel):
    """Configuration envoyée au Pi : mêmes règles que l'API et le Pi (EF24)."""

    model_config = ConfigDict(validate_assignment=True, allow_inf_nan=False)

    humidite_min: float = Field(ge=0, le=100)
    lux_min: float = Field(ge=1, le=200000)
    # EF14 et EF16 : jamais plus de 3 secondes
    duree_arrosage: float = Field(ge=0.1, le=3)
    automatique: bool
