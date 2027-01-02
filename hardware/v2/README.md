# Bouton borne V2 : sans fil, compact

Prototype : vérifié dans le modèle 3D, mais rien n'a encore été imprimé ni essayé. La V1
(dossier parent) ne change pas.

**Pour reprendre le projet, commence par [Reprendre ici](#reprendre-ici).**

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

## Reprendre ici

### Où on en est (janvier 2027)

| | État |
|---|---|
| Modèle 3D et 8 STL | Finis. Vérifiés dans le modèle : rien ne se touche, tout s'insère |
| Impression | **Rien d'imprimé.** Jette toute pièce V2 imprimée avant cette version |
| Électronique | Schéma fait, **rien de soudé ni d'essayé** |
| Code ESPHome | Configuration validée, **jamais compilé au complet ni flashé** |
| V1 | Fonctionne, mais sans l'anneau de DEL |

Quand l'anneau et C1 ont été ajoutés à la V1, l'ESP32 ne s'allumait plus, avec un bip
continu entre 5V et GND. Tout est revenu en les retirant, mais **la cause exacte n'a pas été
trouvée**. L'anneau ou C1 est peut-être abîmé : essaie-les seuls (test B1) avant de
les réutiliser.

Tout est dans la branche Git `claude/hopeful-wozniak-fjrln0`, sauf si elle a été fusionnée dans
`main` depuis.

### Outils

Fer à souder, multimètre (ohms, bip, volts, µA et mA), petit tournevis pour M2 (manche d'au plus
12 mm), pince coupante à ras, règle ou pied à coulisse, câble USB-C **de données**, colle chaude.

### Ordre de travail

Les tests A et B sont indépendants : **B peut se faire sans imprimante**.
Ne passe au suivant que si le test est réussi, et note tes résultats ici.

#### A. Plateau et bride (à imprimer en premier)

- [ ] **A1. Avant d'imprimer**, mesure l'ESP32 : 18 × 22,5 mm, carte de 1,0 mm, prise de
  9 × 3,2 mm. Vérifie qu'il y a environ **1 mm libre** (ni soudure ni composant) aux
  deux coins du bout de l'antenne. C'est le point le plus incertain.
- [ ] **A2.** L'ESP32 glisse dans les deux rainures, puis se rabat à plat sans forcer.
- [ ] **A3.** La bride fait un déclic des deux côtés, ne touche à aucune soudure et se
  retire sans casser. Branche et débranche l'USB 10 fois : la carte ne bouge pas.
- [ ] **A4.** Les 6 vis des microrupteurs se posent **avant** l'ESP32, et les leviers bougent
  librement dans leurs ouvertures.
- [ ] **A5.** Les 4 trous de l'anneau s'alignent et ses fils passent dans une fente.

#### B. Électronique, sur l'établi

- [ ] **B1. Anneau et C1 seuls**, rien d'autre de branché : pas de bip continu entre 5V et GND de
  l'anneau, ni entre les pattes de C1 (un bip bref est normal). Bip continu : remplace la pièce.
- [ ] **B2. Microrupteurs** : entre C et NO, pas de bip au repos, bip levier enfoncé.
- [ ] **B3. ESP32 seul, par USB** : flashe `bouton-borne-v2.yaml`
  ([marche à suivre](../../esphome/v2/README.md#premier-essai)).
- [ ] **B4. Plaque soudée, sans anneau ni alimentation** : après chaque ajout, pas de bip continu entre
  5V et GND. Puis alimente : l'ESP32 démarre encore.
- [ ] **B5. Anneau en dernier** : il doit s'allumer par USB, puis **sur piles seulement**.
  Anneau allumé, mesure entre S et D du MOSFET canal P : **moins de 0,2 V**. Plus
  que ça, le transistor ne s'ouvre pas bien (voir [Matériel](#matériel)).
- [ ] **B6. Piles** : la tension affichée dans Home Assistant est à 0,1 V près celle du
  multimètre. Sinon, corrige `rapport_diviseur`.
- [ ] **B7. Sommeil**, sur piles, sans USB, DEL rouge retirée : mesure le courant en série avec les piles.
  Commence sur le **calibre A ou mA**, attends que le bouton dorme (environ 1 min 30 au plus
  après l'allumage), puis passe aux µA sans couper le circuit. Vise **moins de 0,1 mA**. Repasse en mA
  avant d'appuyer. Plus de 1 mA : la DEL rouge est encore là, ou l'anneau reste alimenté.

#### C. Boîtier, capuchon, membrane, collerette et pions

- [ ] **C1.** Les piles, la plaque et le plateau entrent ; aucun fil n'est coincé ni devant
  l'antenne ; la fiche USB-C se branche à travers le trou.
- [ ] **C2.** Le capuchon descend et remonte sans frotter, et sa rainure suit la dent.
- [ ] **C3. Clic au centre, puis tout le tour, près du bord.** L'autre grand point incertain : un
  appui au bord peut faire basculer le capuchon sans clic, surtout **en haut**.
- [ ] **C4.** Au repos, aucun microrupteur ne reste enfoncé (sinon, le bouton se croit appuyé).
- [ ] **C5.** La lumière est belle à travers la membrane et le capuchon.

#### D. Braquette

- [ ] **D1.** À plat sur une table : le bouton glisse, fait un déclic et se retire en poussant
  la languette vers la droite.
- [ ] **D2.** Au mur : il ne bouge pas quand on appuie fort dessus.

#### E. Essai complet, chez toi puis chez ta mère

- [ ] **E1.** Un appui lance la recharge ; les couleurs suivent ; l'anneau s'éteint après 30 s.
- [ ] **E2.** Bouton refermé : note « Signal Wi-Fi ». Mieux que −70 dBm est confortable ;
  sous −80 dBm, attends-toi à des ratés.
- [ ] **E3.** Laisse-le 2 jours sur piles : la tension arrive toutes les 12 h et ne baisse
  presque pas.
- [ ] **E4.** Chez ta mère : Home Assistant est joignable par le VPN site à site (port 1883),
  le bouton a une IP fixe et `adresse_bouton_v2` est à jour. Refais E1 et E2 sur place.

### Si ça ne fait pas

Les réglages sont au début de `bouton-borne-v2.scad` :

| Problème | Réglage |
|---|---|
| ESP32 trop serré ou trop lâche | `esp_x`, `esp_y`, `esp_ep` : tes mesures |
| Soudure ou composant dans une rainure | `esp_bord` plus petit (0,7) |
| Bride trop dure, ou qui lâche | `crochet` : 0,4 ou 0,7 |
| Prise USB d'une autre taille | `usb_l`, `usb_h` |
| Trous de l'anneau décalés | `angles_vis_anneau`, `r_vis_anneau` |
| Un bord ne clique pas | Remonte les microrupteurs (± 1,5 mm) ; sinon, déplace `roulettes` vers ce bord |
| Un microrupteur reste enfoncé | Descends-le un peu |
| Bouton trop dur ou trop mou | Change de ressorts, ou `h_ressort` (plus grand = plus mou) |
| Lumière trop faible, ou points visibles | `ep_dessus` plus petit, ou plus grand |
| Braquette trop serrée ou trop lâche | `jeu_tenon` : 0,45 ou 0,25 |

Pour refaire une pièce : ouvre le fichier dans OpenSCAD, mets son nom dans `piece` (par exemple
`"plateau"`), F6, puis F7. Ou en ligne de commande :

```
openscad -D 'piece="plateau"' -o stl/plateau.stl bouton-borne-v2.scad
```

Après un changement de position ou de hauteur, réexporte **toutes** les pièces et
regarde `"assemblage"` : les pièces dépendent les unes des autres.

## Requis

1. Plus petit que la V1, avec le même matériel.
2. ESP32 sous le plateau, tenu par ses deux bouts sans toucher aux soudures, prise
   USB-C face au trou, **antenne dégagée**.
3. Anneau de DEL vissé au plateau, près d'un capuchon mince ; microrupteurs à l'intérieur
   de l'anneau. **L'anneau, abandonné dans la V1, revient dans la V2.**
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
- 1 diode 1N5819, 1 MOSFET canal N 2N7000.
- 1 MOSFET canal P **« logic level »**, en boîtier TO-220 : par exemple NDP6020P. Ce modèle n'est plus
  fabriqué ; un équivalent convient si sa fiche donne une résistance RDS(on) à **VGS = −4,5 V ou
  moins**, et au moins 12 V et 2 A. **N'utilise pas le FQP27P06** des premières versions
  du schéma : il est prévu pour 10 V et pourrait mal s'ouvrir avec 4,5 V de piles.
- Résistances : 2 × 100 kΩ, 1 × 1 MΩ, 1 × 470 kΩ. 1 condensateur de 100 nF.

## Branchement

![Schéma](apercus/schema-electrique.png)

Version à imprimer : [`schema-electrique.svg`](schema-electrique.svg).

- **NO est habituellement la patte du milieu** des microrupteurs. Vérifie au
  multimètre : avec C, pas de bip au repos, bip levier enfoncé. NC reste libre.
- MOSFET canal P de face, pattes vers le bas : habituellement G, D, S. 2N7000, face plate vers toi :
  S, G, D. Vérifie la fiche technique. La languette du canal P est reliée à D :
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
| Bout gauche | MOSFET canal P couché, 2N7000, 2 × 100 kΩ |
| Milieu (40 mm) | À plat : 1N5819, 1 MΩ, 470 kΩ, 100 nF, 330 Ω, 10 kΩ |
| Bout droit | C1 couché (au plus Ø10 × 20 mm) |

Fils à prévoir (souples, environ 10 cm) :

- vers l'ESP32 : 5V, GND, 3V3, GPIO0, GPIO1, GPIO3, GPIO4 ;
- vers l'anneau : 5V (sortie du MOSFET canal P), GND, DI ;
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
