# @author Félix Lachapelle
# @author Claude (coéquipier IA)

"""Configuration du Pi : formulaire validé et configuration appliquée."""

from nicegui import ui

import config
from api_ferixu import ERREURS_LECTURE, date_locale, envoyer_api, lire_plante_api, nombre
from composants import CarteParametres
from layout import mise_en_page
from models import Configuration, Plante
from temps_reel import abonne, notifier_resultats, suivre_commande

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
    """Enregistre la page /parametres."""
    @ui.page("/parametres")
    async def page():
        """Affiche le formulaire de configuration et la configuration appliquée par le Pi."""
        with mise_en_page("Paramètres"):
            parametres = {}
            try:
                plante = Plante.model_validate(await lire_plante_api())
                parametres = {
                    "humidite_min": plante.seuil_humidite,
                    "lux_min": plante.seuil_luminosite,
                    "duree_arrosage": plante.duree_arrosage,
                    "automatique": plante.automatique,
                }
            except ERREURS_LECTURE:
                pass
            parametres.update(parametres_appliques() or {})

            commandes_en_attente: dict[str, float] = {}

            async def envoyer_configuration(configuration: Configuration) -> None:
                """Envoie la configuration à l'API, qui la publie au Pi via le broker."""
                identifiant = await envoyer_api(
                    "PUT", "/api/configuration", configuration.model_dump()
                )
                if identifiant:
                    suivre_commande(commandes_en_attente, identifiant)
                    ui.notify("Configuration acceptée par l’API. En attente du Pi.", type="info")

            with ui.element("section").classes("section"):
                with ui.element("div").classes("history-grid"):
                    formulaire = CarteParametres(parametres, action_sur_envoi=envoyer_configuration)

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
                formulaire.completer_champs_vides(appliques)
                lignes["humidite_min"].text = nombre(appliques.get("humidite_min"))
                lignes["lux_min"].text = nombre(appliques.get("lux_min"))
                lignes["duree_arrosage"].text = nombre(appliques.get("duree_arrosage"))
                lignes["automatique"].text = {
                    True: "Activé", False: "Désactivé", None: "—"
                }[appliques.get("automatique")]
                lignes["horodatage"].text = date_locale(appliques.get("horodatage"))

            rafraichir()
            ui.timer(config.PERIODE_RAFRAICHISSEMENT, rafraichir)
