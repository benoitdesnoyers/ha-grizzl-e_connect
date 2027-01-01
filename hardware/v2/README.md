# Bouton borne V2 : sans fil, compact

Prototype : rien n'a encore été imprimé ni essayé. La V1 (dossier parent) ne
change pas.

![Coupe](apercus/coupe.png)

| | V1 | V2 |
|---|---|---|
| Diamètre | 186 mm | 140 mm |
| Partie visible du bouton | 140 mm | 98 mm |
| Épaisseur totale | 60 mm | 45 mm |
| Hauteur libre sous le plateau | 14 mm | 18 mm |
| Dessus des DEL au capuchon | environ 35 mm | 16 mm |
| Dessus du capuchon | 2,4 mm | 1,6 mm |

## Impression (aucun support)

Les STL sont déjà orientés. Commence par le **plateau** et la **bride**, pour
essayer les clips, les microrupteurs et l'anneau.

| Pièce | Qté | Matériau | Notes |
|---|---|---|---|
| `stl/plateau.stl` | 1 | PETG | Dessus sur le lit ; 4 périmètres, pattes solides |
| `stl/bride.stl` | 1 | PETG (pas de PLA) | Bras vers le haut, 100 % de remplissage |
| `stl/pion.stl` | 3 | PETG ou PLA | Ajouter une bordure |
| `stl/boitier.stl` | 1 | PETG ou ASA | |
| `stl/capuchon.stl` | 1 | PETG blanc ou naturel | Paroi pleine |
| `stl/collerette.stl` | 1 | PETG ou ASA | |
| `stl/membrane.stl` | 1 | TPU 95A naturel | 100 %, lent, pli vers le haut |

## Matériel

Récupéré de la V1 : ESP32-C3 Super Mini, anneau 24 DEL, 3 microrupteurs, C1,
résistances de 330 Ω et 10 kΩ.

- Vis : 6 M3 × 10 (collerette), 3 M3 × 6 (plateau), 9 inserts M3, 6 M2 × 10 et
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
   isolés à la gaine. Laisse libres la fiche USB-C et les vis murales.
6. Fixe le boîtier au mur, trou du câble vers le bas, puis mets les piles dans leur cadre.
   Ajoute un morceau de mousse mince par-dessus : il reste 2 mm.
7. Visse le plateau (« HAUT » vers le haut ; il ne s'aligne que dans un sens).
   Mets un ressort dans chaque logement, puis un pion, tige dans le ressort.
8. Pose la membrane, le capuchon et la collerette ; serre en étoile.

Le trou du câble n'est pas étanche : bouche-le (mousse, silicone) autour du câble,
ou complètement si le bouton marche seulement sur piles.

Le code et les essais : [`esphome/v2`](../../esphome/v2/README.md).
