# ESPHome : bouton borne V2

- `bouton-borne-v2.yaml` : configuration de l'ESP32.
- `home-assistant-bouton-borne-v2.yaml` : paquet Home Assistant. Il peut cohabiter
  avec celui de la V1 : les sujets MQTT et les entités sont distincts.

Les secrets sont ceux de la V1, plus `adresse_bouton_v2`.

## Fonctionnement

Le bouton **dort**. Un appui le réveille, l'anneau tourne en vert pendant qu'il se
connecte, puis la recharge est demandée. Il se rendort 30 s après le dernier
changement d'état. Les couleurs sont celles de la V1.

Toutes les 12 h, il envoie la tension des piles sans allumer l'anneau. Home
Assistant avertit sous 4,1 V, ou sans nouvelles depuis environ une journée.

Il dort aussi quand l'USB-C est branché : l'USB épargne les piles, mais ne
rend pas le bouton plus rapide.

## Mises à jour

- **Par Wi-Fi** : active **Bouton borne V2 - Maintenance** dans Home Assistant, puis
  appuie sur le bouton. L'anneau devient bleu faible : installe, puis désactive
  Maintenance. Ne l'oublie pas, elle vide les piles.
- **Par USB** : l'ESP32 endormi n'apparaît pas sur l'ordinateur. Tiens **BOOT**
  enfoncé, appuie sur **RESET**, puis relâche **BOOT**.
