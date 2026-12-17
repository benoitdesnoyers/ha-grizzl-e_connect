# Bouton géant pour la borne Grizzl-E

Bouton de Ø186 mm × 60 mm d'épaisseur (partie qu'on appuie : Ø140 mm),
imprimé en 3D, prévu pour l'extérieur à l'abri (sous un avant-toit). Toutes
les pièces entrent sur un plateau de 220 × 220 mm (Creality K1 SE). Une membrane
en TPU translucide, serrée entre le boîtier et la collerette, rend l'intérieur
étanche ; le capuchon appuie à travers la membrane sur trois microrupteurs.
Un pli circulaire dans la membrane lui permet de descendre sans s'étirer.
Trois ressorts guidés le font remonter, et leurs tiges limitent la course
à 2,5 mm pour protéger les leviers.

![Vue éclatée](apercus/assemblage.png)
![Coupe](apercus/coupe.png)

## Pièces à imprimer

| Pièce | Fichier | Matériau | Orientation |
| --- | --- | --- | --- |
| Boîtier | `stl/boitier.stl` | PETG | Fond sur le plateau |
| Plateau | `stl/plateau.stl` | PETG | À plat |
| Collerette | `stl/collerette.stl` | PETG | Déjà retournée (dessus sur le plateau) |
| Capuchon | `stl/capuchon.stl` | **PETG blanc ou naturel** | Déjà retourné (dessus sur le plateau) |
| Pastilles de ressort (× 3) | `stl/pastille.stl` | PETG ou PLA | Déjà retournée |
| Membrane | `stl/membrane.stl` | **TPU 95A naturel/transparent** | À plat, pli vers le haut |

Sur une imprimante ouverte comme le K1 SE, préfère le PETG à l'ASA : les
grandes pièces en ASA gondolent sans enceinte fermée. Aucun support n'est nécessaire : les surfaces sous la collerette et sous la
bride du capuchon sont à 45°. Pour le capuchon, imprime la paroi en plein
(6 périmètres à 0,4 mm) : la lumière sera plus uniforme.

Membrane en TPU : couches de 0,2 mm, remplissage 100 %, vitesse lente
(20–30 mm/s), rétraction faible ou désactivée, sans bordure. Le pli doit
être vers le haut, du côté du capuchon.

Tout est paramétrique dans `bouton-borne.scad` (OpenSCAD) : diamètres,
hauteurs, entrée du câble (`entree_cable = "dessous"` ou `"arriere"`),
dimensions des microrupteurs et de l'anneau de DEL.

## Matériel

| Qté | Pièce | Notes |
| --- | --- | --- |
| 1 | ESP32-C3 Super Mini | |
| 1 | Anneau WS2812B 24 DEL, Ø86 mm ext. / Ø72 mm int. | Anneau générique. Pour un autre anneau, ajuster `anneau_r_ext` / `anneau_r_int` et `nombre_del` dans ESPHome |
| 3 | Microrupteurs KW11 (20 × 10 × 6,4 mm) à levier | En parallèle |
| 3 | Ressorts de compression, Ø ext. 6 mm, longueur libre ≈ 15 mm, légers (fil 0,4–0,5 mm) | Assortiment de petits ressorts. Autres tailles : ajuster `ressort_d_ext` / `ressort_l_libre` |
| 1 | Bobine de TPU 95A naturel ou transparent | Pour la membrane (≈ 25 g). Variante : feuille de silicone translucide 0,5–1 mm découpée avec `gabarit-silicone.svg` |
| 1 | Presse-étoupe M12 (câbles de 3 à 6,5 mm) | Entrée du câble des piles (trou déjà prévu dans le boîtier) |
| 9 | Inserts filetés M3 à chaud | 6 pour la collerette, 3 pour les poteaux |
| 6 | Vis M3 × 10 à tête cylindrique | Collerette |
| 3 | Vis M3 × 6 | Plateau |
| 6 | Vis M2 × 8 + écrous | Microrupteurs |
| 1 | Résistance 330 Ω | Ligne de données des DEL |
| 1 | Condensateur 1000 µF 10 V | Du côté des piles, **avant** le transistor (voir Branchement) |
| 3 | Piles AA **au lithium** (Energizer Ultimate Lithium L91) | Prévues pour −40 °C. Pas d'alcalines (perdent beaucoup au froid et coulent), pas de NiMH (tension trop basse) |
| 1 | Boîtier pour 3 piles AA, avec couvercle et interrupteur | À l'extérieur du bouton, voir « Où mettre les piles » |
| 1 | Petite boîte de jonction étanche (IP65), si le boîtier de piles ne l'est pas | Pour le boîtier de piles |
| 1 | Câble à 2 conducteurs, Ø 3 à 6,5 mm | Des piles au bouton, par le presse-étoupe |
| 1 | Diode Schottky 1N5817 | Protège les piles quand l'USB est branché |
| 1 | MOSFET canal P « logic level » NDP6020P (TO-220) | Coupe l'anneau pendant le sommeil. Équivalents CMS : AO3401A ou SI2301 sur un adaptateur SOT-23 |
| 1 | MOSFET canal N 2N7000 (TO-92) | Commande le NDP6020P |
| 2 | Résistances 100 kΩ | Grille du NDP6020P, grille du 2N7000 |
| 1 | Résistance 1 MΩ et 1 résistance 470 kΩ | Diviseur pour mesurer les piles |
| 1 | Condensateur céramique 100 nF | Sur la mesure des piles |
| 1 | Résistance 10 kΩ | Rappel au 3,3 V du bouton (fiabilise le réveil) |
| 1 | Petit morceau de plaque à trous (≈ 30 × 40 mm) | Pour le transistor et les résistances |
| 2 | Vis murales 4 mm (#8) | Trous fraisés dans le fond, entraxe 100 mm (vertical) |
| 1 | Sachet de gel de silice | Contre la condensation |

## Branchement

Le bouton fonctionne sur **3 piles AA au lithium**. L'ESP32 dort en sommeil
profond ; un transistor coupe l'anneau pendant le sommeil, car ses 24 DEL
consomment encore environ 15 mA même éteintes.

```
Piles (+) ── interrupteur ── 1N5817 ──┬── broche 5V du Super Mini
          (anode côté piles, bague    ├── (+) condensateur 1000 µF
           côté ESP32)                ├── S (source) du NDP6020P
                                      ├── 100 kΩ ── G (grille) du NDP6020P
                                      └── 1 MΩ ──┬── GPIO0
                                                 ├── 470 kΩ ── GND
                                                 └── 100 nF ── GND

D (drain) du NDP6020P ── 5V de l'anneau WS2812
G (grille) du NDP6020P ── D (drain) du 2N7000
S (source) du 2N7000 ── GND
GPIO1 ──┬── G (grille) du 2N7000
        └── 100 kΩ ── GND

GPIO4 ── 330 Ω ── DIN de l'anneau
GPIO3 ──┬── NO des 3 microrupteurs (en parallèle)
        └── 10 kΩ ── broche 3V3

Piles (−) ── GND commun : GND de l'ESP32, GND de l'anneau, (−) du
             condensateur, COM des microrupteurs
```

- **Brochage** (vérifie la fiche technique de tes pièces) : NDP6020P vu de
  face, pattes vers le bas : G, D, S. 2N7000, face plate vers toi : S, G, D.
- Fonctionnement : GPIO1 à 1 → le 2N7000 conduit → la grille du NDP6020P est
  tirée à GND → l'anneau est alimenté. En sommeil, GPIO1 flotte, la
  résistance de 100 kΩ garde le 2N7000 bloqué et l'anneau est coupé.
- Le transistor coupe le **+** de l'anneau et non son GND : un anneau dont
  le GND est coupé peut s'alimenter par sa ligne de données.
- Le condensateur de 1000 µF va **du côté des piles**, avant le transistor.
  Placé après, il se chargerait d'un coup à chaque allumage de l'anneau et
  ferait chuter la tension assez pour redémarrer l'ESP32.
- La diode 1N5817 empêche l'USB de pousser du courant dans les piles. On
  peut donc brancher l'USB pour flasher sans retirer les piles.
- Piles neuves : environ 5,2 V après la diode, sous la limite de 5,3 V des
  WS2812. Le Super Mini fonctionne jusqu'à environ 3,5 V.
- N'utilise pas GPIO2, 8 et 9 : ce sont des broches de démarrage. Seules
  GPIO0 à GPIO5 peuvent réveiller l'ESP32-C3 : le bouton doit rester sur l'une d'elles.

### Retirer la DEL d'alimentation du Super Mini

Le Super Mini a une petite DEL rouge allumée dès qu'il est sous tension.
Aucun réglage logiciel ne l'éteint, et elle consomme à elle seule environ
1 à 3 mA : 20 à 50 fois plus que tout le reste en sommeil. Avec elle, les
piles dureraient de 1 à 4 mois au lieu d'années.

1. Branche la carte par USB pour la repérer : c'est la DEL **rouge** qui
   reste allumée en permanence. La bleue est reliée à GPIO8 ; laisse-la.
2. Débranche la carte.
3. Retire la DEL rouge, au choix :
   - **au fer à souder** : dépose une goutte de soudure qui couvre les deux
     extrémités de la DEL ; les deux soudures fondent en même temps et la DEL
     glisse avec la panne ;
   - **sans fer** : fais-la sauter avec la pointe d'un couteau de précision
     (de type X-Acto) ou casse-la avec une pince fine, en poussant
     **vers l'extérieur de la carte**, loin du régulateur et des autres composants.
   - Variante : retire plutôt la petite résistance en série avec la DEL ;
     l'effet est le même.
4. Rebranche l'USB : la DEL rouge reste éteinte, et l'ESP32 démarre
   normalement (la bleue clignote parfois au démarrage).

### Où mettre les piles

**Recommandé : dans un boîtier séparé**, sous le bouton et à l'abri, relié
par un câble à 2 conducteurs qui entre par le presse-étoupe M12 déjà prévu
dans le boîtier. On change les piles sans ouvrir le bouton ni toucher au
joint, et **aucune pièce imprimée ne change**.

Variante : dans le bouton, avec **3 piles AAA au lithium** (Energizer L92).
Le boîtier de piles doit faire au plus 13 mm de haut pour passer sous le
plateau (14 mm d'espace), et on le colle au fond avec du ruban double face.
Les AAA ont environ 40 % de la capacité des AA, et il faut ouvrir le bouton
pour les changer.

Les piles AA ne passent pas sous le plateau : avec leur boîtier, elles font
environ 16 mm de haut.

### Autonomie sur piles

| Situation | Consommation estimée |
| --- | --- |
| Sommeil profond (ESP32, régulateur du Super Mini, diviseur, condensateur) | 0,05 à 0,4 mA, soit 1 à 10 mAh par jour |
| Battement aux 12 h (environ 10 s connecté) | environ 0,5 mAh par jour |
| Un appui (connexion + 30 s d'anneau) | environ 2 à 3 mAh |

Avec environ 3000 mAh pour 3 AA au lithium, et quelques appuis par mois :
**environ 1 à 3 ans**. L'écart vient surtout du régulateur du Super Mini,
qui varie selon les lots. Pour connaître le vrai chiffre, mesure le courant
en sommeil avec un multimètre en série avec les piles (calibre µA ou mA).
Home Assistant avertit quand la tension passe sous 3,9 V, ou quand le
bouton ne donne plus de nouvelles depuis 25 h.

## Montage

1. Insère les inserts filetés à chaud : 6 sur le rebord du boîtier, 3 dans les poteaux.
2. Visse les microrupteurs sur les pattes du plateau, levier vers le haut,
   cosses à travers les fentes. Enfile un ressort sur chaque tige-guide et
   coiffe-le d'une pastille (tenon dans le ressort). Visse le plateau sur les
   poteaux et pose l'anneau de DEL dans son logement.
3. Ajuste la hauteur des microrupteurs dans les fentes : posé sur le rebord
   du boîtier, une règle doit **à peine** toucher les leviers (les pastilles,
   elles, la touchent franchement). Les rupteurs doivent cliquer quand on
   enfonce la règle d'environ 1,5 mm, avant la butée à 2,5 mm. Le capuchon de
   Ø140 pèse environ 60 g : choisis des ressorts un peu plus fermes si le
   retour est mou.
4. Retire la DEL d'alimentation du Super Mini (voir plus haut), flashe-le
   une première fois par USB, puis câble-le dans son berceau au fond. Soude
   le transistor, la diode et les résistances sur la plaque à trous et
   colle-la au fond. Fais entrer le câble des piles par le presse-étoupe,
   branche-le, puis ajoute le gel de silice.
5. Pose la membrane sur le rebord (pli vers le haut, trous alignés), le
   capuchon au centre, puis la collerette. Serre les 6 vis en étoile, sans écraser.
6. Fixe le boîtier au mur, entrée du câble vers le bas, et le boîtier de
   piles en dessous, à l'abri.

## Couleurs (configuration ESPHome `esphome/bouton-borne.yaml`)

Au repos, l'ESP32 dort et l'anneau est éteint. Un appui le réveille pendant
30 s (le compteur repart à chaque changement d'état de la borne).

| Couleur | État |
| --- | --- |
| Point vert qui tourne | Connexion à Home Assistant, juste après l'appui (quelques secondes) |
| Orange, clignotement lent | Problème : Home Assistant injoignable, borne indisponible ou en défaut, ou la borne n'a pas accepté la recharge |
| Vert, clignotement rapide | Recharge demandée, en attente qu'elle démarre |
| Vert qui respire | En recharge |
| Vert fixe | Recharge acceptée, mais le véhicule ne tire pas de courant (batterie pleine, etc.) |
| Bleu faible | Mode maintenance (mise à jour), le bouton ne dort pas |
