# @author Félix Lachapelle
# @author Claude (coéquipier IA)

from nicegui import ui


class CarteMesure(ui.card):
    """Affiche une mesure avec son unité, mise à jour en temps réel."""

    def __init__(self, titre: str, icone: str, valeur: str = "—", unite: str = "") -> None:
        """Crée la carte avec sa valeur initiale.

        Args:
            titre (str): Nom de la mesure.
            icone (str): Icône Material affichée.
            valeur (str): Valeur initiale déjà formatée.
            unite (str): Unité affichée après la valeur.
        """
        super().__init__()
        self.classes("surface metric")
        with self:
            ui.icon(icone).classes("metric-icon")
            ui.label(titre).classes("metric-title")
            with ui.row().classes("metric-value items-baseline gap-2"):
                self._label_valeur = ui.label().classes("word" if not unite else "")
                self._label_unite = ui.label(unite).classes("unit")
        self.mettre_a_jour(valeur)

    def mettre_a_jour(self, valeur: str) -> None:
        """Remplace la valeur affichée; l'unité est cachée sans valeur.

        Args:
            valeur (str): Nouvelle valeur déjà formatée.
        """
        self._label_valeur.text = valeur
        self._label_unite.set_visibility(bool(self._label_unite.text) and valeur != "—")
