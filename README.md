# Pousse — interface Ferixu

**Auteurs : Félix Lachapelle et Eric**

Interface NiceGUI du projet Ferixu. Toutes les pages sont protégées par une page de connexion. L’historique vient de FastAPI. L’état du système (mesures, feu, pompe, configuration appliquée) arrive en temps réel par MQTT (EMQX). Les commandes manuelles et la configuration sont envoyées à FastAPI, qui les publie au Pi, comme dans `client-iot` et `api-iot` du cours.

## Démarrage

Avec Python 3.10 ou plus récent :

```bash
python3 -m venv .venv
source .venv/bin/activate  # Windows : .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Renseigne les variables de `.env` et vérifie que `emqxsl-ca.crt` est à la
racine. Si l’API tourne en local, démarre-la avant de lancer le frontend.

```bash
python main.py
```

Ouvre http://localhost:8080. Pour arrêter le serveur, utilise Ctrl+C.

## Authentification

Les comptes sont dans le fichier indiqué par `FICHIER_UTILISATEURS` (par
défaut `utilisateurs.json`, à créer à partir de `utilisateurs.exemple.json`).
Chaque nom est associé à l’empreinte argon2id de son mot de passe. Pour
ajouter un compte, génère l’empreinte puis colle-la dans le fichier :

```bash
python -m auth.generer_hash
```

Un utilisateur non connecté est redirigé vers `/connexion`, puis vers la page
demandée après la connexion. `STORAGE_SECRET` signe la session du navigateur.

## Déploiement sur Render

Pour la version du frontend connectée à FastAPI et à EMQX, crée un service
web Python à partir de ce dépôt et sélectionne la branche `deploiement`. Utilise `pip install -r requirements.txt`
pour la construction et `python main.py` pour le démarrage, comme dans
le [guide du cours](https://cours-5.gitbook.io/420-5p0-integration-dobjets-connectes/etapes-de-deploiement-api-et-client).
Le serveur écoute sur le port `PORT` fourni par Render. Le certificat `emqxsl-ca.crt` doit être présent à la racine pour la connexion MQTT.

Dans l’onglet **Environment** du service frontend, ajoute les variables
du [fichier `.env.example`](.env.example) avec les valeurs de ton déploiement.
Si tu fixes `PYTHON_VERSION`, la version vérifiée localement est `3.14.7`.

| Variable | Valeur sur Render |
| --- | --- |
| `API_URL` | URL publique du service FastAPI, sans `/api` ni `/docs` |
| `PLANTE_ID` | Identifiant configuré sur le Raspberry Pi, par exemple `1` |
| `MQTT_HOTE` | Nom d’hôte du broker EMQX Cloud |
| `MQTT_PORT` | `8883`, le port TLS du projet |
| `MQTT_UTILISATEUR` | Nom d’utilisateur MQTT du frontend |
| `MQTT_MOT_DE_PASSE` | Mot de passe MQTT du frontend, à saisir dans Render |
| `API_CLE` | Même clé que `API_CLE` de FastAPI, envoyée dans l’en-tête `X-API-Key` |
| `STORAGE_SECRET` | Chaîne secrète qui signe la session de connexion |
| `FICHIER_UTILISATEURS` | Fichier des comptes, par exemple `utilisateurs.json` |

Avant de tester NiceGUI, ouvre `/api/sante` sur l’URL de FastAPI et
vérifie que `mongodb` et `mqtt` indiquent `ok`. Sur la page **Historique**,
les graphiques du sol et de la lumière utilisent les routes
`/api/plantes/{id}/temperature-humidite` et `/api/plantes/{id}/lumiere`.
Les variables MongoDB se configurent dans FastAPI et dans l’ingestion.

Pour tester le parcours du cours, ouvre **Paramètres**, modifie un seuil et
envoie le formulaire. Vérifie la confirmation de réception du Pi et la carte
**Configuration appliquée par le Pi**. Si l’appel expire après une période
d’inactivité, ouvre `/docs` sur l’URL de FastAPI puis réessaie.

Les appels HTTP partent du serveur NiceGUI. Pour vérifier un clic sur une
commande manuelle, cherche `Appel FastAPI POST /api/commandes` dans les
journaux du service frontend sur Render. Une commande acceptée par l’API
reste en attente jusqu’à la confirmation du Pi. Après 30 secondes sans
réponse, l’interface signale que le Pi n’a pas confirmé la commande.

## Structure selon `client-iot`

- `main.py` : enregistrement des pages et lancement.
- `layout.py` : navigation et mise en page communes.
- `pages/` : une page par route (`/connexion`, `/`, `/historique`, `/parametres`).
- `auth/` : vérification des comptes (argon2id), session de l’utilisateur et génération d’empreintes.
- `composants/` : cartes des mesures, de l’état du système, des commandes et des paramètres, construites séparément des pages, comme dans [`client-iot`, l’exemple du cours](https://github.com/5P0-Integration-d-objets-connectes/client-iot).
- `models/` : modèles des réponses de l’API.
- `config.py` : URL de FastAPI, identifiant de la plante, broker MQTT et topics.
- `api_ferixu.py` : lecture et envoi HTTP partagés par les pages, format des dates.
- `reception_donnees/` : `AbonneMQTT`, repris de `demo-broker-thread`; garde le dernier message de chaque topic.
- `temps_reel.py` : abonné partagé (démarré dans `main.py`) et notification des réponses du Pi.
- `assets/` : styles de la maquette.

Cette structure suit les [notes du cours](https://cours-5.gitbook.io/420-5p0-integration-dobjets-connectes/app-client-nicegui/structure-du-projet) et l’exemple [Le nid familial](https://github.com/5P0-Integration-d-objets-connectes/le-nid-familial). Les graphiques utilisent `ui.echart`, comme dans les [notes sur les graphiques](https://cours-5.gitbook.io/420-5p0-integration-dobjets-connectes/app-client-nicegui/graphiques-et-autre). Le point d’entrée et la version de NiceGUI s’inspirent aussi de [demo-nicegui-app-form-valid](https://github.com/5P0-Integration-d-objets-connectes/demo-nicegui-app-form-valid).

## Place dans le diagramme de remise

NiceGUI lit l’état courant et les historiques via FastAPI. Les données viennent de MongoDB Atlas, alimenté par le service d’ingestion. Le diagramme ajoute deux échanges avec EMQX, l’abonnement aux mesures et états du Pi et l’envoi des commandes et des paramètres. Les pages lisent l’historique par HTTP à l’ouverture, puis un `ui.timer` affiche les derniers messages de `ferixu/statut`, `ferixu/resultat` et `ferixu/configuration`. Notifications : réponse du Pi à chaque commande (Félix Lachapelle) et passage du système en alerte, feu rouge (Eric). La carte « État du système » explique aussi pourquoi aucun arrosage automatique n’est prévu.

Le [diagramme de remise et la répartition des responsabilités](../ferixuBackend/documentation/README.md#responsabilités-selon-le-schéma-de-remise) se trouvent dans la documentation du projet.

## Modèles de données

Les modèles sont accessibles avec `from models import Plante, Lumiere, TemperatureHumidite, Arrosage, Utilisateur`, comme dans les exemples du cours.

Les modèles Pydantic dans `models/` valident les réponses de FastAPI.

| Modèle | Rôle et utilisation prévue |
| --- | --- |
| `Plante` | État courant et paramètres d'une plante. Utilisé par la vue d'ensemble et la page des paramètres; `utilisateur_id` identifie son propriétaire. |
| `TemperatureHumidite` | Une mesure historique de température et d’humidité pour les graphiques. |
| `Lumiere` | Une mesure historique de luminosité en lux pour les graphiques. |
| `Arrosage` | Un événement d'arrosage, automatique si `auto` vaut `True`. L'API utilise l'historique pour calculer `arrosages_en_24h` dans `Plante`. |
| `Utilisateur` | Identité et empreinte du mot de passe (`passwd`), selon la modélisation MongoDB. La connexion utilise le fichier `utilisateurs.json`. |

L’API sélectionne la plante par son identifiant dans l’URL. Les mesures
peuvent donc être renvoyées sans champ `plante_id`. Les horodatages sont
renvoyés en UTC au format ISO 8601 et affichés à l’heure de Toronto.
`humidite_brut` contient la mesure brute et `humidite_pct` le pourcentage
calibré, lorsqu’il est disponible.

## Tableau des tâches

Responsables tirés des mentions `@author` du code.

| Tâche | Responsable | Fichiers | Corrections apportées |
| --- | --- | --- | --- |
| Page de connexion, protection des pages et comptes | Eric | `auth/`, `pages/connexion.py`, `models/utilisateur.py`, `main.py` | — |
| État du système et notification d’alerte | Eric | `composants/carte_etat.py`, `pages/vue_ensemble.py` | Raison affichée quand il n’y a pas de prochain arrosage automatique |
| Graphique de luminosité (EF20) | Eric | `pages/historique.py`, `models/lumiere.py` | Lux arrondis à l’unité dans l’infobulle |
| Graphique humidité et température du sol (EF19) | Félix Lachapelle | `pages/historique.py`, `models/temperature_humidite.py` | — |
| Temps réel MQTT et notification des réponses du Pi | Félix Lachapelle | `temps_reel.py`, `reception_donnees/` | — |
| Vue d’ensemble, commandes manuelles et cartes des mesures | Félix Lachapelle | `pages/vue_ensemble.py`, `composants/carte_commandes.py`, `composants/carte_mesure.py` | Bouton « Tester la pompe » retiré |
| Paramètres : formulaire validé et configuration appliquée | Félix Lachapelle | `pages/parametres.py`, `composants/carte_parametres.py`, `models/configuration.py` | — |
| Appels à l’API, format des dates, mise en page | Félix Lachapelle, Eric | `api_ferixu.py`, `config.py`, `layout.py`, `assets/style.css` | Bouton « Déconnexion » lisible sur le menu |
