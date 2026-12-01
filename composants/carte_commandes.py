# @author Félix Lachapelle
# @author Claude (coéquipier IA)

from collections.abc import Awaitable, Callable
from functools import partial

from nicegui import ui

# Actions acceptées par POST /api/commandes et par le contrôleur du Pi
ACTIONS = {
    "arroser": ("Arroser maintenant", "water_drop"),
    "tester_pompe": ("Tester la pompe", "build"),
    "tester_feu": ("Tester le feu", "traffic"),
}


class CarteCommandes(ui.card):
    """Pilotage manuel des actionneurs (EF14, EF16, EF17)."""

    def __init__(self, action_sur_envoi: Callable[[str], Awaitable[None]]) -> None:
        """Crée un bouton par commande manuelle.

        Args:
            action_sur_envoi (Callable[[str], Awaitable[None]]): Fonction appelée
                avec l'action choisie (arroser, tester_pompe ou tester_feu).
        """
        super().__init__()
        self.classes("surface feature")
        self._action_sur_envoi = action_sur_envoi
        with self:
            ui.label("Pilotage manuel").classes("card-heading")
            ui.label("Le Pi refuse l'arrosage si le réservoir est vide.").classes("subtle")
            with ui.row().classes("gap-2"):
                for action, (texte, icone) in ACTIONS.items():
                    ui.button(
                        texte, icon=icone, on_click=partial(self._action_sur_envoi, action)
                    )
