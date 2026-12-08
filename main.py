# @author Félix Lachapelle
# @author Eric

"""Enregistre les pages NiceGUI et lance l’interface Ferixu."""

from os import getenv
from pathlib import Path

from fastapi import Request
from fastapi.responses import RedirectResponse
from nicegui import app, ui
from starlette.middleware.base import BaseHTTPMiddleware

from auth.session import est_connecte
import config
from pages import historique, parametres, vue_ensemble, connexion
from temps_reel import abonne

ROUTES_LIBRES = {"/favicon.ico", "/connexion"}

# Enregistrer les ressources et les pages, comme dans client-iot.
app.add_static_files('/assets', Path(__file__).parent / 'assets')
# Une seule connexion MQTT pour l'application : ouverte au démarrage, fermée à l'arrêt
app.on_startup(abonne.connecter)
app.on_shutdown(abonne.deconnecter)
connexion.creer_page()
vue_ensemble.creer_page()
historique.creer_page()
parametres.creer_page()

@app.add_middleware
class AuthMiddleware(BaseHTTPMiddleware):
    """Redirige vers la page de connexion toute requête d'un utilisateur non connecté."""

    async def dispatch(self, request: Request, call_next):
        """Appelée par Starlette pour chaque requête, avant la page demandée."""
        chemin = request.url.path
        # Laisser passer : utilisateur connecté, page libre, ou fichiers internes de NiceGUI
        if est_connecte() or chemin in ROUTES_LIBRES or chemin.startswith("/_nicegui"):
            return await call_next(request)

        # Sinon : vers la connexion, en retenant la page demandée
        return RedirectResponse(f"/connexion?redirect_to={chemin}")


if __name__ in {'__main__', '__mp_main__'}:
    ui.run(
        title='Pousse · Ferixu',
        port=int(getenv('PORT', '8080')),
        reload=False,
        storage_secret=config.STORAGE_SECRET,
        session_middleware_kwargs={"max_age": 8 * 60 * 60},
    )
