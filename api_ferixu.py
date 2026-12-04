# @author Félix Lachapelle
# @author Claude (coéquipier IA)

"""Appels à l'API FastAPI et formatage commun des valeurs affichées."""

from datetime import datetime
from logging import getLogger
from zoneinfo import ZoneInfo

import httpx
from nicegui import ui
from pydantic import ValidationError

import config

ERREURS_LECTURE = (httpx.HTTPError, ValidationError, ValueError)
JOURNAL = getLogger("uvicorn.error").getChild(__name__)
# Clé exigée par l'API sur chaque requête (voir verifier_cle dans l'API)
ENTETES_API = {"X-API-Key": config.API_CLE}


async def lire_plante_api(ressource: str = ""):
    """Lit une ressource de la plante configurée dans l'interface.

    Args:
        ressource (str): Suffixe de la route, ex. « /lumiere ». Vide pour la plante.

    Returns:
        Any: Réponse JSON de l'API.
    """
    url = f"{config.API_URL.rstrip('/')}/api/plantes/{config.PLANTE_ID}{ressource}"
    async with httpx.AsyncClient(timeout=5, headers=ENTETES_API) as client:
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
    JOURNAL.info("Appel FastAPI %s %s", methode, route)
    async with httpx.AsyncClient(timeout=5, headers=ENTETES_API) as client:
        try:
            reponse = await client.request(
                methode, f"{config.API_URL.rstrip('/')}{route}", json=donnees
            )
            reponse.raise_for_status()
        except httpx.HTTPStatusError as erreur_http:
            statut = erreur_http.response.status_code
            detail = f"L’API a refusé la requête (HTTP {statut})."
            try:
                corps = erreur_http.response.json()
            except ValueError:
                corps = {}
            if isinstance(corps, dict):
                erreur = corps.get("detail")
                if isinstance(erreur, str):
                    detail = f"{erreur} (HTTP {statut})"
                elif isinstance(erreur, list) and erreur and isinstance(erreur[0], dict):
                    detail = erreur[0].get("msg") or detail
            JOURNAL.warning("FastAPI %s %s → HTTP %s", methode, route, statut)
            ui.notify(detail, type="negative")
            return None
        except httpx.RequestError as erreur:
            JOURNAL.warning("FastAPI %s %s : %s", methode, route, type(erreur).__name__)
            ui.notify("Impossible de contacter l'API", type="negative")
            return None

    # 202 : la commande est partie, mais le Pi ne l'a pas encore appliquée
    try:
        corps = reponse.json()
    except ValueError:
        corps = {}
    identifiant = corps.get("id") if isinstance(corps, dict) else None
    if isinstance(identifiant, str) and identifiant:
        return identifiant
    JOURNAL.warning("FastAPI %s %s : réponse sans identifiant de commande", methode, route)
    ui.notify("L’API n’a pas renvoyé d’identifiant de commande.", type="negative")
    return None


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


def nombre(valeur: float | None, *, decimales: int | None = None) -> str:
    """Formate un nombre, ou affiche un tiret si la valeur est absente.

    Args:
        valeur (float | None): Valeur à afficher.
        decimales (int | None): Précision fixe au format québécois. Sans
            précision explicite, le format compact est utilisé.

    Returns:
        str: Texte affiché.
    """
    if valeur is None:
        return "—"
    if decimales is None:
        return f"{valeur:g}"
    return f"{valeur:,.{decimales}f}".replace(",", "\u202f").replace(".", ",")
