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

## Premier essai

1. Dans Home Assistant, installe le paquet `home-assistant-bouton-borne-v2.yaml` comme celui de
   la V1 ([installation](../README.md#installation)), vérifie les noms d'entités et
   redémarre.
2. Dans ESPHome Device Builder, crée un **nouvel** appareil avec `bouton-borne-v2.yaml`, et
   ajoute `adresse_bouton_v2` aux secrets.
3. Flashe par USB. Validée avec ESPHome 2026.12, la configuration n'a **jamais été compilée au
   complet** : si une version plus récente donne une erreur, garde le message exact.
4. Active **Maintenance** dans Home Assistant, sinon l'ESP32 s'endort et la console USB se coupe.
5. Sans microrupteur, simule un appui : touche GPIO3 et GND avec un fil. La console doit montrer
   « Appuyé », puis « État reçu ».
6. Désactive Maintenance : il doit s'endormir, et un appui doit le réveiller.

La suite des tests : [`hardware/v2`](../../hardware/v2/README.md#reprendre-ici).

## Mises à jour

- **Par Wi-Fi** : active **Bouton borne V2 - Maintenance** dans Home Assistant, puis
  appuie sur le bouton. L'anneau devient bleu faible : installe, puis désactive
  Maintenance. Ne l'oublie pas, elle vide les piles.
- **Par USB** : l'ESP32 endormi n'apparaît pas sur l'ordinateur. Tiens **BOOT**
  enfoncé, appuie sur **RESET**, puis relâche **BOOT**.
