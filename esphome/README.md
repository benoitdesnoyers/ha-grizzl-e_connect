# Configuration ESPHome du bouton

`bouton-borne.yaml` est la configuration de l'ESP32-C3 Super Mini du
[bouton géant](../hardware/README.md).

## Ce que fait le bouton

C'est un **bouton d'urgence** pour dépasser l'horaire. Au repos, l'anneau est
éteint. Un appui (court ou long) le réveille :

| État de la borne au réveil | Ce que fait le bouton | Anneau |
| --- | --- | --- |
| Problème : Home Assistant injoignable, borne indisponible ou en défaut | Rien | Orange, clignotement lent |
| En recharge (planifiée ou non) | Rien | Vert qui respire |
| Planifié ou Arrêt | Lance la recharge (comme « Recharge » dans l'application) | Vert, clignotement rapide jusqu'au début de la recharge, puis vert qui respire |

Si la borne accepte la recharge mais que le véhicule ne tire pas de courant
(batterie pleine, par exemple), l'anneau reste **vert fixe**. Si la borne
n'est toujours pas passée en Recharge après 60 s, ou si elle revient en
Planifié ou en Arrêt pendant l'éveil, l'anneau passe à l'**orange lent**.

Une fois éveillé, l'anneau reste allumé **30 s**. Le compteur repart à zéro
à chaque changement du mode, du statut, de « véhicule branché » ou de « en
recharge ». Après 30 s sans changement, l'anneau s'éteint.

Le bouton n'arrête jamais une recharge et ne change pas l'horaire : la borne
revient d'elle-même à l'horaire à la fin de la recharge.

Le seul réglage exposé dans Home Assistant est la **Luminosité max** de
l'anneau (60 % par défaut).

### Pourquoi une veille de l'affichage et pas un sommeil profond

L'ESP32 reste connecté pendant la veille ; seul l'anneau s'éteint. En sommeil
profond, chaque appui devrait attendre le Wi-Fi, le tunnel WireGuard puis la
reconnexion de Home Assistant, qui revient à son propre rythme (souvent
plusieurs dizaines de secondes sans mDNS entre les deux réseaux). Comme le
bouton est alimenté par USB, le sommeil profond n'économiserait rien d'utile.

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
