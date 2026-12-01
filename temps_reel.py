# @author Félix Lachapelle
# @author Claude (coéquipier IA)

"""Abonné MQTT partagé par toutes les pages et suivi des réponses du Pi."""

from nicegui import ui

import config
from reception_donnees import AbonneMQTT

# Une seule connexion au broker pour toute l'application (démarrée dans main.py)
abonne = AbonneMQTT(
    "ferixu-client",
    [config.TOPIC_STATUT, config.TOPIC_RESULTAT, config.TOPIC_CONFIGURATION],
)


def notifier_resultats(commandes_en_attente: set[str]) -> None:
    """Affiche la réponse du Pi à une commande envoyée depuis cette page.

    À appeler dans un ui.timer : compare l'id du dernier ferixu/resultat avec les
    commandes envoyées par l'utilisateur de la page.

    Args:
        commandes_en_attente (set[str]): Identifiants renvoyés par l'API.
    """
    resultat = abonne.dernier(config.TOPIC_RESULTAT)
    if resultat is None or resultat.get("id") not in commandes_en_attente:
        return

    commandes_en_attente.discard(resultat["id"])
    if resultat.get("succes"):
        ui.notify(f"Pi : {resultat.get('message')}", type="positive")
    else:
        ui.notify(f"Pi : {resultat.get('message')}", type="negative")
