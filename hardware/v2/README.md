# Bouton borne V2 : sans fil, compact

Prototype : rien n'a encore été imprimé ni essayé. La V1 (dossier parent) ne
change pas.

![Coupe](apercus/coupe.png)

| | V1 | V2 |
|---|---|---|
| Diamètre | 186 mm | 140 mm |
| Partie visible du bouton | 140 mm | 98 mm |
| Épaisseur totale | 60 mm | 51 mm, braquette comprise |
| Hauteur libre sous le plateau | 14 mm | 18 mm |
| Dessus des DEL au capuchon | environ 35 mm | 16 mm |
| Dessus du capuchon | 2,4 mm | 1,6 mm |

## Requis

1. Plus petit que la V1, avec le même matériel.
2. ESP32 sous le plateau, tenu par une bride à clips, prise USB-C face au trou.
3. Anneau de DEL près d'un capuchon mince. **L'anneau, abandonné dans la V1,
   revient dans la V2.**
4. Membrane en TPU contre les intempéries.
5. Place pour la boîte de 3 piles AAA sous le plateau ; piles et USB-C.
6. **Braquette vissée au mur. Le bouton s'y accroche et s'en détache sans outil,
   sans toucher aux vis intérieures.**

## Impression (aucun support)

Les STL sont déjà orientés. Commence par le **plateau** et la **bride**, pour
essayer les clips, les microrupteurs et l'anneau.

| Pièce | Qté | Matériau | Notes |
|---|---|---|---|
| `stl/plateau.stl` | 1 | PETG | Dessus sur le lit ; 4 périmètres, pattes solides |
| `stl/bride.stl` | 1 | PETG (pas de PLA) | Bras vers le haut, 100 % de remplissage |
| `stl/pion.stl` | 3 | PETG ou PLA | Ajouter une bordure |
| `stl/boitier.stl` | 1 | PETG ou ASA | Dos sur le lit ; les glissières se font en pont |
| `stl/braquette.stl` | 1 | PETG (pas de PLA) | À plat, 4 périmètres, 50 % ou plus |
| `stl/capuchon.stl` | 1 | PETG blanc ou naturel | Paroi pleine |
| `stl/collerette.stl` | 1 | PETG ou ASA | |
| `stl/membrane.stl` | 1 | TPU 95A naturel | 100 %, lent, pli vers le haut |

## Matériel

Récupéré de la V1 : ESP32-C3 Super Mini, anneau 24 DEL, 3 microrupteurs, C1,
résistances de 330 Ω et 10 kΩ.

- Vis : 6 M3 × 10 (collerette), 3 M3 × 6 (plateau), 9 inserts M3, 2 vis murales n° 8 à tête fraisée, 6 M2 × 10 et
  écrous (microrupteurs), 4 M2 × 6 et écrous (anneau).
- 3 ressorts Ø6 × 15 mm, légers.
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

## Montage

1. Pose les inserts : 6 sur le rebord du boîtier, 3 dans les poteaux.
2. Visse les microrupteurs **à l'extérieur** des pattes du plateau, roulette vers
   le haut, écrous dans les logements intérieurs. Les roulettes doivent à peine
   toucher une règle posée sur le rebord du boîtier (réglage ± 1,5 mm).
3. Soude les fils de l'anneau, passe-les dans une fente en arc, visse l'anneau.
4. Soude les fils de l'ESP32 **à plat** : il y a 5 mm entre la carte et le
   plateau. Pose la carte sur ses 4 appuis, composants visibles, prise USB-C vers
   le bord, puis enfonce la bride jusqu'au déclic des deux côtés. Pour
   l'enlever, écarte les bras.
5. Place C1, les transistors et la diode au fond, **à côté et sous l'ESP32**,
   isolés à la gaine. Laisse libre la fiche USB-C.
6. Mets les piles dans leur cadre, avec un morceau de mousse mince par-dessus : il
   reste 2 mm.
7. Visse le plateau (« HAUT » vers le haut ; il ne s'aligne que dans un sens).
   Mets un ressort dans chaque logement, puis un pion, tige dans le ressort.
8. Pose la membrane, le capuchon et la collerette ; serre en étoile.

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
