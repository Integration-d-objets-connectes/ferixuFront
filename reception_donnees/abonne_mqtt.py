# @author Félix Lachapelle
# @author Claude (coéquipier IA)

"""Abonné MQTT de l'application cliente, repris de reception_donnees de demo-broker-thread."""

import json
import threading
from collections import OrderedDict
from copy import deepcopy

import paho.mqtt.client as mqtt

import config


class AbonneMQTT:
    """Garde le dernier message reçu sur chaque topic pour les pages NiceGUI.

    Sans callback vers les pages (voir le commentaire de la démo) : les pages
    lisent le dernier message avec ui.timer, dans leur propre contexte NiceGUI.
    """

    MAX_RESULTATS = 100

    def __init__(self, client_id: str, topics: list[str]) -> None:
        """Configure le client MQTT avec l'authentification et le TLS.

        Args:
            client_id (str): Identifiant unique du client MQTT.
            topics (list[str]): Topics MQTT à écouter.
        """
        self._topics = topics
        self._derniers: dict[str, dict] = {}
        self._resultats: OrderedDict[str, dict] = OrderedDict()
        # Protège _derniers : écrit par le thread de paho, lu par NiceGUI
        self._verrou = threading.Lock()

        self._client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2, client_id=client_id
        )
        self._client.username_pw_set(config.MQTT_UTILISATEUR, config.MQTT_MOT_DE_PASSE)
        self._client.tls_set(ca_certs=str(config.MQTT_CERTIFICAT_CA))
        self._client.on_connect = self._on_connect
        self._client.on_message = self._on_message

    def connecter(self) -> None:
        """Lance la connexion au broker en arrière-plan.

        connect_async : l'interface démarre même si le broker est injoignable;
        paho réessaie ensuite automatiquement.
        """
        self._client.connect_async(config.MQTT_HOTE, config.MQTT_PORT, 60)
        self._client.loop_start()

    def deconnecter(self) -> None:
        """Arrête le thread réseau de paho et se déconnecte du broker."""
        self._client.loop_stop()
        self._client.disconnect()

    def est_connecte(self) -> bool:
        """Indique si le client est connecté au broker.

        Returns:
            bool: True si le client est connecté.
        """
        return self._client.is_connected()

    def dernier(self, topic: str) -> dict | None:
        """Renvoie une copie du dernier message reçu sur un topic.

        Args:
            topic (str): Topic MQTT.

        Returns:
            dict | None: Dernier payload reçu, ou None si rien n'est encore arrivé.
        """
        with self._verrou:
            message = self._derniers.get(topic)
            return deepcopy(message) if message is not None else None

    def resultat(self, identifiant: str) -> dict | None:
        """Renvoie la réponse du Pi à la commande identifiée."""
        with self._verrou:
            return deepcopy(self._resultats.get(identifiant))

    def _on_connect(self, client, userdata, flags, reason_code, properties):
        """S'abonne aux topics dès que le broker accepte la connexion."""
        if reason_code.is_failure:
            print(f"Échec de connexion au broker : {reason_code}")
            return

        print(f"Connecté, abonnement à {self._topics}")
        # Abonnement ici : il est refait automatiquement après une reconnexion
        for topic in self._topics:
            client.subscribe(topic, qos=1)

    def _on_message(self, client, userdata, msg):
        """Décode le payload JSON et le conserve comme dernier message du topic."""
        # Attention : exécuté dans le thread de paho, pas dans celui de NiceGUI
        try:
            donnees = json.loads(msg.payload.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            print(f"Message invalide ignoré : {msg.payload}")
            return
        if not isinstance(donnees, dict):
            return

        with self._verrou:
            self._derniers[msg.topic] = donnees
            identifiant = donnees.get("id")
            if msg.topic == config.TOPIC_RESULTAT and isinstance(identifiant, str):
                self._resultats[identifiant] = donnees
                self._resultats.move_to_end(identifiant)
                if len(self._resultats) > self.MAX_RESULTATS:
                    self._resultats.popitem(last=False)
