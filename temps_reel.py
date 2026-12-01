# @author Félix Lachapelle
# @author Claude (coéquipier IA)

"""Abonné MQTT partagé par toutes les pages et suivi des réponses du Pi."""

from time import monotonic

from nicegui import ui

import config
from reception_donnees import AbonneMQTT

# Une seule connexion au broker pour toute l'application (démarrée dans main.py)
abonne = AbonneMQTT(
    "ferixu-client",
    [config.TOPIC_STATUT, config.TOPIC_RESULTAT, config.TOPIC_CONFIGURATION],
)

DELAI_CONFIRMATION = 30


def suivre_commande(commandes_en_attente: dict[str, float], identifiant: str) -> None:
    """Note l’échéance à laquelle la page signale une réponse manquante."""
    commandes_en_attente[identifiant] = monotonic() + DELAI_CONFIRMATION


def notifier_resultats(commandes_en_attente: dict[str, float]) -> None:
    """Affiche chaque réponse du Pi ou signale que son délai est écoulé."""
    maintenant = monotonic()
    for identifiant, echeance in tuple(commandes_en_attente.items()):
        resultat = abonne.resultat(identifiant)
        if resultat is not None:
            del commandes_en_attente[identifiant]
            type_notification = "positive" if resultat.get("succes") else "negative"
            ui.notify(f"Pi : {resultat.get('message')}", type=type_notification)
        elif maintenant >= echeance:
            del commandes_en_attente[identifiant]
            ui.notify("Le Pi n’a pas confirmé la commande.", type="warning")
