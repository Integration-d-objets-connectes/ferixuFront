# @author Félix Lachapelle
# @author Eric

"""Page Historique : graphiques alimentés par l'historique MongoDB, lu par l'API."""


import asyncio

from nicegui import ui
from pydantic import TypeAdapter

from api_ferixu import ERREURS_LECTURE, date_locale, lire_plante_api
from layout import mise_en_page
from models import Lumiere, TemperatureHumidite


def creer_page():
    """Enregistre la page /historique."""
    @ui.page('/historique')
    async def page():
        """Affiche les graphiques du sol et de la luminosité à partir de l'historique de l'API."""
        with mise_en_page('Historique'):
            try:
                donnees_sol, donnees_lumiere = await asyncio.gather(
                    lire_plante_api('/temperature-humidite'),
                    lire_plante_api('/lumiere'),
                )
                sol = TypeAdapter(list[TemperatureHumidite]).validate_python(donnees_sol)
                lumiere = TypeAdapter(list[Lumiere]).validate_python(donnees_lumiere)
            except ERREURS_LECTURE:
                ui.label('Impossible de charger l’historique des mesures.')
                return

            with ui.element('section').classes('section'):
                ui.label('Historique des mesures').classes('section-heading section-title')
                with ui.element('div').classes('history-grid'):
                    # Graphique de Félix : humidité et température du sol, deux axes (EF19)
                    with ui.card().classes('surface history-card'):
                        ui.label('Humidité et température du sol').classes('small-heading')
                        if sol:
                            # Pourcentage calibré si disponible, sinon la valeur brute du capteur
                            calibre = all(m.humidite_pct is not None for m in sol)
                            humidite = [m.humidite_pct if calibre else m.humidite_brut for m in sol]
                            unite_humidite = '%' if calibre else 'Valeur brute'
                            ui.echart({
                                'color': ['#426f4b', '#b5683f'],
                                'tooltip': {'trigger': 'axis'},
                                'legend': {'bottom': 0},
                                'grid': {'left': 60, 'right': 48, 'top': 35, 'bottom': 60},
                                'xAxis': {'type': 'category', 'data': [date_locale(m.horodatage, '%m-%d %H h %M') for m in sol]},
                                'yAxis': [{'type': 'value', 'name': unite_humidite}, {'type': 'value', 'name': '°C'}],
                                'series': [
                                    {'name': 'Humidité', 'type': 'line', 'data': humidite},
                                    {'name': 'Température', 'type': 'line', 'yAxisIndex': 1, 'data': [m.temperature_c for m in sol]},
                                ],
                            }).classes('chart')
                        else:
                            ui.label('Aucune mesure du sol sur la période.').classes('subtle')
                    # Graphique d'Eric : luminosité en lux (EF20)
                    with ui.card().classes('surface history-card'):
                        ui.label('Luminosité').classes('small-heading')
                        if lumiere:
                            ui.echart({
                                'color': ['#64825c'],
                                'tooltip': {'trigger': 'axis'},
                                'grid': {'left': 60, 'right': 20, 'top': 35, 'bottom': 50},
                                'xAxis': {'type': 'category', 'data': [date_locale(m.horodatage, '%m-%d %H h %M') for m in lumiere]},
                                'yAxis': {'type': 'value', 'name': 'lux'},
                                # Lux arrondis à l'unité pour l'infobulle du graphique
                                'series': [{'name': 'Luminosité', 'type': 'line', 'data': [round(m.lux) for m in lumiere]}],
                            }).classes('chart')
                        else:
                            ui.label('Aucune mesure de luminosité sur la période.').classes('subtle')
