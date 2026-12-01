# Pousse — interface Ferixu

Interface NiceGUI du projet Ferixu. L’historique vient de FastAPI. L’état du système (mesures, feu, pompe, configuration appliquée) arrive en temps réel par MQTT (EMQX). Les commandes manuelles et la configuration sont envoyées à FastAPI, qui les publie au Pi, comme dans `client-iot` et `api-iot` du cours.

## Démarrage

Avec Python 3.10 ou plus récent :

```bash
python3 -m venv .venv
source .venv/bin/activate  # Windows : .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python main.py
```

Renseigner `API_URL`, `PLANTE_ID` et le broker (`MQTT_HOTE`, `MQTT_PORT`, `MQTT_UTILISATEUR`, `MQTT_MOT_DE_PASSE`) dans `.env`, placer `emqxsl-ca.crt` à la racine, démarrer FastAPI, puis ouvrir http://localhost:8080. Pour arrêter le serveur, utiliser Ctrl+C.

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
| `API_URL` | URL publique de FastAPI, par exemple `https://ferixu-api.onrender.com` |
| `PLANTE_ID` | Identifiant configuré sur le Raspberry Pi, par exemple `1` |
| `MQTT_HOTE` | Nom d’hôte du broker EMQX Cloud |
| `MQTT_PORT` | `8883`, le port TLS du projet |
| `MQTT_UTILISATEUR` | Nom d’utilisateur MQTT du frontend |
| `MQTT_MOT_DE_PASSE` | Mot de passe MQTT du frontend, à saisir dans Render |

Pour vérifier l’historique, ouvre la page **Historique** et vérifie qu’elle
affiche les mesures de la plante enregistrées par l’ingestion. NiceGUI
charge ces mesures via `API_URL`. Les variables MongoDB se configurent
dans FastAPI et dans le service d’ingestion.

Pour tester le parcours du cours, ouvre **Paramètres**, modifie un seuil et
envoie le formulaire. Vérifie la confirmation de réception du Pi et la carte
**Configuration appliquée par le Pi**. Si l’appel expire après une période
d’inactivité, ouvre `/docs` sur l’URL de FastAPI puis réessaie.

Les appels HTTP partent du serveur NiceGUI. Pour vérifier un clic sur une
commande manuelle, cherche `Appel FastAPI POST /api/commandes` dans les
journaux du service frontend sur Render.

## Structure selon `client-iot`

- `main.py` : enregistrement des pages et lancement.
- `layout.py` : navigation et mise en page communes.
- `pages/` : une page par route (`/`, `/historique`, `/parametres`).
- `composants/` : cartes des mesures et des paramètres, construites séparément des pages, comme dans [`client-iot`, l’exemple du cours](https://github.com/5P0-Integration-d-objets-connectes/client-iot).
- `models/` : modèles des réponses de l’API.
- `config.py` : URL de FastAPI, identifiant de la plante, broker MQTT et topics.
- `api_ferixu.py` : lecture et envoi HTTP partagés par les pages, format des dates.
- `reception_donnees/` : `AbonneMQTT`, repris de `demo-broker-thread`; garde le dernier message de chaque topic.
- `temps_reel.py` : abonné partagé (démarré dans `main.py`) et notification des réponses du Pi.
- `assets/` : styles de la maquette.

Cette structure suit les [notes du cours](https://cours-5.gitbook.io/420-5p0-integration-dobjets-connectes/app-client-nicegui/structure-du-projet) et l’exemple [Le nid familial](https://github.com/5P0-Integration-d-objets-connectes/le-nid-familial). Les graphiques utilisent `ui.echart`, comme dans les [notes sur les graphiques](https://cours-5.gitbook.io/420-5p0-integration-dobjets-connectes/app-client-nicegui/graphiques-et-autre). Le point d’entrée et la version de NiceGUI s’inspirent aussi de [demo-nicegui-app-form-valid](https://github.com/5P0-Integration-d-objets-connectes/demo-nicegui-app-form-valid).

## Place dans le diagramme de remise

NiceGUI lit l’état courant et les historiques via FastAPI. Les données viennent de MongoDB Atlas, alimenté par le service d’ingestion. Le diagramme ajoute deux échanges avec EMQX, l’abonnement aux mesures et états du Pi et l’envoi des commandes et des paramètres. Les pages lisent l’historique par HTTP à l’ouverture, puis un `ui.timer` affiche les derniers messages de `ferixu/statut`, `ferixu/resultat` et `ferixu/configuration`. Notifications : réponse du Pi à chaque commande, et passage du système en alerte (feu rouge).

Le [diagramme de remise et la répartition des responsabilités](../ferixuBackend/documentation/README.md#responsabilités-selon-le-schéma-de-remise) se trouvent dans la documentation du projet.

## Modèles de données

Les modèles sont accessibles avec `from models import Plante, Lumiere, TemperatureHumidite, Arrosage, Utilisateur`, comme dans les exemples du cours.

Les modèles Pydantic dans `models/` valident les réponses de FastAPI.

| Modèle | Rôle et utilisation prévue |
| --- | --- |
| `Plante` | État courant et paramètres d'une plante. Utilisé par la vue d'ensemble et la page des paramètres; `utilisateur_id` identifie son propriétaire. |
| `TemperatureHumidite` | Une mesure historique de température et d'humidité brute pour les graphiques. `plante_id` identifie la plante. |
| `Lumiere` | Une mesure historique de luminosité en lux pour les graphiques. `plante_id` identifie la plante. |
| `Arrosage` | Un événement d'arrosage, automatique si `auto` vaut `True`. L'API utilise l'historique pour calculer `arrosages_en_24h` dans `Plante`. |
| `Utilisateur` | Identité et champ `passwd` prévus pour l'authentification future; aucune authentification n'est encore implémentée. |

L’API renvoie les horodatages au format ISO 8601 en UTC. L’interface les affiche à l’heure de Toronto, au format québécois (`2026-12-08 14 h 30`). `humidite_brut` est une mesure brute, `humidite_pct` le pourcentage calibré, `seuil_humidite` est exprimé en pourcentage et `intervalle_arrosage` en minutes.
