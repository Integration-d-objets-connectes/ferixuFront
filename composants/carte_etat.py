# @author Eric

from nicegui import ui

from api_ferixu import date_locale, nombre

# Couleur du feu tricolore publiée par le Pi -> état du système affiché
ETATS = {
    "vert": ("État normal", "check_circle", "text-green-700"),
    "jaune": ("À surveiller", "warning", "text-amber-600"),
    "rouge": ("Alerte", "error", "text-red-600"),
    "inconnu": ("Données incomplètes", "help", "text-gray-500"),
}


def _formater_duree_lumiere(heures: float | None) -> str:
    """Affiche le cumul du Pi dans une unité adaptée à sa durée."""
    if heures is None:
        return "—"

    minutes, secondes = divmod(round(heures * 3600), 60)
    heures_entieres, minutes = divmod(minutes, 60)
    if heures_entieres:
        return f"{heures_entieres} h {minutes:02d} min"
    if minutes:
        return f"{minutes} min {secondes:02d} s"
    return f"{secondes} s"


def _texte_prochain_arrosage(statut: dict) -> str:
    """Donne l'heure du prochain arrosage automatique, ou la raison de son absence."""
    parametres = statut.get("parametres") or {}
    mesures = statut.get("mesures") or {}
    humidite = (mesures.get("sol") or {}).get("humidite_pct")
    seuil = parametres.get("humidite_min")

    if not parametres.get("automatique"):
        return "Aucun : mode automatique désactivé"
    if statut.get("pompe_active"):
        return "Arrosage en cours"
    if (mesures.get("eau") or {}).get("vide"):
        return "Bloqué : réservoir vide"
    if humidite is None or seuil is None:
        return "En attente d’une lecture du sol"
    if humidite >= seuil:
        return (
            f"Pas nécessaire : sol à {nombre(humidite, decimales=0)} % "
            f"(seuil {nombre(seuil, decimales=0)} %)"
        )
    if statut.get("prochain_auto"):
        return date_locale(statut["prochain_auto"])
    return "À la prochaine lecture du sol"


class CarteEtat(ui.card):
    """État du système (normal ou alerte), de la pompe et de la connexion au broker."""

    def __init__(self) -> None:
        """Crée la carte; les valeurs arrivent avec le premier statut du Pi."""
        super().__init__()
        self.classes("surface feature")
        with self:
            ui.label("État du système").classes("card-heading")
            with ui.row().classes("items-center gap-2"):
                self._icone = ui.icon("help").classes("text-3xl text-gray-500")
                self._label_etat = ui.label("En attente du Pi…").classes("text-xl font-bold")
            self._lignes = {}
            for nom in ("Pompe", "Lumière suffisante aujourd’hui", "Prochain arrosage automatique",
                        "Dernier statut du Pi", "Broker MQTT", "Erreurs"):
                with ui.row().classes("activity-row"):
                    ui.label(nom)
                    self._lignes[nom] = ui.label("—").classes("activity-value")

    def mettre_a_jour(self, statut: dict | None, broker_connecte: bool) -> None:
        """Affiche le dernier statut publié par le Pi sur ferixu/statut.

        Args:
            statut (dict | None): Payload du statut, ou None si rien n'est reçu.
            broker_connecte (bool): État de la connexion de l'application au broker.
        """
        self._lignes["Broker MQTT"].text = "Connecté" if broker_connecte else "Déconnecté"
        if statut is None:
            return

        texte, icone, couleur = ETATS.get(statut.get("couleur"), ETATS["inconnu"])
        self._label_etat.text = texte
        self._icone.name = icone
        self._icone.classes(replace=f"text-3xl {couleur}")

        if statut.get("pompe_active"):
            pompe = "En marche"
        elif statut.get("pompe_disponible"):
            pompe = "Arrêtée"
        else:
            pompe = "Non configurée"
        self._lignes["Pompe"].text = pompe
        self._lignes["Lumière suffisante aujourd’hui"].text = _formater_duree_lumiere(
            statut.get("heures_lumiere")
        )
        self._lignes["Prochain arrosage automatique"].text = _texte_prochain_arrosage(statut)
        self._lignes["Dernier statut du Pi"].text = date_locale(statut.get("horodatage"))
        erreurs = statut.get("erreurs") or {}
        self._lignes["Erreurs"].text = (
            ", ".join(f"{nom} : {message}" for nom, message in erreurs.items()) or "Aucune"
        )
