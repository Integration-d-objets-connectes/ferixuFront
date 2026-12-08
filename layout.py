from contextlib import contextmanager
from auth.session import deconnecter, nom_utilisateur

from nicegui import ui

ROUTES = {'Vue d’ensemble': '/', 'Historique': '/historique', 'Paramètres': '/parametres'}


def entete(onglet_actif: str) -> None:
     with ui.header(bordered=True).classes("items-center justify-between"):
         ...
        

@contextmanager
def mise_en_page(page_active: str):
    """Fournit la navigation et la structure communes autour du contenu de la page.

    Args:
        page_active (str): Nom de la page sélectionnée dans la navigation.

    Yields:
        None: Emplacement où construire le contenu de la page.
    """
    ui.page_title(f'Pousse · {page_active}')
    ui.add_head_html('<link rel="stylesheet" href="/assets/style.css">')
    with ui.element('aside').classes('sidebar'):
        ui.link('✳ pousse.', '/').classes('brand')
        ui.label('VOTRE PLANTE').classes('nav-label')
        with ui.element('nav').classes('navigation'):
            for nom, route in ROUTES.items():
                lien = ui.link(nom, route).classes('nav-link')
                if nom == page_active:
                    lien.classes('active').props('aria-current=page')
        # Couleurs du thème : le blanc de Quasar était invisible sur le fond pâle du menu
        with ui.row().classes("compte items-center gap-2"):
            ui.label(nom_utilisateur()).classes("compte-nom")
            ui.button(
                "Déconnexion", icon="logout", color=None, on_click=deconnecter
            ).props("flat no-caps").classes("deconnexion")

        ui.label('Un peu d’attention,\nau bon moment.').classes('aside-bottom')
    with ui.element('main').classes('content'):
        with ui.element('header').classes('topbar'):
            ui.label(f'POUSSE / {page_active.upper()}')
        ui.label(page_active).classes('page-title')
        yield
        with ui.element('footer').classes('footer'):
            ui.label('Pousse · Projet Ferixu')

    
