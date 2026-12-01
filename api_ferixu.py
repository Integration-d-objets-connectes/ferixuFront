# @author Félix Lachapelle
# @author Claude (coéquipier IA)

"""Appels à l'API FastAPI et formatage commun des valeurs affichées."""

from datetime import datetime
from zoneinfo import ZoneInfo

import httpx
from nicegui import ui
from pydantic import ValidationError

import config

ERREURS_LECTURE = (httpx.HTTPError, ValidationError, ValueError)


async def lire_plante_api(ressource: str = ""):
    """Lit une ressource de la plante configurée dans l'interface.

    Args:
        ressource (str): Suffixe de la route, ex. « /lumiere ». Vide pour la plante.

    Returns:
        Any: Réponse JSON de l'API.
    """
    url = f"{config.API_URL.rstrip('/')}/api/plantes/{config.PLANTE_ID}{ressource}"
    async with httpx.AsyncClient(timeout=5) as client:
        reponse = await client.get(url)
        reponse.raise_for_status()
        return reponse.json()


async def envoyer_api(methode: str, route: str, donnees: dict) -> str | None:
    """Envoie une commande ou une configuration à l'API, qui la publie au Pi.

    Comme dans client-iot du cours : les erreurs sont affichées avec ui.notify.

    Args:
        methode (str): « POST » ou « PUT ».
        route (str): Route de l'API, ex. « /api/commandes ».
        donnees (dict): Corps JSON de la requête.

    Returns:
        str | None: Identifiant de la commande, à comparer avec ferixu/resultat,
            ou None si l'envoi a échoué.
    """
    async with httpx.AsyncClient(timeout=5) as client:
        try:
            reponse = await client.request(
                methode, f"{config.API_URL.rstrip('/')}{route}", json=donnees
            )
            reponse.raise_for_status()
        except httpx.HTTPStatusError as erreur_http:
            detail = erreur_http.response.json().get("detail", "Erreur inconnue")
            # Erreur 422 : Pydantic renvoie une liste d'erreurs, on affiche la première
            if isinstance(detail, list):
                detail = detail[0]["msg"]
            ui.notify(detail, type="negative")
            return None
        except httpx.HTTPError:
            ui.notify("Impossible de contacter l'API", type="negative")
            return None

    # 202 : la commande est partie, mais le Pi ne l'a pas encore appliquée
    return reponse.json()["id"]


def date_locale(
    date: datetime | str | None, format_date: str = config.FORMAT_DATE_HEURE
) -> str:
    """Convertit une date UTC à l'heure locale, au format québécois.

    Args:
        date (datetime | str | None): Date avec fuseau, ou texte ISO 8601 (MQTT).
        format_date (str): Format strftime.

    Returns:
        str: Date locale formatée, ou un tiret si la date est absente.
    """
    if date is None:
        return "—"
    if isinstance(date, str):
        date = datetime.fromisoformat(date)
    return date.astimezone(ZoneInfo(config.FUSEAU_HORAIRE)).strftime(format_date)


def nombre(valeur: float | None) -> str:
    """Formate un nombre sans zéros inutiles, ou un tiret s'il est absent.

    Args:
        valeur (float | None): Valeur à afficher.

    Returns:
        str: Texte affiché.
    """
    return "—" if valeur is None else f"{valeur:g}"
