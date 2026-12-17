# Configuration ESPHome du bouton

`bouton-borne.yaml` est la configuration de l'ESP32-C3 Super Mini du
[bouton géant](../hardware/README.md).

## Ce que fait le bouton

C'est un **bouton d'urgence** pour dépasser l'horaire : quand la borne est en
**Planifié**, un appui (court ou long) lance une recharge immédiate, comme
« Recharge » dans l'application. La borne revient d'elle-même à l'horaire à
la fin de cette recharge.

Le bouton ne fait jamais rien d'autre : il n'arrête pas une recharge et ne
change pas l'horaire.

| Mode de la borne | Appui sur le bouton |
| --- | --- |
| Planifié | Lance la recharge (flash blanc, puis vert) |
| Recharge | Rien ; deux flashs verts pour confirmer qu'elle est déjà active |
| Arrêt, défaut, inconnu | Rien ; flashs rouges |

Le bouton lit trois entités de l'intégration Grizzl-E Connect (mode, statut,
problème) et demande le mode « Recharge » à Home Assistant
(`select.select_option`). Le seul réglage exposé dans Home Assistant est la
**Luminosité max** de l'anneau (60 % par défaut).

## Installation

1. Dans le module complémentaire **ESPHome Device Builder**, crée un appareil,
   puis remplace sa configuration par `bouton-borne.yaml`.
2. Ajoute les clés de `secrets.example.yaml` dans les secrets d'ESPHome.
3. Vérifie les substitutions en haut du fichier : noms des entités (page de
   l'appareil Grizzl-E dans Home Assistant), broches, nombre de DEL.
4. Premier flash par USB, puis les mises à jour par Wi-Fi.
5. Dans Home Assistant, ajoute l'intégration ESPHome avec l'adresse
   WireGuard du bouton (`10.6.0.20` par défaut), puis
   **Configurer → Autoriser l'appareil à effectuer des actions Home Assistant**.

## Réseau : WireGuard

Le bouton est chez ta mère, Home Assistant chez toi. L'ESP32 ouvre lui-même
un tunnel WireGuard vers ton réseau : rien à configurer sur le routeur de ta mère.

De ton côté :

- un serveur WireGuard (module complémentaire WireGuard de Home Assistant,
  ou ton routeur), joignable de l'extérieur (port UDP 51820 redirigé,
  adresse IP fixe ou DDNS dans `wg_endpoint`) ;
- un pair pour le bouton avec l'adresse `10.6.0.20/32` ; ses clés vont dans
  `secrets.yaml` ;
- Home Assistant doit pouvoir joindre le sous-réseau `10.6.0.0/24` (c'est le
  cas si le serveur WireGuard tourne sur la même machine ou sur le routeur).

Si le tunnel ou Home Assistant tombe, l'anneau clignote en orange. L'ESP32
redémarre après 15 min sans tunnel ou 30 min sans Home Assistant.
