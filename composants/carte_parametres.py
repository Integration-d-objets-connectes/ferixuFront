# @author Félix Lachapelle
# @author Claude (coéquipier IA)

from collections.abc import Awaitable, Callable

from nicegui import ui
from pydantic import ValidationError

from models import Configuration


class CarteParametres(ui.card):
    """Formulaire de configuration envoyé au Pi (EF15, EF24), comme CarteSeuil du cours."""

    def __init__(
        self,
        parametres: dict,
        action_sur_envoi: Callable[[Configuration], Awaitable[None]],
    ) -> None:
        """Crée le formulaire, prérempli avec la configuration appliquée.

        Args:
            parametres (dict): humidite_min, lux_min, duree_arrosage et automatique.
            action_sur_envoi (Callable[[Configuration], Awaitable[None]]): Fonction
                appelée avec la configuration validée.
        """
        super().__init__()
        self.classes("surface feature")
        self._action_sur_envoi = action_sur_envoi
        with self:
            ui.label("Modifier la configuration").classes("card-heading")
            # Validation côté client : message affiché sous le champ
            self._humidite = ui.number(
                "Seuil minimal d'humidité (%)",
                value=parametres.get("humidite_min"),
                step=1,
                validation={
                    "Le seuil doit être entre 0 et 100 %": lambda v: v is not None and 0 <= v <= 100
                },
            )
            self._lux = ui.number(
                "Seuil de lumière suffisante (lux)",
                value=parametres.get("lux_min"),
                step=100,
                validation={
                    "Le seuil doit être entre 1 et 200 000 lux": lambda v: (
                        v is not None and 1 <= v <= 200000
                    )
                },
            )
            self._duree = ui.number(
                "Durée d'un arrosage (s)",
                value=parametres.get("duree_arrosage"),
                step=0.5,
                validation={
                    "La durée doit être entre 0,1 et 3 s": lambda v: v is not None and 0.1 <= v <= 3
                },
            )
            self._automatique = ui.switch(
                "Arrosage automatique", value=bool(parametres.get("automatique"))
            )
            ui.button("Envoyer au Pi", icon="send", on_click=self._envoyer)

    async def _envoyer(self) -> None:
        """Valide le formulaire, puis transmet la configuration à la page."""
        champs = (self._humidite, self._lux, self._duree)
        # all() sur une liste : valider chaque champ pour afficher tous les messages
        if not all([champ.validate() for champ in champs]):
            return
        try:
            configuration = Configuration(
                humidite_min=float(self._humidite.value),
                lux_min=float(self._lux.value),
                duree_arrosage=float(self._duree.value),
                automatique=bool(self._automatique.value),
            )
        except ValidationError as erreur:
            ui.notify(erreur.errors()[0]["msg"], type="negative")
            return
        await self._action_sur_envoi(configuration)
