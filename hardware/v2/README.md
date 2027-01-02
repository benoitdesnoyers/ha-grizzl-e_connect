# Bouton borne V2 : sans fil, compact

Prototype : vérifié dans le modèle 3D, mais rien n'a encore été imprimé ni essayé. La V1
(dossier parent) ne change pas.

![Vue éclatée](apercus/eclate.png)
![Détails](apercus/details.png)

| | V1 | V2 |
|---|---|---|
| Diamètre | 186 mm | 130 mm |
| Partie visible du bouton | 140 mm | 92 mm |
| Épaisseur totale | 60 mm | 48 mm, braquette comprise |
| Hauteur libre sous le plateau | 14 mm | 18 mm |
| Dessus des DEL au capuchon | environ 35 mm | 13 mm |
| Dessus du capuchon | 2,4 mm | 1,6 mm |

## Requis

1. Plus petit que la V1, avec le même matériel.
2. ESP32 sous le plateau, tenu par ses deux bouts sans toucher aux soudures, prise
   USB-C face au trou, **antenne dégagée**.
3. Anneau de DEL vissé au plateau, près d'un capuchon mince ; microrupteurs à l'intérieur
   de l'anneau. **L'anneau, abandonné dans la V1,
   revient dans la V2.**
4. Membrane en TPU contre les intempéries.
5. Place pour la boîte de 3 piles AAA sous le plateau ; piles et USB-C.
6. **Braquette vissée au mur. Le bouton s'y accroche et s'en détache sans outil,
   sans toucher aux vis intérieures.**
7. Assez de place pour souder le condensateur, les transistors et les résistances.

## Impression (aucun support)

Les STL sont déjà orientés. Commence par le **plateau** et la **bride**, pour
essayer l'ESP32, les microrupteurs et l'anneau.

| Pièce | Qté | Matériau | Notes |
|---|---|---|---|
| `stl/plateau.stl` | 1 | PETG | Dessus sur le lit ; 4 périmètres, pattes solides |
| `stl/bride.stl` | 1 | PETG (pas de PLA) | Couchée sur le côté, 100 % de remplissage |
| `stl/pion.stl` | 4 | PETG ou PLA | Ajouter une bordure |
| `stl/boitier.stl` | 1 | PETG ou ASA | Dos sur le lit ; les glissières se font en pont |
| `stl/braquette.stl` | 1 | PETG (pas de PLA) | À plat, 4 périmètres, 50 % ou plus |
| `stl/capuchon.stl` | 1 | PETG blanc ou naturel | Dessus sur le lit ; paroi pleine |
| `stl/collerette.stl` | 1 | PETG ou ASA | |
| `stl/membrane.stl` | 1 | TPU 95A naturel | 100 %, lent, pli vers le haut |

## Matériel

Récupéré de la V1 : ESP32-C3 Super Mini, anneau 24 DEL, 3 microrupteurs, C1,
résistances de 330 Ω et 10 kΩ.

- Vis : 6 M3 × 10 (collerette), 3 M3 × 6 (plateau), 9 inserts M3, 2 vis murales n° 8 à tête fraisée, 6 M2 × 10 et
  écrous (microrupteurs), 4 M2 × 6 et écrous (anneau).
- 4 ressorts Ø6 × 15 mm, légers.
- 1 plaque perforée au pas de 2,54 mm, coupée à **60 × 20 mm** (23 × 7 trous).
- 3 piles AAA **au lithium** (Energizer L92). Pas d'alcalines (froid, fuites),
  pas de rechargeables (tension trop basse). Boîtier d'au plus 62 × 37 × 16 mm.
- 1 diode 1N5819, 1 MOSFET canal P FQP27P06, 1 MOSFET canal N 2N7000.
- Résistances : 2 × 100 kΩ, 1 × 1 MΩ, 1 × 470 kΩ. 1 condensateur de 100 nF.

## Branchement

![Schéma](apercus/schema-electrique.png)

Version à imprimer : [`schema-electrique.svg`](schema-electrique.svg).

- **NO est habituellement la patte du milieu** des microrupteurs. Vérifie au
  multimètre : avec C, pas de bip au repos, bip levier enfoncé. NC reste libre.
- FQP27P06 de face, pattes vers le bas : G, D, S. 2N7000, face plate vers toi :
  S, G, D. Vérifie la fiche technique. La languette du FQP27P06 est reliée à D :
  isole-la.
- **Retire la DEL rouge d'alimentation du Super Mini** : elle consomme 1 à 3 mA
  en permanence et viderait les piles en quelques semaines.
- C1 va **avant** les transistors : placé côté anneau, il ferait chuter la
  tension à chaque allumage.
- La mesure des piles est prise avant la diode : elle reste juste quand l'USB
  est branché.

## Plaque des composants

Tout se soude **sur l'établi** ; la plaque se pose ensuite au fond du boîtier, sous
l'ESP32. Les deux bouts ont environ 14 mm de hauteur libre, le milieu **3 mm seulement**.

| Zone | Composants |
|---|---|
| Bout gauche | FQP27P06 couché, 2N7000, 2 × 100 kΩ |
| Milieu (40 mm) | À plat : 1N5819, 1 MΩ, 470 kΩ, 100 nF, 330 Ω, 10 kΩ |
| Bout droit | C1 couché (au plus Ø10 × 20 mm) |

Fils à prévoir (souples, environ 10 cm) :

- vers l'ESP32 : 5V, GND, 3V3, GPIO0, GPIO1, GPIO3, GPIO4 ;
- vers l'anneau : 5V (sortie du FQP27P06), GND, DI ;
- vers les microrupteurs : un fil pour les 3 NO, un pour les 3 C ;
- vers les piles : + et −.

Un petit connecteur sur les fils des piles permet de sortir le plateau sans dessouder.

## Antenne Wi-Fi

L'antenne est au bout de la carte opposé à l'USB, à l'endroit gravé « ANTENNE ». Dans
le modèle, rien de métallique n'est à moins de 10 mm (16 mm pour les microrupteurs, les piles
et l'anneau). **Garde cet endroit libre : aucun fil ni composant devant ou derrière**,
et fais passer les fils par les côtés. Un mur ou un revêtement en métal derrière le bouton
affaiblira quand même le signal : vérifie « Signal Wi-Fi » dans Home Assistant.

## Montage

1. Pose les inserts : 6 sur le rebord du boîtier, 3 dans les poteaux.
2. Soude deux fils à chaque microrupteur (C et NO), avant de le poser.
3. Glisse les écrous M2 dans leurs logements hexagonaux et visse les 3 microrupteurs, **avec
   le plateau hors du boîtier**. Les têtes sont du côté opposé à l'ESP32 : petit
   tournevis, manche d'au plus 12 mm. Mesure la hauteur : le haut des roulettes doit être à
   **7 mm du dessus du plateau**, à peine au ras du rebord du boîtier (réglage ± 1,5 mm).
4. Soude les fils de l'anneau, passe-les dans une fente en arc, visse l'anneau.
5. Soude les fils de l'ESP32 : ils sortent **côté plateau**, puis vers les côtés. Coupe à ras
   côté composants.
6. Pose l'ESP32, composants visibles : glisse le bout de l'antenne dans les deux rainures, carte
   légèrement en angle, puis rabats le côté USB. Pose la bride sur la prise et pousse
   jusqu'au déclic des deux côtés. Si la carte n'entre pas, son bord a peut-être des
   soudures ou des composants : ne force pas.
7. Pose la plaque sur ses 4 pieds, avec deux points de colle chaude. Mets les piles dans leur
   cadre, avec un morceau de mousse mince par-dessus : il reste 2 mm.
8. Visse le plateau (« HAUT » vers le haut ; il ne s'aligne que dans un sens). Aucun fil ne doit
   être coincé. Mets un ressort dans chacun des 4 logements, puis un pion, tige dans le ressort.
9. Pose la membrane, puis le capuchon : sa petite rainure **vers le bas**,
   du côté du trou USB-C. Ses 3 pattes tombent alors au-dessus des roulettes. Ajoute la
   collerette, dent dans la rainure, et serre en étoile.
10. Essaie le clic au centre **et sur les bords**. Si un bord ne clique pas, remonte un
    peu les microrupteurs.

La fiche USB-C se branche de l'extérieur, à travers le trou du bas.

### Essai électrique, avant de refermer

À faire sans piles ni USB, puis après chaque ajout (ESP32, C1, transistors, anneau) :
mesure entre **5V et GND**. Un bip bref est normal (C1 se charge) ; un bip continu est un
court-circuit. Bande grise de C1 au **GND**. Ajoute l'anneau en dernier.

### Accrocher au mur

![Braquette](apercus/braquette.png)

1. Visse la braquette au mur, « HAUT » vers le haut, avec 2 vis n° 8 à tête fraisée
   (entraxe de 100 mm, comme la V1). Les têtes ne doivent pas dépasser. Le trou du bas
   est allongé pour la mise à niveau. Ne serre pas au point de la plier.
2. Pose le dos du bouton à plat dessus, environ 14 mm trop haut, puis fais-le
   descendre jusqu'au déclic.
3. Pour l'enlever, pousse **vers la droite** la languette qui dépasse en dessous, puis
   soulève le bouton de 14 mm. Débranche d'abord l'USB-C, s'il y en a un.

Le trou du câble n'est pas étanche : bouche-le (mousse, silicone) autour du câble,
ou complètement si le bouton marche seulement sur piles.

Le code et les essais : [`esphome/v2`](../../esphome/v2/README.md).
