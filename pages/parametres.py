# @author Félix Lachapelle
# @author Claude (coéquipier IA)

"""Configuration du Pi : formulaire validé et configuration appliquée."""

from nicegui import ui

import config
from api_ferixu import ERREURS_LECTURE, date_locale, envoyer_api, lire_plante_api, nombre
from composants import CarteParametres
from layout import mise_en_page
from models import Configuration, Plante
from temps_reel import abonne, notifier_resultats

# Valeurs initiales du Pi (controleur.charger_etat), si rien n'est encore reçu
PARAMETRES_DEFAUT = {"humidite_min": 30, "lux_min": 10000, "duree_arrosage": 3, "automatique": False}


def parametres_appliques() -> dict | None:
    """Renvoie la configuration appliquée par le Pi, reçue par MQTT.

    Returns:
        dict | None: Message de ferixu/configuration (retenu), sinon les
            paramètres du dernier statut, sinon None.
    """
    configuration = abonne.dernier(config.TOPIC_CONFIGURATION)
    if configuration is not None:
        return configuration
    statut = abonne.dernier(config.TOPIC_STATUT)
    return statut.get("parametres") if statut else None


def creer_page():
    @ui.page("/parametres")
    async def page():
        with mise_en_page("Paramètres"):
            parametres = dict(PARAMETRES_DEFAUT)
            try:
                plante = Plante.model_validate(await lire_plante_api())
                if plante.seuil_humidite is not None:
                    parametres["humidite_min"] = plante.seuil_humidite
                if plante.seuil_luminosite is not None:
                    parametres["lux_min"] = plante.seuil_luminosite
            except ERREURS_LECTURE:
                pass
            parametres.update(parametres_appliques() or {})

            commandes_en_attente: set[str] = set()

            async def envoyer_configuration(configuration: Configuration) -> None:
                """Envoie la configuration à l'API, qui la publie au Pi via le broker."""
                identifiant = await envoyer_api(
                    "PUT", "/api/configuration", configuration.model_dump()
                )
                if identifiant:
                    commandes_en_attente.add(identifiant)
                    ui.notify("Configuration envoyée au Pi", type="info")

            with ui.element("section").classes("section"):
                with ui.element("div").classes("history-grid"):
                    CarteParametres(parametres, action_sur_envoi=envoyer_configuration)

                    with ui.card().classes("surface feature"):
                        ui.label("Configuration appliquée par le Pi").classes("card-heading")
                        lignes = {}
                        for cle, libelle in [
                            ("humidite_min", "Seuil minimal d’humidité (%)"),
                            ("lux_min", "Seuil de luminosité (lux)"),
                            ("duree_arrosage", "Durée d’un arrosage (s)"),
                            ("automatique", "Arrosage automatique"),
                            ("horodatage", "Appliquée le"),
                        ]:
                            with ui.row().classes("activity-row"):
                                ui.label(libelle)
                                lignes[cle] = ui.label("—").classes("activity-value")

            def rafraichir() -> None:
                """Affiche la configuration réellement appliquée par le Pi."""
                notifier_resultats(commandes_en_attente)
                appliques = parametres_appliques()
                if appliques is None:
                    return
                lignes["humidite_min"].text = nombre(appliques.get("humidite_min"))
                lignes["lux_min"].text = nombre(appliques.get("lux_min"))
                lignes["duree_arrosage"].text = nombre(appliques.get("duree_arrosage"))
                lignes["automatique"].text = "Activé" if appliques.get("automatique") else "Désactivé"
                lignes["horodatage"].text = date_locale(appliques.get("horodatage"))

            rafraichir()
            ui.timer(config.PERIODE_RAFRAICHISSEMENT, rafraichir)
