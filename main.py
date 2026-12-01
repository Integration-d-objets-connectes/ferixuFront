"""Enregistre les pages NiceGUI et lance l’interface Ferixu."""

from os import getenv
from pathlib import Path

from nicegui import app, ui

from pages import historique, parametres, vue_ensemble
from temps_reel import abonne

# Enregistrer les ressources et les pages, comme dans client-iot.
app.add_static_files('/assets', Path(__file__).parent / 'assets')
# Une seule connexion MQTT pour l'application : ouverte au démarrage, fermée à l'arrêt
app.on_startup(abonne.connecter)
app.on_shutdown(abonne.deconnecter)
vue_ensemble.creer_page()
historique.creer_page()
parametres.creer_page()

if __name__ in {'__main__', '__mp_main__'}:
    ui.run(title='Pousse · Ferixu', port=int(getenv('PORT', '8080')), reload=False)
