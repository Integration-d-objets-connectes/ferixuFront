# @author Eric

"""Vérification des comptes du fichier des utilisateurs, adaptée de la démo du cours."""
import json

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError

import config

# argon2id avec les paramètres par défaut d'argon2-cffi (RFC 9106, profil « faible mémoire » :
# m=64 MiB, t=3, p=4), au-dessus du minimum recommandé par OWASP (m=19 MiB, t=2, p=1).
_hacheur = PasswordHasher()

# Hash factice utilisé quand le nom est inconnu : la vérification prend alors le même temps,
# ce qui empêche de deviner quels noms d'utilisateur existent en mesurant la durée de la réponse.
_HASH_FACTICE = _hacheur.hash("mot-de-passe-factice")


def lire_utilisateurs() -> dict[str, str]:
    """
    Lit le fichier des utilisateurs.
    Le fichier est relu à chaque appel : une modification du fichier est prise en compte
    sans redémarrer l'application.

    Returns:
        dict[str, str]: Le hash du mot de passe de chaque utilisateur, indexé par nom.
            Vide si le fichier n'existe pas encore.

    Raises:
        RuntimeError: Si le fichier existe mais n'est pas un JSON valide.
    """
    if not config.FICHIER_UTILISATEURS.exists():
        return {}

    try:
        return json.loads(config.FICHIER_UTILISATEURS.read_text(encoding="utf-8"))

    except ValueError as erreur:
        raise RuntimeError(
            f"Fichier des utilisateurs invalide : {config.FICHIER_UTILISATEURS}"
        ) from erreur


def _get_hash(nom: str) -> str | None:
    """Retourne le hash enregistré pour cet utilisateur, ou None s'il n'existe pas."""
    return lire_utilisateurs().get(nom)


def verifier_identifiants(nom: str, mot_de_passe: str) -> bool:
    """Retourne True si le nom d'utilisateur et le mot de passe sont valides.

    Args:
        nom (str): Le nom de l'utilisateur.
        mot_de_passe (str): Le mot de passe de l'utilisateur.

    Returns:
        bool: True si les identifiants sont valides, False sinon.
    """
    hash_enregistre = _get_hash(nom)
    try:
        valide = _hacheur.verify(hash_enregistre or _HASH_FACTICE, mot_de_passe)
    except (VerifyMismatchError, InvalidHashError):
        return False

    return valide and hash_enregistre is not None