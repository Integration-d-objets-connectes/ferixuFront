from nicegui import ui

from composants import CarteParametres
from layout import mise_en_page


def creer_page():
    """Enregistre la page de paramètres de la maquette."""
    @ui.page('/parametres')
    def page():
        """Affiche les paramètres et commandes de démonstration désactivés."""
        with mise_en_page('Paramètres'):
            with ui.element('div').classes('two section'):
                CarteParametres()
                with ui.element('div').classes('settings-stack'):
                    with ui.card().classes('surface feature'):
                        ui.label('Commandes').classes('card-heading')
                        for titre, texte in [('Arrosage automatique', 'Arrose 3 s quand l’humidité passe sous le seuil.'), ('Feu tricolore', 'Affiche l’état de la plante : vert, jaune ou rouge.')]:
                            with ui.row().classes('switch-row'):
                                with ui.column().classes('gap-1'):
                                    ui.label(titre).classes('small-heading')
                                    ui.label(texte).classes('description')
                                ui.switch(value=True).props('color=green').disable()
                    with ui.card().classes('surface feature'):
                        ui.label('Arrosage manuel').classes('card-heading')
                        ui.label('Durée : 3 secondes maximum. Refusé si le réservoir est insuffisant.').classes('body-copy')
                        ui.button('Arroser maintenant').classes('primary-button').disable()
                        ui.label('Commandes indisponibles dans cette maquette.').classes('subtle')
