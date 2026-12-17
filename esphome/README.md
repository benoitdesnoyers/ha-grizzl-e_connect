# Configuration ESPHome du bouton

`bouton-borne.yaml` est la configuration de l'ESP32-C3 Super Mini du
[bouton géant](../hardware/README.md).

## Ce que fait le bouton

Le bouton lit trois entités de l'intégration Grizzl-E Connect (mode, statut,
problème) et demande un changement de mode à Home Assistant
(`select.select_option`). Toute la logique de la borne reste dans l'intégration.

Réglages exposés dans Home Assistant (appareil « Bouton borne ») :

| Réglage | Effet |
| --- | --- |
| Action du bouton | **Recharge ↔ Planifié** (défaut) ou **Recharge ↔ Arrêt** pour l'appui court |
| Appui long = Arrêt | Un appui de 2 s met la borne en Arrêt (activé par défaut) |
| Luminosité max | Plafond de luminosité de l'anneau (60 % par défaut) |

Ces réglages sont conservés au redémarrage. Tu peux changer d'idée sans
reflasher.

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
