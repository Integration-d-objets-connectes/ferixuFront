# @author Eric

"""Page de connexion : formulaire validé et vérification des identifiants."""

from fastapi.responses import RedirectResponse
from nicegui import ui

from auth.session import connecter, est_connecte
from auth.utilisateur import verifier_identifiants


def creer_page():
    """Enregistre la page de connexion /connexion."""
    @ui.page('/connexion')
    async def page(redirect_to: str = "/") -> RedirectResponse | None:
        """Affiche le formulaire de connexion, ou redirige si l'utilisateur est déjà connecté.

        Args:
            redirect_to (str): Page interne à ouvrir après la connexion.

        Returns:
            RedirectResponse | None: Redirection vers l'accueil si déjà connecté.
        """
        # Sécurité : n'accepter que les chemins internes (évite une redirection vers un autre site)
        if not redirect_to.startswith("/") or redirect_to.startswith("//"):
            redirect_to = "/"

        # Déjà connecté : inutile d'afficher le formulaire
        if est_connecte():
            return RedirectResponse("/")

        def try_login() -> None:
            """Valide les champs, vérifie les identifiants puis ouvre la page demandée."""
            if not (nom.validate() & mot_de_passe.validate()):
                return

            if verifier_identifiants(nom.value, mot_de_passe.value):
                connecter(nom.value)
                ui.navigate.to(redirect_to)  # Retour à la page demandée au départ
            else:
                nom.error = ""  # champ en rouge, sans message
                mot_de_passe.error = "Nom d'utilisateur ou mot de passe invalide"

        nom = (
            ui.input("Nom d'utilisateur",
                    validation={"Entrez votre nom d'utilisateur": lambda valeur: bool(valeur)})
            .props("autofocus")
            .on("keydown.enter", lambda: mot_de_passe.run_method("focus"))
        )
        mot_de_passe = ui.input(
            "Mot de passe", password=True, password_toggle_button=True,
            validation={"Entrez votre mot de passe": lambda valeur: bool(valeur)},
        ).on("keydown.enter", try_login)
        ui.button("Se connecter", on_click=try_login)
