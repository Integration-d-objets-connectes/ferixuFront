# @author Eric

"""Génère le hash argon2id d'un mot de passe, à copier dans utilisateurs.json.

Le script ne modifie aucun fichier : il affiche seulement le hash.

Adapté de la démo du cours.

Usage (depuis la racine du projet) :
    python -m auth.generer_hash
"""

from getpass import getpass

from argon2 import PasswordHasher


def main() -> None:
    """Demande le mot de passe sans l'afficher, puis affiche son hash argon2id.

    Raises:
        SystemExit: Si le mot de passe est vide.
    """
    mot_de_passe = getpass("Mot de passe : ")
    if not mot_de_passe:
        raise SystemExit("Le mot de passe ne peut pas être vide.")

    print(PasswordHasher().hash(mot_de_passe))


if __name__ == "__main__":
    main()