from nicegui import ui


class CarteParametres(ui.card):
    """Affiche le formulaire de paramètres de la maquette."""

    def __init__(self) -> None:
        super().__init__()
        self.classes('surface feature')
        with self:
            ui.label('Paramètres du système').classes('card-heading')
            ui.label('Valeurs utilisées par le système.').classes('body-copy')
            ui.number(
                'Seuil minimal d’humidité (%)', value=30, min=0, max=100,
            ).classes('setting-input').props('outlined disable')
            ui.number(
                'Seuil de luminosité (lux)', value=10000, min=1, max=200000,
            ).classes('setting-input').props('outlined disable')
            ui.number(
                'Durée d’arrosage (secondes · 3 max)', value=3, min=0.1, max=3, step=0.1,
            ).classes('setting-input').props('outlined disable')
            ui.button('Enregistrer les paramètres').classes('primary-button').disable()
