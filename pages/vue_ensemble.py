# @author Félix Lachapelle
# @author Eric

"""Tableau de bord : état du système en temps réel (MQTT) et pilotage manuel."""

from nicegui import ui

import config
from api_ferixu import ERREURS_LECTURE, date_locale, envoyer_api, lire_plante_api, nombre
from composants import CarteCommandes, CarteEtat, CarteMesure
from layout import mise_en_page
from models import Plante
from temps_reel import abonne, notifier_resultats, suivre_commande

RESERVOIR = {True: "Vide", False: "Suffisant", None: "—"}


def creer_page():
    """Enregistre la page d'accueil /."""
    @ui.page("/")
    async def page():
        """Affiche les dernières mesures, l'état du système, les commandes et l'arrosage."""
        with mise_en_page("Vue d’ensemble"):
            # Dernier état enregistré (API), remplacé ensuite par le temps réel (MQTT)
            try:
                plante = Plante.model_validate(await lire_plante_api())
            except ERREURS_LECTURE:
                plante = Plante(id=config.PLANTE_ID)
                ui.notify("Impossible de charger les données depuis l’API.", type="warning")
                arrosages_en_24h = "—"
            else:
                arrosages_en_24h = str(plante.arrosages_en_24h)

            commandes_en_attente: dict[str, float] = {}
            # Dernière couleur vue, pour notifier seulement au passage en alerte
            etat_page = {"couleur": None}

            with ui.element("section").classes("section"):
                with ui.row().classes("section-title"):
                    ui.label(plante.nom or "Dernières mesures").classes("section-heading")
                    label_maj = ui.label(
                        f"Dernière mise à jour · {date_locale(plante.horodatage)}"
                    ).classes("subtle")
                with ui.element("div").classes("metrics"):
                    carte_humidite = CarteMesure(
                        "Humidité du sol", "water_drop",
                        nombre(plante.humidite_pct, decimales=0), "%",
                    )
                    carte_temperature = CarteMesure(
                        "Température du sol", "device_thermostat",
                        nombre(plante.temperature_c, decimales=1), "°C",
                    )
                    carte_lux = CarteMesure(
                        "Luminosité", "light_mode", nombre(plante.lux, decimales=0), "lux"
                    )
                    carte_reservoir = CarteMesure("Réservoir", "water", RESERVOIR[plante.eau_vide])

            with ui.element("section").classes("section"):
                with ui.element("div").classes("history-grid"):
                    carte_etat = CarteEtat()

                    async def envoyer_commande(action: str) -> None:
                        """Envoie la commande à l'API et attend la réponse du Pi."""
                        ui.notify("Envoi de la commande…", type="info", timeout=1500)
                        identifiant = await envoyer_api("POST", "/api/commandes", {"action": action})
                        if identifiant:
                            suivre_commande(commandes_en_attente, identifiant)
                            ui.notify("Commande acceptée par l’API. En attente du Pi.", type="info")

                    CarteCommandes(action_sur_envoi=envoyer_commande)

                with ui.card().classes("surface feature"):
                    ui.label("Arrosage").classes("card-heading")
                    with ui.row().classes("activity-row"):
                        ui.label("Dernier arrosage")
                        label_arrosage = ui.label(date_locale(plante.dernier_arrosage)).classes(
                            "activity-value"
                        )
                    with ui.row().classes("activity-row"):
                        ui.label("Arrosages dans les dernières 24 h")
                        label_24h = ui.label(arrosages_en_24h).classes(
                            "activity-value"
                        )

            def rafraichir() -> None:
                """Met à jour la page avec le dernier statut reçu du broker."""
                notifier_resultats(commandes_en_attente)
                statut = abonne.dernier(config.TOPIC_STATUT)
                carte_etat.mettre_a_jour(statut, abonne.est_connecte())
                if statut is None:
                    return

                mesures = statut.get("mesures", {})
                sol = mesures.get("sol", {})
                carte_humidite.mettre_a_jour(nombre(sol.get("humidite_pct"), decimales=0))
                carte_temperature.mettre_a_jour(nombre(sol.get("temperature_c"), decimales=1))
                carte_lux.mettre_a_jour(nombre(mesures.get("lumiere", {}).get("lux"), decimales=0))
                carte_reservoir.mettre_a_jour(RESERVOIR[mesures.get("eau", {}).get("vide")])
                label_maj.text = f"Dernière mise à jour · {date_locale(statut.get('horodatage'))}"
                dernier = statut.get("dernier_arrosage") or {}
                label_arrosage.text = date_locale(dernier.get("horodatage"))
                label_24h.text = nombre(statut.get("arrosages_en_24h"))

                # Notification d'Eric : passage en état d'alerte (feu rouge).
                # Celle de Félix (réponse du Pi aux commandes) est dans temps_reel.py.
                couleur = statut.get("couleur")
                if couleur == "rouge" and etat_page["couleur"] not in (None, "rouge"):
                    ui.notify(
                        "Alerte : sol trop sec, réservoir vide ou manque de lumière",
                        type="warning",
                    )
                etat_page["couleur"] = couleur

            rafraichir()
            ui.timer(config.PERIODE_RAFRAICHISSEMENT, rafraichir)
