# @author Félix Lachapelle
# @author Claude (coéquipier IA)

"""Ceci est le fichier de configuration centrale de l'application client"""

import os
from pathlib import Path

from dotenv import load_dotenv

RACINE = Path(__file__).resolve().parent
load_dotenv(RACINE / ".env")


def _lecture_env(nom: str) -> str:
    """Lit une variable d'environnement obligatoire.

    Args:
        nom (str): Nom de la variable dans le fichier .env.

    Raises:
        RuntimeError: Si la variable est absente ou vide.

    Returns:
        str: Valeur de la variable.
    """
    valeur = os.getenv(nom)
    if not valeur:
        raise RuntimeError(f"Variable d'environnement manquante : {nom}")

    return valeur


# ---- API ---- #
API_URL = _lecture_env("API_URL")
API_CLE = _lecture_env("API_CLE")
# Identifiant de la plante affichée (PLANTE_ID du Pi)
PLANTE_ID = int(os.getenv("PLANTE_ID", "1"))

# ---- Broker MQTT (EMQX) : temps réel et notifications ---- #
MQTT_HOTE = _lecture_env("MQTT_HOTE")
MQTT_PORT = int(_lecture_env("MQTT_PORT"))
MQTT_UTILISATEUR = _lecture_env("MQTT_UTILISATEUR")
MQTT_MOT_DE_PASSE = _lecture_env("MQTT_MOT_DE_PASSE")
MQTT_CERTIFICAT_CA = RACINE / "emqxsl-ca.crt"

# ---- Topics (doivent correspondre à ceux du config.py du Pi) ---- #
# Statut complet (mesures, état du feu, pompe, paramètres), publié par le Pi
TOPIC_STATUT = "ferixu/statut"
# Réponse du Pi à chaque commande, avec l'id renvoyé par l'API
TOPIC_RESULTAT = "ferixu/resultat"
# Configuration réellement appliquée par le Pi (message retenu)
TOPIC_CONFIGURATION = "ferixu/configuration"

# Fréquence de rafraîchissement de l'interface à partir des messages reçus (s)
PERIODE_RAFRAICHISSEMENT = 2

# ---- Affichage ---- #
# Les dates de l'API sont en UTC : elles sont converties à cette heure locale.
FUSEAU_HORAIRE = "America/Toronto"
# Format québécois de la vitrine linguistique : 2026-12-08 14 h 30
FORMAT_DATE_HEURE = "%Y-%m-%d %H h %M"

# ---- Authentification ---- #
# Signe le cookie de session de NiceGUI (app.storage.user)
STORAGE_SECRET = _lecture_env("STORAGE_SECRET")
FICHIER_UTILISATEURS = RACINE / _lecture_env("FICHIER_UTILISATEURS")