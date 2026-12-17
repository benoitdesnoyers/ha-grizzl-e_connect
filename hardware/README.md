# Bouton géant pour la borne Grizzl-E

Bouton de Ø186 mm × 60 mm d'épaisseur (partie qu'on appuie : Ø140 mm),
imprimé en 3D, prévu pour l'extérieur à l'abri (sous un avant-toit). Toutes
les pièces entrent sur un plateau de 220 × 220 mm (Creality K1 SE). Une feuille de silicone
translucide, serrée entre le boîtier et la collerette, rend l'intérieur
étanche ; le capuchon appuie à travers la feuille sur trois microrupteurs.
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
| Pastilles de ressort (× 3) | `stl/pastille.stl` | PETG | Déjà retournée |

Sur une imprimante ouverte comme le K1 SE, préfère le PETG à l'ASA : les
grandes pièces en ASA gondolent sans enceinte fermée. Aucun support n'est nécessaire : les surfaces sous la collerette et sous la
bride du capuchon sont à 45°. Pour le capuchon, imprime la paroi en plein
(6 périmètres à 0,4 mm) : la lumière sera plus uniforme.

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
| 1 | Feuille de silicone **translucide** 0,5–1 mm, au moins 190 × 190 mm | Découper avec `gabarit-silicone.svg` (imprimer à 100 %) |
| 1 | Presse-étoupe M12 (PG7) | Pour le câble d'alimentation |
| 9 | Inserts filetés M3 à chaud | 6 pour la collerette, 3 pour les poteaux |
| 6 | Vis M3 × 10 à tête cylindrique | Collerette |
| 3 | Vis M3 × 6 | Plateau |
| 6 | Vis M2 × 8 + écrous | Microrupteurs |
| 1 | Résistance 330 Ω | Ligne de données des DEL |
| 1 | Condensateur 1000 µF 10 V | Sur le 5 V, près de l'anneau |
| 1 | Alimentation 5 V 2 A | Câble à 2 fils à travers le presse-étoupe |
| 2 | Vis murales 4 mm (#8) | Trous fraisés dans le fond, entraxe 100 mm (vertical) |
| 1 | Sachet de gel de silice | Contre la condensation |

## Branchement

```
Alimentation 5 V (+) ──┬── 5V  (ESP32-C3 Super Mini)
                       ├── 5V  (anneau WS2812)
                       └── (+) condensateur 1000 µF
Alimentation 5 V (−) ──┬── GND (ESP32)
                       ├── GND (anneau)
                       ├── (−) condensateur
                       └── COM des 3 microrupteurs
GPIO4 ── 330 Ω ── DIN de l'anneau
GPIO3 ── NO des 3 microrupteurs (en parallèle)
```

- N'utilise pas GPIO2, 8 et 9 : ce sont des broches de démarrage.
- Les WS2812 acceptent presque toujours un signal de 3,3 V. Si l'anneau
  scintille, ajoute un convertisseur de niveau (74AHCT125).
- Flashe l'ESP32 par USB **avant** de brancher l'alimentation 5 V ; les mises
  à jour suivantes se font par Wi-Fi.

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
4. Câble l'ESP32 dans son berceau au fond, passe le câble d'alimentation par
   le presse-étoupe, ajoute le gel de silice.
5. Pose la feuille de silicone sur le rebord (trous alignés), le capuchon
   au centre, puis la collerette. Serre les 6 vis en étoile, sans écraser.
6. Fixe le boîtier au mur, presse-étoupe vers le bas.

## Couleurs (configuration ESPHome `esphome/bouton-borne.yaml`)

| Couleur | État |
| --- | --- |
| Vert qui respire | En recharge |
| Vert fixe | Recharge demandée (en attente du véhicule) |
| Bleu | Planifié |
| Rouge faible | Arrêt |
| Rouge clignotant | Borne en défaut ou indisponible |
| Orange lent | Home Assistant injoignable |
| Blanc clignotant | Commande envoyée, en attente de confirmation |
