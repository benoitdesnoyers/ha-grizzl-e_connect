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
| Équerres de microrupteur (× 3) | `stl/support-micro.stl` | PETG | Déjà retournée (semelle sur le plateau de l'imprimante) |
| Bride de l'ESP32 | `stl/bride-esp.stl` | PETG | Déjà retournée (cadre sur le plateau de l'imprimante) |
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
| 1 | Anneau WS2812B 24 DEL, Ø86 mm ext. / Ø72 mm int. (LED-RING-24 d'Abra) | Anneau générique. Pour un autre anneau, ajuster `anneau_r_ext` / `anneau_r_int` et `nombre_del` dans ESPHome |
| 3 | Microrupteurs KW11 (20 × 10 × 6,4 mm) à levier **avec roulette** | En parallèle. Mesurés : 16 mm du centre des vis au dessus de la roulette, 2,5 mm au dessous du corps (`micro_trou_dessus` / `micro_trou_dessous`) |
| 3 | Ressorts de compression, Ø ext. 6 mm, longueur libre ≈ 15 mm, légers (fil 0,4–0,5 mm) | Assortiment de petits ressorts. Autres tailles : ajuster `ressort_d_ext` / `ressort_l_libre` |
| 1 | Bobine de TPU 95A naturel ou transparent | Pour la membrane (≈ 25 g). Variante : feuille de silicone translucide 0,5–1 mm découpée avec `gabarit-silicone.svg` |
| — | Silicone ou colle chaude | Bouche le trou du presse-étoupe, devenu inutile |
| 9 | Inserts filetés M3 à chaud | 6 pour la collerette, 3 pour les poteaux |
| 6 | Vis M3 × 10 à tête cylindrique | Collerette |
| 3 | Vis M3 × 6 | Plateau. Pas plus longues : elles toucheraient le fond des poteaux avant de serrer |
| 12 | Vis M2 × 10 + écrous | 6 pour les microrupteurs, 6 pour les équerres ; les écrous entrent dans des logements |
| 4 | Vis M2 × 6 + écrous | Anneau de DEL |
| 1 | Résistance 330 Ω | Ligne de données des DEL |
| 1 | Condensateur 1000 µF 10 V | Du côté des piles, **avant** le transistor (voir Branchement) |
| 3 | Piles AAA **au lithium** (Energizer Ultimate Lithium L92) | Prévues pour −40 °C. Pas d'alcalines (perdent beaucoup au froid et coulent), pas de NiMH (tension trop basse) |
| 1 | Boîtier pour 3 piles AAA côte à côte, ouvert (sans couvercle) | **Au plus 52 × 37 mm et 13 mm de haut**, fils compris (14 mm sous le plateau). Par exemple Pololu n° 1144 (52 × 37 × 13 mm). Mesure avant d'acheter |
| 1 | Diode Schottky 1N5819 (ou 1N5817) | Protège les piles quand l'USB est branché |
| — | Colle chaude | Pour fixer le boîtier de piles par les côtés (pas de ruban dessous : il ne reste que 1 mm) |
| 1 | MOSFET canal P FQP27P06 (TO-220) | Coupe l'anneau pendant le sommeil. NDP6020P (« logic level », plus de marge quand les piles faiblissent) si tu le trouves |
| 1 | MOSFET canal N 2N7000 (TO-92) | Commande le FQP27P06 |
| 2 | Résistances 100 kΩ | Grille du FQP27P06, grille du 2N7000 |
| 1 | Résistance 1 MΩ et 1 résistance 470 kΩ | Diviseur pour mesurer les piles |
| 1 | Condensateur céramique 100 nF | Sur la mesure des piles |
| 1 | Résistance 10 kΩ | Rappel au 3,3 V du bouton (fiabilise le réveil) |
| 2 | Vis murales 4 mm (#8) | Trous fraisés dans le fond, entraxe 100 mm (vertical) |
| 1 | Sachet de gel de silice | Contre la condensation |

## Branchement

Le bouton fonctionne sur **3 piles AAA au lithium** en série. L'ESP32 dort en sommeil
profond ; un transistor coupe l'anneau pendant le sommeil, car ses 24 DEL
consomment encore environ 15 mA même éteintes.

![Schéma électrique](apercus/schema-electrique.png)

Version à imprimer : [`schema-electrique.svg`](schema-electrique.svg).

```
Piles (+) ── 1N5819 ────┬── broche 5V du Super Mini
  (anode côté piles,    │
   bague côté ESP32)    │
                        ├── (+) condensateur 1000 µF
                        ├── S (source) du FQP27P06
                        ├── 100 kΩ ── G (grille) du FQP27P06
                        └── 1 MΩ ──┬── GPIO0
                                   ├── 470 kΩ ── GND
                                   └── 100 nF ── GND

D (drain) du FQP27P06 ── 5V de l'anneau WS2812
G (grille) du FQP27P06 ── D (drain) du 2N7000
S (source) du 2N7000 ── GND
GPIO1 ──┬── G (grille) du 2N7000
        └── 100 kΩ ── GND

GPIO4 ── 330 Ω ── DIN de l'anneau
GPIO3 ──┬── NO des 3 microrupteurs (en parallèle)
        └── 10 kΩ ── broche 3V3

Piles (−) ── GND commun : GND de l'ESP32, GND de l'anneau, (−) du
             condensateur, COM des microrupteurs
```

- Le FQP27P06 n'est pas « logic level » : il conduit bien avec des piles
  neuves (environ 5 V sur sa grille), moins bien quand elles faiblissent.
  Si l'anneau pâlit, c'est un signe de piles usées.
- **Brochage** (vérifie la fiche technique de tes pièces) : FQP27P06 vu de
  face, pattes vers le bas : G, D, S. 2N7000, face plate vers toi : S, G, D.
- Fonctionnement : GPIO1 à 1 → le 2N7000 conduit → la grille du FQP27P06 est
  tirée à GND → l'anneau est alimenté. En sommeil, GPIO1 flotte, la
  résistance de 100 kΩ garde le 2N7000 bloqué et l'anneau est coupé.
- Le transistor coupe le **+** de l'anneau et non son GND : un anneau dont
  le GND est coupé peut s'alimenter par sa ligne de données.
- Le condensateur de 1000 µF va **du côté des piles**, avant le transistor.
  Placé après, il se chargerait d'un coup à chaque allumage de l'anneau et
  ferait chuter la tension assez pour redémarrer l'ESP32.
- La diode 1N5819 empêche l'USB de pousser du courant dans les piles. On
  peut donc brancher l'USB pour flasher sans retirer les piles.
- Pour plus d'autonomie, un 2e boîtier de 3 AAA se branche en parallèle,
  **avec sa propre diode** (deux piles au lithium ne doivent jamais se
  recharger l'une l'autre) ; sa place est en pointillé sur le gabarit.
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

Les piles sont **dans le bouton, sous le plateau**, sans aucun changement aux
pièces imprimées. Il y a 14 mm de hauteur sous le plateau : un boîtier de
3 piles AAA (environ 12 mm) y passe, un boîtier de piles AA (environ 16 mm) non.

![Gabarit des piles](apercus/gabarit-piles.png)

Imprime `gabarit-piles.svg` **à 100 %** (vérifie la barre de 50 mm),
découpe le cercle noir et pose-le au fond du boîtier, le « BAS » du côté du
trou du presse-étoupe. Il place le boîtier de piles (et la place d'un 2e,
facultatif) et la zone des transistors (« Plaque »)
à environ 4 mm des poteaux, du berceau de l'ESP32, des vis murales, des
pattes des microrupteurs (en rouge) et de l'écrou du presse-étoupe.

- Fixe le boîtier au mur **avant** de coller les piles : les vis murales
  restent dégagées, mais c'est plus simple.
- Passe les fils entre les boîtiers, jamais par-dessus : il ne reste
  qu'environ 1 mm sous le plateau.
- Il n'y a pas d'interrupteur : mets les piles en dernier, juste avant de
  refermer. L'anneau s'allume 2 s en vert si tout est connecté.
- Pour changer les piles, il faut ouvrir le bouton (6 vis de la collerette)
  et remettre la membrane bien à plat.

### Autonomie sur piles

| Situation | Consommation estimée |
| --- | --- |
| Sommeil profond (ESP32, régulateur du Super Mini, diviseur, condensateur) | 0,05 à 0,4 mA, soit 1 à 10 mAh par jour |
| Battement aux 12 h (environ 10 s connecté) | environ 0,5 mAh par jour |
| Un appui (connexion + 30 s d'anneau) | environ 2 à 3 mAh |

Avec environ 1200 mAh pour 3 AAA au lithium, et quelques appuis par mois :
**au moins 4 mois dans le pire cas**, et souvent bien plus (jusqu'à environ
2 ans si le régulateur est sobre). Le froid retire un peu de capacité en
hiver. Si la mesure en sommeil dépasse 0,3 mA, ajoute le 2e boîtier. L'écart vient surtout du régulateur du Super Mini,
qui varie selon les lots. Pour connaître le vrai chiffre, mesure le courant
en sommeil avec un multimètre en série avec les piles (calibre µA ou mA).
Home Assistant avertit quand la tension passe sous 3,9 V, ou quand le
bouton ne donne plus de nouvelles depuis 25 h.

## Montage

1. Insère les inserts filetés à chaud : 6 sur le rebord du boîtier, 3 dans les poteaux.
2. Prépare le plateau **hors du boîtier** :
   - Visse chaque microrupteur sur la face plate d'une équerre, roulette vers
     le haut, vis au milieu des fentes : vis M2 × 10 du côté du microrupteur,
     écrou glissé dans la rainure hexagonale.
   - Pose l'équerre **sur le dessus** du plateau : semelle à plat dessus, partie
     verticale qui descend dans l'encoche, microrupteur vers l'extérieur. Passe deux vis M2 × 10 **par
     dessous** (têtes noyées), écrous dans les logements du dessus.
   - Soude les fils (DI, 5V, GND) au dos de l'anneau et passe-les dans une des
     deux fentes en arc, situées entre les trous de vis. Aligne les 4 trous de
     l'anneau sur ceux du plateau (deux positions possibles, à 180° : choisis
     celle où les pastilles soudées sont au-dessus d'une fente). Visse en
     M2 × 6, écrous dessous. Avec un 2e boîtier de piles, laisse vide le trou
     situé au-dessus de lui.
   - Visse le plateau sur les poteaux (M3 × 6), enfile un ressort sur chaque
     tige-guide et coiffe-le d'une pastille (tenon dans le ressort).

![Plateau équipé](apercus/plateau.png)

3. Ajuste la hauteur des microrupteurs dans les fentes : posé sur le rebord
   du boîtier, une règle doit **à peine** toucher les roulettes (les pastilles,
   elles, la touchent franchement). Les rupteurs doivent cliquer quand on
   enfonce la règle d'environ 1,5 mm, avant la butée à 2,5 mm. Pour régler
   (± 1,5 mm), ressors le plateau : les vis sont accessibles par les encoches. Le capuchon de
   Ø140 pèse environ 60 g : choisis des ressorts un peu plus fermes si le
   retour est mou.
4. Retire la DEL d'alimentation du Super Mini (voir plus haut), flashe-le
   une première fois par USB, puis câble-le dans son berceau au fond. Soude
   les transistors, la diode et les résistances directement sur les fils
   (« en l'air »), isole chaque soudure avec de la gaine thermorétractable,
   et colle le tout au fond, dans la zone « Plaque » du gabarit. Colle le
   boîtier de piles selon le gabarit, bouche le trou du presse-étoupe au
   silicone ou à la colle chaude, puis ajoute le gel de silice. Les piles
   vont en dernier.
   Pour retenir l'ESP32 : pose-le à plat dans le berceau (fils soudés par le
   dessus, sans barrettes), port USB-C vers l'ouverture. Coiffe le berceau avec
   la bride, ouverture du même côté, et descends-la jusqu'à ce que ses 4 patins
   touchent les coins de la carte, sans la faire plier. Mets un point de
   silicone neutre de chaque côté, entre la bride et le fond du boîtier.
   Pour retirer la carte, coupe le silicone au couteau.

![Bride de l'ESP32](apercus/bride-esp.png)

5. Pose la membrane sur le rebord (pli vers le haut, trous alignés), le
   capuchon au centre, puis la collerette. Serre les 6 vis en étoile, sans écraser.
6. Fixe le boîtier au mur, côté presse-étoupe vers le bas (fais-le avant
   de coller les piles, à l'étape 4).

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
