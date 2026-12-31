# Configuration ESPHome du bouton

`bouton-borne.yaml` est la configuration de l'ESP32-C3 Super Mini du
[bouton géant](../hardware/README.md). Le bouton est alimenté en permanence par
**USB-C** : l'ESP32 reste connecté et parle à Home Assistant par **MQTT**.
`home-assistant-bouton-borne.yaml` est le paquet Home Assistant qui fait le
lien avec l'intégration Grizzl-E Connect.

## Ce que fait le bouton

C'est un **bouton d'urgence** pour dépasser l'horaire. Au repos, l'anneau est
éteint, mais l'ESP32 reste connecté. À l'appui, il demande l'état de la borne à
Home Assistant ; un **point vert tourne** en attendant la réponse, normalement
moins d'une seconde. Ensuite :

| État de la borne | Ce que fait le bouton | Anneau |
| --- | --- | --- |
| Problème : Home Assistant injoignable, borne indisponible ou en défaut | Rien | Orange, clignotement lent |
| En recharge (planifiée ou non) | Rien | Vert qui respire |
| Planifié ou Arrêt | Lance la recharge (comme « Recharge » dans l'application) | Vert, clignotement rapide jusqu'au début de la recharge, puis vert qui respire |

Si la borne accepte la recharge mais que le véhicule ne tire pas de courant
(batterie pleine, par exemple), l'anneau reste **vert fixe**. Si la borne
n'est toujours pas passée en Recharge après 60 s, ou si elle revient en
Planifié ou en Arrêt pendant l'affichage, l'anneau passe à l'**orange lent**.
Si l'état n'arrive pas dans les 15 s qui suivent l'appui, l'anneau passe aussi à
l'orange et l'appui est abandonné : il faut appuyer de nouveau.

L'anneau reste allumé **30 s**. Le compteur repart à zéro à chaque changement du
mode, du statut, de « véhicule branché » ou de « en recharge ».

Le bouton n'arrête jamais une recharge et ne change pas l'horaire : la borne
revient d'elle-même à l'horaire à la fin de la recharge.

Au **branchement de l'USB**, l'anneau s'allume 2 s en vert dès que tout est
connecté, ou en orange si la connexion n'est pas établie après 60 s : pratique à
l'installation.

La luminosité de l'anneau est fixée dans les substitutions (`luminosite_max`,
60 % par défaut).

## Comment ça marche

```
Bouton ──(demande)──> courtier MQTT ──> automatisation HA
Bouton <──(état JSON)── courtier MQTT <── automatisation HA (à chaque changement)
Bouton ──(recharger)──> courtier MQTT ──> HA : select.select_option → active
```

- L'état n'est **jamais retenu** sur le courtier et il est redemandé à chaque
  appui : le bouton agit seulement sur un état frais. Si Home Assistant ne répond pas, l'anneau passe
  à l'orange au lieu d'afficher un état périmé.
- La commande « recharger » n'est jamais retenue non plus : sinon, un
  redémarrage de Home Assistant relancerait une recharge.
- Le signal Wi-Fi apparaît dans Home Assistant grâce à la découverte MQTT. Il
  devient « indisponible » quand le bouton est hors ligne ; après une heure,
  une notification avertit.

## Installation

1. **Courtier MQTT** : installe le module complémentaire **Mosquitto
   broker** et l'intégration **MQTT** dans Home Assistant, si ce n'est pas
   déjà fait.
2. **Utilisateur MQTT** : crée un utilisateur Home Assistant dédié
   (par exemple `bouton-borne`, sans droits d'administration). Mosquitto
   accepte les utilisateurs de Home Assistant.
3. **Paquet Home Assistant** : copie `home-assistant-bouton-borne.yaml` dans
   `/config/packages/`, ajoute `packages: !include_dir_named packages` sous
   `homeassistant:` dans `configuration.yaml`, vérifie les noms d'entités,
   puis redémarre Home Assistant.
4. **ESPHome** : dans le module complémentaire **ESPHome Device Builder**,
   crée un appareil et remplace sa configuration par `bouton-borne.yaml`.
   Ajoute les clés de `secrets.example.yaml` dans les secrets d'ESPHome.
5. **Premier flash par USB**, l'ESP32 branché à l'ordinateur. Branche-le ensuite
   au chargeur : l'anneau doit s'allumer 2 s en vert.
6. Dans Home Assistant, l'appareil **Bouton borne** apparaît sous MQTT.
   Vérifie que le nom de son capteur de signal correspond à celui du paquet
   (`sensor.bouton_borne_signal_wi_fi`).

Il n'y a plus d'intégration ESPHome à ajouter : le bouton n'utilise plus
l'API native de Home Assistant.

## Mises à jour (OTA)

Lance l'installation « Wirelessly » dans ESPHome. Le tableau de bord affiche
parfois l'appareil hors ligne : c'est normal, l'installation passe quand même par
l'adresse WireGuard.

## Réseau : WireGuard

Le bouton est chez ta mère, Home Assistant chez toi. L'ESP32 ouvre lui-même
un tunnel WireGuard vers ton réseau : rien à configurer sur le routeur de ta mère.

Le bouton connaît deux réseaux Wi-Fi : celui de ta mère (`wifi_ssid`) et un
réseau de test (`wifi_test_ssid`). Il utilise celui qui est à portée, sans
reflasher. Si le tunnel ne s'ouvre pas depuis ton propre réseau, ton routeur ne
permet sans doute pas de joindre ta propre adresse publique de l'intérieur
(« NAT loopback ») : teste avec le partage de connexion d'un téléphone.

De ton côté :

- un serveur WireGuard (routeur UniFi, module complémentaire, etc.) joignable de
  l'extérieur, avec une adresse IP fixe ou un DDNS dans `wg_endpoint` ;
- un client créé **seulement pour le bouton** ; les valeurs de son fichier
  `.conf` vont dans `secrets.yaml` ;
- une adresse locale **fixe** pour Home Assistant, dans `mqtt_broker` et dans
  `wg_reseau_ha` (avec `/32`).

### Le masque (`wg_masque`)

L'ESP32 n'envoie dans le tunnel que les adresses couvertes par `wg_masque`.
`peer_allowed_ips` autorise le trafic, mais ne crée pas de route. Le masque doit donc
couvrir l'adresse du bouton et celle de Home Assistant, sans couvrir le routeur
de ta mère. Pour le calculer (les bits qui diffèrent entre les deux adresses
sont ignorés, même si le masque obtenu a l'air inhabituel) :

```
python3 -c "import ipaddress as i,sys; a,b=(int(i.ip_address(x)) for x in sys.argv[1:]); print(i.ip_address(0xFFFFFFFF ^ a ^ b))" 192.168.3.2 192.168.1.50
```

Le réseau de ta mère doit être différent du tien (par exemple `192.168.0.x`
chez elle et `192.168.1.x` chez toi) : si le masque couvre son routeur, le
bouton perd l'accès à Internet, donc au tunnel.

WireGuard a besoin de l'heure exacte : après une panne de courant, le tunnel
s'ouvre seulement une fois l'heure reçue par Internet, ce qui prend quelques secondes.
