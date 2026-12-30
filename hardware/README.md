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
| 9 | Inserts filetés M3 à chaud | 6 pour la collerette, 3 pour les poteaux |
| 6 | Vis M3 × 10 à tête cylindrique | Collerette |
| 3 | Vis M3 × 6 | Plateau. Pas plus longues : elles toucheraient le fond des poteaux avant de serrer |
| 12 | Vis M2 × 10 + écrous | 6 pour les microrupteurs, 6 pour les équerres ; les écrous entrent dans des logements |
| 4 | Vis M2 × 6 + écrous | Anneau de DEL |
| 1 | Résistance 330 Ω | Ligne de données des DEL |
| 1 | Condensateur 1000 µF 10 V | Sur le 5 V, près de l'anneau |
| 1 | Chargeur USB 5 V, 2 A ou plus | Branché sur une prise, à l'abri |
| 1 | Câble USB-C assez long jusqu'au bouton | Fiche mince du côté de l'ESP32 ; elle doit passer dans le trou de 12,5 mm |
| — | Silicone neutre | Fixe la bride de l'ESP32 et bouche le tour du câble |
| 1 | Résistance 10 kΩ | Rappel au 3,3 V du bouton (signal plus stable) |
| 2 | Vis murales 4 mm (#8) | Trous fraisés dans le fond, entraxe 100 mm (vertical) |
| 1 | Sachet de gel de silice | Contre la condensation |

## Branchement

L'ESP32 est alimenté en permanence par sa prise **USB-C**. L'anneau prend son
5 V sur la broche **5V** du Super Mini.

![Schéma électrique](apercus/schema-electrique.png)

Version à imprimer : [`schema-electrique.svg`](schema-electrique.svg).

```
Chargeur USB 5 V ══ câble USB-C ══> prise USB-C de l'ESP32-C3 Super Mini

Broche 5V  (ESP32) ──┬── 5V de l'anneau WS2812
                     └── (+) condensateur 1000 µF
Broche GND (ESP32) ──┬── GND de l'anneau
                     ├── (−) condensateur
                     └── COM des 3 microrupteurs
GPIO4 ── 330 Ω ── DI de l'anneau
GPIO3 ──┬── NO des 3 microrupteurs (en parallèle)
        └── 10 kΩ ── broche 3V3
```

- N'utilise pas GPIO2, 8 et 9 : ce sont des broches de démarrage.
- Tout le courant de l'anneau passe par la carte : garde `luminosite_max` à
  0,6 ou moins.
- **Attention :** la configuration `esphome/bouton-borne.yaml` est encore celle
  de la version sur piles (sommeil profond, mesure des piles sur GPIO0).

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
     M2 × 6, écrous dessous.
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
4. Flashe l'ESP32 une première fois par USB et teste le montage. Passe le câble
   USB-C par le trou du boîtier et vérifie que la fiche entre à fond une fois la
   carte dans son berceau ; au besoin, élargis l'ouverture du berceau et cale la
   carte de 1 mm. Fixe le câble au fond pour qu'il ne tire pas sur la prise,
   bouche le trou au silicone, puis ajoute le gel de silice.

   Pour retenir l'ESP32 : pose-le à plat dans le berceau (fils soudés par le
   dessus, sans barrettes), port USB-C vers l'ouverture. Coiffe le berceau avec
   la bride, ouverture du même côté, et descends-la jusqu'à ce que ses 4 patins
   touchent les coins de la carte, sans la faire plier. Mets un point de
   silicone neutre de chaque côté, entre la bride et le fond du boîtier.
   Pour retirer la carte, coupe le silicone au couteau.

![Bride de l'ESP32](apercus/bride-esp.png)

5. Pose la membrane sur le rebord (pli vers le haut, trous alignés), le
   capuchon au centre, puis la collerette. Serre les 6 vis en étoile, sans écraser.
6. Fixe le boîtier au mur, côté presse-étoupe vers le bas.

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
