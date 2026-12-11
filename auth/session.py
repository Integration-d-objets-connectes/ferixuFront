# @author Eric

"""Session de l'utilisateur connecté, adaptée de la démo du cours."""
from nicegui import app, ui


def connecter(nom: str) -> None:
    """Mémorise l'utilisateur connecté pour ce navigateur.

    Args:
        nom (str): Le nom de l'utilisateur.
    """
    app.storage.user.update(nom=nom, authentifie=True)


def deconnecter() -> None:
    """Oublie l'utilisateur pour ce navigateur et retourne à la page de connexion."""
    app.storage.user.clear()
    ui.navigate.to("/connexion")


def est_connecte() -> bool:
    """Indique si un utilisateur est connecté dans ce navigateur."""
    return app.storage.user.get("authentifie", False)


def nom_utilisateur() -> str:
    """Retourne le nom de l'utilisateur connecté (vide si personne)."""
    return app.storage.user.get("nom", "")