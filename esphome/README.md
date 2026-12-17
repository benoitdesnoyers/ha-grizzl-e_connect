# Configuration ESPHome du bouton

`bouton-borne.yaml` est la configuration de l'ESP32-C3 Super Mini du
[bouton géant](../hardware/README.md). Le bouton fonctionne **sur piles** :
l'ESP32 dort en sommeil profond et parle à Home Assistant par **MQTT**.
`home-assistant-bouton-borne.yaml` est le paquet Home Assistant qui fait le
lien avec l'intégration Grizzl-E Connect.

## Ce que fait le bouton

C'est un **bouton d'urgence** pour dépasser l'horaire. Au repos, l'ESP32 dort
et l'anneau est éteint. Un appui (court ou long) le réveille. Pendant qu'il
se connecte (Wi-Fi, WireGuard, MQTT) et demande l'état de la borne, un
**point vert tourne** sur l'anneau : compte quelques secondes. Ensuite :

| État de la borne | Ce que fait le bouton | Anneau |
| --- | --- | --- |
| Problème : Home Assistant injoignable, borne indisponible ou en défaut | Rien | Orange, clignotement lent |
| En recharge (planifiée ou non) | Rien | Vert qui respire |
| Planifié ou Arrêt | Lance la recharge (comme « Recharge » dans l'application) | Vert, clignotement rapide jusqu'au début de la recharge, puis vert qui respire |

Si la borne accepte la recharge mais que le véhicule ne tire pas de courant
(batterie pleine, par exemple), l'anneau reste **vert fixe**. Si la borne
n'est toujours pas passée en Recharge après 60 s, ou si elle revient en
Planifié ou en Arrêt pendant l'éveil, l'anneau passe à l'**orange lent**.
Si l'état n'arrive pas dans les 45 s qui suivent l'appui, l'anneau passe
aussi à l'orange.

Une fois éveillé, le bouton reste allumé **30 s**. Le compteur repart à zéro
à chaque changement du mode, du statut, de « véhicule branché » ou de « en
recharge ». Après 30 s sans changement, il se rendort. Par sécurité, il ne
reste jamais éveillé plus de **3 min**.

Le bouton n'arrête jamais une recharge et ne change pas l'horaire : la borne
revient d'elle-même à l'horaire à la fin de la recharge.

Autres réveils :

- **Toutes les 12 h**, l'ESP32 se réveille quelques secondes, sans allumer
  l'anneau, pour envoyer la tension des piles et le signal Wi-Fi.
- **À l'insertion des piles**, l'anneau s'allume 2 s en vert si tout est
  connecté, en orange sinon : pratique à l'installation.
- **Mode maintenance** : l'anneau est bleu faible et l'ESP32 ne dort pas
  (voir « Mises à jour »).

La luminosité de l'anneau est fixée dans les substitutions
(`luminosite_max`, 60 % par défaut) : un appareil qui dort ne peut pas
recevoir de réglage de manière fiable.

## Comment ça marche

```
Bouton ──(demande)──> courtier MQTT ──> automatisation HA
Bouton <──(état JSON)── courtier MQTT <── automatisation HA (à chaque changement)
Bouton ──(recharger)──> courtier MQTT ──> HA : select.select_option → active
```

- L'état n'est **jamais retenu** sur le courtier : le bouton reçoit
  seulement un état frais. Si Home Assistant ne répond pas, l'anneau passe
  à l'orange au lieu d'afficher un état périmé.
- La commande « recharger » n'est jamais retenue non plus : sinon, un
  redémarrage de Home Assistant relancerait une recharge.
- La tension des piles et le signal Wi-Fi apparaissent dans Home Assistant
  grâce à la découverte MQTT. Ils gardent leur dernière valeur pendant le
  sommeil et deviennent « indisponibles » après 25 h sans nouvelles.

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
5. **Premier flash par USB**, piles retirées ou non (la diode protège les
   piles). Débranche ensuite l'USB et insère les piles : l'anneau doit
   s'allumer 2 s en vert.
6. Dans Home Assistant, l'appareil **Bouton borne** apparaît sous MQTT.
   Vérifie que le nom de son capteur de tension correspond à celui du paquet
   (`sensor.bouton_borne_tension_des_piles`).

Il n'y a plus d'intégration ESPHome à ajouter : le bouton n'utilise plus
l'API native de Home Assistant.

## Mises à jour (OTA)

Un appareil qui dort ne peut pas recevoir de mise à jour. Pour en faire une :

1. Active **Bouton borne - Maintenance** dans Home Assistant.
2. Appuie sur le bouton (ou attends le prochain battement, au plus 12 h).
   L'anneau devient **bleu faible** : l'ESP32 reste éveillé.
3. Lance l'installation « Wirelessly » dans ESPHome. Le tableau de bord
   affiche souvent l'appareil hors ligne : c'est normal, l'installation
   passe quand même par l'adresse WireGuard.
4. Désactive **Maintenance** : le bouton se rendort 30 s plus tard.

## Réseau : WireGuard

Le bouton est chez ta mère, Home Assistant chez toi. L'ESP32 ouvre lui-même
un tunnel WireGuard vers ton réseau : rien à configurer sur le routeur de ta mère.

De ton côté :

- un serveur WireGuard (module complémentaire WireGuard de Home Assistant,
  ou ton routeur), joignable de l'extérieur (port UDP 51820 redirigé,
  adresse IP fixe ou DDNS dans `wg_endpoint`) ;
- un pair pour le bouton avec l'adresse `10.6.0.20/32` ; ses clés vont dans
  `secrets.yaml` ;
- le courtier MQTT doit être joignable **par le tunnel**. Le plus simple :
  `mqtt_broker` est l'adresse du serveur WireGuard dans `10.6.0.0/24`
  (par exemple `10.6.0.1`), quand il tourne sur la même machine que
  Home Assistant. Si le courtier a une adresse de ton réseau local, ajoute
  ce sous-réseau à `peer_allowed_ips`, **seulement s'il est différent de
  celui de ta mère** (sinon le bouton enverrait tout dans le tunnel, y
  compris vers son propre routeur).

L'heure, nécessaire à WireGuard, est conservée pendant le sommeil profond :
le tunnel s'ouvre dès que le Wi-Fi est connecté.

## Autonomie

Voir [le matériel](../hardware/README.md#autonomie-sur-piles). En bref :
avec la DEL d'alimentation du Super Mini retirée et l'anneau coupé par le
transistor, les 9 piles AAA au lithium (3 boîtiers de 3) devraient durer de 1 à 5 ans.
