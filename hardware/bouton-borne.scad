// Bouton géant pour la borne Grizzl-E — modèle paramétrique OpenSCAD
//
// Pièces (choisir avec la variable `piece`, ou en ligne de commande :
//   openscad -D 'piece="capuchon"' -o capuchon.stl bouton-borne.scad)
//
//   "boitier"   : fond fixé au mur, contient l'ESP32 et le plateau   (ASA / PETG)
//   "plateau"   : porte l'anneau de DEL et les 3 microrupteurs       (PETG)
//   "support"   : équerre de microrupteur, à imprimer en 3 exemplaires (PETG)
//   "bride"     : retient l'ESP32 dans son berceau, à coller           (PETG)
//   "collerette": serre la feuille de silicone et retient le capuchon (ASA / PETG)
//   "capuchon"  : la partie qu'on appuie, translucide                 (PETG blanc/naturel)
//   "pastille"  : coiffe de ressort, à imprimer en 3 exemplaires     (PETG)
//   "membrane"  : membrane étanche à imprimer en TPU naturel (remplace la feuille de silicone)
//   "gabarit"   : gabarit 2D pour découper une feuille de silicone (export SVG/DXF)
//   "assemblage": vue éclatée (ne pas imprimer)
//
// Empilement : boîtier ← plateau (vissé sur 3 poteaux) ; feuille de silicone posée
// sur le rebord du boîtier ; capuchon posé sur la feuille ; collerette vissée par-dessus.
// L'appui sur le capuchon pousse la feuille sur les leviers des microrupteurs.
// Trois ressorts guidés (avec une pastille sur le dessus) repoussent la feuille
// et le capuchon vers le haut ; leur tige-guide sert aussi de butée de course.
//
// Orientation d'impression : boîtier fond sur le plateau ; plateau à plat ;
// collerette et capuchon À L'ENVERS (dessus sur le plateau) : leurs surfaces en
// dessous sont à 45°, donc sans supports.

piece = "assemblage";

/* [Dimensions générales] */
r_ext      = 93;    // rayon extérieur du boîtier et de la collerette (Ø186)
r_int      = 83.5;  // rayon intérieur ; garder r_int ≈ r_bride + 9,5 (feuille libre)
h_boitier  = 33;    // hauteur du boîtier = plan de la feuille de silicone
ep_fond    = 3;     // épaisseur du fond

/* [Capuchon] */
r_bouton   = 70;    // rayon de la partie visible du capuchon (Ø140)
r_bride    = 74;    // rayon de la bride retenue par la collerette
h_bouton   = 26;    // hauteur du capuchon au-dessus de la feuille
ep_bouton  = 2.4;   // paroi (≈ 6 couches à 0,4 mm : bonne diffusion)
chanfrein  = 8;     // chanfrein du dessus (45°)
jeu        = 0.4;   // jeu entre pièces mobiles

/* [Collerette] */
h_collerette = 6.5; // hauteur totale
ep_feuille   = 0.8; // épaisseur de la membrane (TPU) ou de la feuille de silicone

/* [Membrane TPU] */
pli_h   = 2.4;      // hauteur du pli circulaire (doit rester < h_serrage)
pli_l   = 5;        // largeur du pli à la base
pli_ep  = 1.1;      // épaisseur horizontale des flancs du pli (≈ 0,8 mm perpendiculaire)

/* [Plateau et microrupteurs] */
h_poteaux  = 14;    // espace sous le plateau (ESP32, fils)
ep_plateau = 3;
r_micro    = 71;    // rayon où se trouvent les leviers (sous la bride)
r_poteaux  = 55;    // rayon des poteaux du plateau
micro_l    = 20;    // microrupteur type KW11 : 20 × 10 × 6,4 mm
micro_e    = 6.4;
entraxe_trous_micro = 9.5;
micro_trou_dessus  = 16;   // du centre des vis au dessus de la roulette, au repos (mesuré)
micro_trou_dessous = 2.5;  // du centre des vis au dessous du corps (mesuré)
reglage_micro = 1.5;       // réglage en hauteur, de chaque côté de la position prévue
ep_patte   = 4;     // patte des microrupteurs
l_support  = 24;    // largeur de l'équerre
ep_support = 3;     // épaisseur de la semelle, posée sur le plateau
r_vis_support = 57; // rayon des 2 vis M2 × 10 qui tiennent l'équerre
entraxe_support = 16;
prof_tete_m2 = 1.7; // tête de vis M2 noyée sous le plateau
ecrou_m2   = 4.3;   // logement de l'écrou M2 (4 mm sur plats + jeu)
prof_ecrou = 2.4;   // profondeur du logement : une vis M2 × 10 suffit
                    // (microrupteur 6,4 + patte 1,6 + écrou 1,6 = 9,6 mm)
course_max = 2.5;   // course avant la butée

/* [Ressorts de rappel] */
ressort_d_ext   = 6;    // ressort de compression, diamètre extérieur
ressort_l_libre = 15;   // longueur libre (précharge au repos ≈ l_libre − 11,4 mm)
tige_d          = 3;    // tige-guide (dans le ressort)
pastille_d      = 8;    // coiffe posée sous la feuille
pastille_ep     = 1.6;
pastille_tenon  = 3;    // longueur du tenon qui entre dans le ressort

/* [Anneau de DEL WS2812] */
anneau_r_ext = 43;  // anneau 24 DEL : Ø86 ext. / Ø72 int.
anneau_r_int = 36;
// Trous de vis M2 de l'anneau, relevés sur photo (rayon ± 0,5 mm : trous oblongs).
// Écarts de 75° et 105° en alternance. Orientés pour qu'aucun écrou ni fil ne tombe
// au-dessus du boîtier de piles (de -63° à 13°).
angles_vis_anneau = [27.5, 102.5, 207.5, 282.5];
// Fentes pour les fils soudés au dos de l'anneau : une dans un écart de 75°, une dans
// un écart de 105°. Les pastilles, entre deux vis, tombent toujours sur l'une d'elles
// (au besoin en tournant l'anneau de 180°).
fentes_fils_anneau = [[27.5, 102.5], [102.5, 207.5]];
marge_fente_vis = 8;      // degrés de matière gardés entre une vis et une fente
r_vis_anneau   = 41.1;
d_vis_anneau   = 2.4;
jeu_vis_anneau = 0.6;     // allongement radial, de chaque côté

/* [Bride de l'ESP32] */
esp_ep       = 1.0;   // épaisseur de la carte (vue d'assemblage seulement : la bride
                      // descend jusqu'à toucher la carte, quelle que soit sa hauteur)
bride_jeu    = 0.2;   // jeu autour du berceau (l'augmenter si la bride force)
bride_paroi  = 1.6;
bride_ep     = 2;
bride_jupe   = 2.8;   // hauteur de la jupe autour du berceau
bride_patin  = 2.3;   // longueur des patins qui appuient sur les coins de la carte

/* [Fixations] */
n_vis      = 6;     // vis M3 collerette → boîtier
r_vis      = 88;
d_insert   = 4.0;   // trou pour insert fileté M3 à chaud
prof_insert = 6;
d_passage  = 3.4;
entree_cable = "dessous"; // "dessous" (presse-étoupe sur le côté) ou "arriere"
entraxe_fixation = 100;   // distance entre les 2 trous de fixation murale
d_presse_etoupe = 12.5;   // M12 / PG7

$fn = 128;

z_plateau = ep_fond + h_poteaux;          // dessous du plateau
z_dessus_plateau = z_plateau + ep_plateau;
angles_micro   = [0, 120, 240];
angles_poteaux = [60, 180, 300];
angles_ressorts = [90, 210, 330];
// Hauteurs dérivées (la feuille repose sur le rebord, à z = h_boitier)
z_dessous_pastille = h_boitier - pastille_ep;          // appui du ressort
z_trou_micro = h_boitier - micro_trou_dessus;           // la roulette touche juste la feuille
z_tige = h_boitier - 0.6 - course_max;                  // haut de la tige = butée

// --- Boîtier -------------------------------------------------------------------

module boitier() {
    difference() {
        union() {
            difference() {
                cylinder(r = r_ext, h = h_boitier);
                translate([0, 0, ep_fond]) cylinder(r = r_int, h = h_boitier);
            }
            // Poteaux du plateau
            for (a = angles_poteaux) rotate(a) translate([r_poteaux, 0, 0])
                cylinder(d = 8, h = z_plateau);
            // Berceau de l'ESP32-C3 Super Mini (18 × 22,5 mm)
            translate([0, 0, ep_fond]) difference() {
                translate([-11.75, -13.75, 0]) cube([23.5, 27.5, 3]);
                translate([-9.5, -11.5, -1]) cube([19, 23, 5]);
                translate([-5, 10, -1]) cube([10, 5, 5]); // sortie du port USB-C
            }
        }
        // Inserts des vis de la collerette
        for (i = [0 : n_vis - 1]) rotate(i * 360 / n_vis + 30)
            translate([r_vis, 0, h_boitier - prof_insert]) cylinder(d = d_insert, h = prof_insert + 1);
        // Inserts des poteaux
        for (a = angles_poteaux) rotate(a) translate([r_poteaux, 0, z_plateau - prof_insert])
            cylinder(d = d_insert, h = prof_insert + 1);
        // Trous de fixation murale (fraisés, vis #8 / 4 mm)
        for (y = [-1, 1] * entraxe_fixation / 2) translate([0, y, -0.1]) {
            cylinder(d = 4.5, h = ep_fond + 1);
            translate([0, 0, ep_fond - 2.2]) cylinder(d1 = 4.5, d2 = 9, h = 2.3);
        }
        // Entrée du câble
        if (entree_cable == "arriere")
            translate([-anneau_r_int + 8, 0, -1]) cylinder(d = d_presse_etoupe, h = ep_fond + 2);
        else {
            // côté « bas » (-Y), avec un méplat intérieur pour l'écrou
            translate([0, -r_ext - 1, 14]) rotate([-90, 0, 0]) cylinder(d = d_presse_etoupe, h = 20);
            translate([0, -(r_int - 5.5), 14]) rotate([90, 0, 0]) cylinder(d = 22, h = r_ext - 3 - (r_int - 5.5));
        }
    }
}

// --- Bride de l'ESP32 ------------------------------------------------------------
// Cadre en U qui coiffe le berceau (23,5 × 27,5 mm, creux 19 × 23 mm). Quatre patins
// appuient sur les coins de la carte, hors des trous de soudure. Le centre reste ouvert
// (fils, antenne, boutons) et le côté +Y aussi (port USB-C).
// z = 0 : dessous du cadre.

module bride_esp() {
    ex = 23.5 / 2 + bride_jeu + bride_paroi;
    ey = 27.5 / 2 + bride_jeu + bride_paroi;
    difference() {
        translate([-ex, -ey, -bride_jupe]) cube([2 * ex, 2 * ey, bride_jupe + bride_ep]);
        // Logement du berceau
        translate([-ex + bride_paroi, -ey + bride_paroi, -bride_jupe - 1])
            cube([2 * (ex - bride_paroi), 2 * (ey - bride_paroi), bride_jupe + 1]);
        // Ouverture centrale
        translate([-9.2, -11.2, -1]) cube([18.4, 22.4, bride_ep + 2]);
        // Passage du port et de la fiche USB-C
        translate([-6.5, 0, -bride_jupe - 1]) cube([13, ey + 1, bride_jupe + bride_ep + 2]);
    }
    for (x = [-1, 1], y = [-1, 1]) scale([x, y, 1])
        translate([6.5, 9.9, -bride_patin]) {
            cube([2.7, 1.3, bride_patin + bride_ep]);
            translate([0, 0, bride_patin]) cube([3.5, 2, bride_ep]);   // liaison au cadre
        }
}

module esp_factice() {
    color("seagreen") translate([-9, -11.25, 0]) cube([18, 22.5, esp_ep]);
    color("silver") translate([-4.5, 5.4, esp_ep]) cube([9, 7.35, 3.2]);
}

// --- Plateau -------------------------------------------------------------------

// Équerre d'un microrupteur (repère : x = 0 sur la face du rupteur, z = 0 au fond
// du boîtier). Avec leur roulette, les microrupteurs doivent descendre à travers le
// plateau : leurs vis arrivent à la hauteur de son dessous. L'équerre est donc une
// pièce à part, dont la semelle s'appuie sur le plateau et reprend l'effort d'appui.
module support_micro() {
    x_vis = r_vis_support - (r_micro - micro_e / 2);
    z_bas = z_trou_micro - reglage_micro - 4;
    difference() {
        union() {
            translate([-ep_patte, -l_support / 2, z_bas])
                cube([ep_patte, l_support, z_dessus_plateau + ep_support - z_bas]);
            translate([x_vis - 4, -l_support / 2, z_dessus_plateau]) cube([-x_vis + 4, l_support, ep_support]);
        }
        // Fentes de réglage ; rainure hexagonale pour l'écrou côté intérieur
        for (t = [-1, 1] * entraxe_trous_micro / 2) {
            hull() for (d = [-1, 1] * reglage_micro) translate([-ep_patte - 1, t, z_trou_micro + d])
                rotate([0, 90, 0]) cylinder(d = 2.2, h = ep_patte + 2, $fn = 24);
            hull() for (d = [-1, 1] * reglage_micro) translate([-ep_patte - 1, t, z_trou_micro + d])
                rotate([0, 90, 0]) cylinder(d = ecrou_m2 / cos(30), h = prof_ecrou + 1, $fn = 6);
        }
        // Vis de la semelle : tête sous le plateau, écrou dans un logement sur le dessus
        for (t = [-1, 1] * entraxe_support / 2) translate([x_vis, t, z_dessus_plateau]) {
            translate([0, 0, -1]) cylinder(d = 2.4, h = ep_support + 2, $fn = 24);
            translate([0, 0, ep_support - 1.2]) cylinder(d = ecrou_m2 / cos(30), h = 2, $fn = 6);
        }
    }
}

module plateau() {
    difference() {
        union() {
            cylinder(r = r_int - jeu, h = ep_plateau);
            // Ressorts : assise + tige-guide (la tige sert de butée de course)
            for (a = angles_ressorts) rotate(a) translate([r_micro, 0, 0]) {
                cylinder(d = ressort_d_ext + 3, h = ep_plateau + 0.8);
                cylinder(d = tige_d, h = z_tige - z_plateau, $fn = 32);
            }
        }
        // Passage des fils au centre
        translate([0, 0, -1]) cylinder(r = 15, h = ep_plateau + 2);
        // Logement de l'anneau de DEL (1 mm)
        translate([0, 0, ep_plateau - 1]) difference() {
            cylinder(r = anneau_r_ext + 0.3, h = 2);
            cylinder(r = anneau_r_int - 0.3, h = 2);
        }
        // Fentes pour les fils soudés au dos de l'anneau (DI, 5V, GND),
        // entre les vis, sur toute la largeur de la rainure
        for (f = fentes_fils_anneau) rotate(f[0] + marge_fente_vis) translate([0, 0, -1])
            rotate_extrude(angle = f[1] - f[0] - 2 * marge_fente_vis, $fn = 120)
                translate([anneau_r_int - 0.3, 0]) square([anneau_r_ext - anneau_r_int + 0.6, ep_plateau + 2]);
        // Encoches ouvertes sur le bord : l'équerre et le microrupteur y descendent,
        // et le tournevis atteint les vis du microrupteur par le côté
        for (a = angles_micro) rotate(a) {
            translate([r_micro - micro_e / 2 - ep_patte - 0.4, -l_support / 2 - 0.5, -1])
                cube([r_int, l_support + 1, ep_plateau + 2]);
            for (t = [-1, 1] * entraxe_support / 2) translate([r_vis_support, t, -1]) {
                cylinder(d = 2.4, h = ep_plateau + 2, $fn = 24);
                cylinder(d = 4.6, h = prof_tete_m2 + 1, $fn = 32);
            }
        }
        // Vis de l'anneau de DEL (M2, écrou sous le plateau)
        for (a = angles_vis_anneau) rotate(a) hull() for (d = [-1, 1] * jeu_vis_anneau)
            translate([r_vis_anneau + d, 0, -1]) cylinder(d = d_vis_anneau, h = ep_plateau + 2, $fn = 24);
        // Vis vers les poteaux
        for (a = angles_poteaux) rotate(a) translate([r_poteaux, 0, -1]) {
            cylinder(d = d_passage, h = ep_plateau + 2);
        }
        // Encoche pour l'écrou du presse-étoupe
        if (entree_cable == "dessous")
            translate([-13, -r_int - 1, -1]) cube([26, 9, ep_plateau + 30]);
    }
}

// --- Collerette ----------------------------------------------------------------

h_serrage = 3.2; // hauteur libre sous la collerette, au-dessus de la feuille

module collerette() {
    difference() {
        // Bord supérieur légèrement chanfreiné
        hull() {
            cylinder(r = r_ext, h = h_collerette - 1);
            cylinder(r = r_ext - 1, h = h_collerette);
        }
        // Ouverture du capuchon
        translate([0, 0, -1]) cylinder(r = r_bouton + jeu, h = h_collerette + 2);
        // Dégagement au-dessus de la zone libre de la feuille (r_bride → r_int)
        translate([0, 0, -1]) cylinder(r = r_int, h = h_serrage + 1);
        // Dessous de la lèvre à 45°, au-dessus de la bride du capuchon
        translate([0, 0, -0.01])
            cylinder(r1 = r_bride + jeu + 1, r2 = r_bouton + jeu, h = (r_bride - r_bouton) + 1 + 0.6);
        // Vis M3 à tête cylindrique
        for (i = [0 : n_vis - 1]) rotate(i * 360 / n_vis + 30) translate([r_vis, 0, 0]) {
            translate([0, 0, -1]) cylinder(d = d_passage, h = h_collerette + 2, $fn = 32);
            translate([0, 0, h_collerette - 3]) cylinder(d = 6.2, h = 4, $fn = 32);
        }
    }
}

// --- Capuchon ------------------------------------------------------------------

module forme_capuchon(r, h, c, bride) {
    // Jupe verticale + dessus plat chanfreiné à 45° + bride conique à 45°
    rotate_extrude() polygon([
        [0, 0],
        [bride, 0],
        [bride, 0.8],
        [r, 0.8 + (bride - r)],
        [r, h - c],
        [r - c, h],
        [0, h],
    ]);
}

module capuchon() {
    difference() {
        forme_capuchon(r_bouton, h_bouton, chanfrein, r_bride);
        // Creux intérieur (paroi ep_bouton) ; le dessous reste ouvert pour la lumière
        translate([0, 0, -0.01]) rotate_extrude() polygon([
            [0, 0],
            [r_bouton - ep_bouton, 0],
            [r_bouton - ep_bouton, h_bouton - chanfrein - ep_bouton * 0.4],
            [r_bouton - chanfrein - ep_bouton * 0.4, h_bouton - ep_bouton],
            [0, h_bouton - ep_bouton],
        ]);
    }
}

// --- Pastille de ressort ------------------------------------------------------
// Répartit la poussée du ressort sous la feuille. Le trou borgne reçoit la tige :
// quand la tige touche le fond du trou, la course s'arrête.

module pastille() {
    difference() {
        union() {
            cylinder(d = pastille_d, h = pastille_ep, $fn = 48);
            translate([0, 0, -pastille_tenon]) cylinder(d = ressort_d_ext - 2, h = pastille_tenon, $fn = 32);
        }
        translate([0, 0, -pastille_tenon - 1]) cylinder(d = tige_d + 0.4, h = pastille_tenon + 1 + pastille_ep - 0.6, $fn = 32);
    }
}

// --- Membrane TPU ---------------------------------------------------------------
// Disque plat avec un pli circulaire (profil en « Ω ») dans la zone libre, entre la
// bride du capuchon et le bord serré. Le pli se déforme quand on appuie : le TPU n'a
// pas besoin de s'étirer. Imprimer à plat, pli vers le haut (vers le capuchon).

module membrane() {
    r_pli = (r_bride + jeu + r_int) / 2;
    difference() {
        union() {
            linear_extrude(ep_feuille) gabarit();
            rotate_extrude($fn = 256) translate([r_pli, 0])
                polygon([[-pli_l / 2, 0], [0, pli_h], [pli_l / 2, 0]]);
        }
        // Creux sous le pli (traverse le fond : le pli est une vraie ondulation)
        rotate_extrude($fn = 256) translate([r_pli, 0])
            polygon([[-pli_l / 2 + pli_ep, -1], [-pli_l / 2 + pli_ep, 0],
                     [0, pli_h - pli_ep], [pli_l / 2 - pli_ep, 0], [pli_l / 2 - pli_ep, -1]]);
    }
}

// --- Gabarit de la feuille de silicone ----------------------------------------

module gabarit() {
    difference() {
        circle(r = r_ext);
        for (i = [0 : n_vis - 1]) rotate(i * 360 / n_vis + 30)
            translate([r_vis, 0]) circle(d = d_passage, $fn = 32);
    }
}

// --- Vue d'assemblage ----------------------------------------------------------

module microrupteur_factice() {
    // z = 0 au centre des vis ; levier à roulette au repos
    color("dimgray") translate([0, -micro_l / 2, -micro_trou_dessous]) cube([micro_e, micro_l, 10]);
    color("silver") for (y = [-8, 0, 8]) translate([micro_e / 2 - 1.5, y - 0.3, -micro_trou_dessous - 6]) cube([3, 0.6, 6]);
    color("silver") for (t = [-1, 1] * entraxe_trous_micro / 2) translate([micro_e, t, 0])
        rotate([0, 90, 0]) cylinder(d = 3.8, h = 1.6, $fn = 24);
    color("red") translate([micro_e / 2 - 2, 8, micro_trou_dessus - 2.4]) rotate([0, 90, 0]) cylinder(d = 4.8, h = 4, $fn = 32);
    color("silver") hull() {
        translate([micro_e / 2 - 2, -7, 8]) cube([4, 0.4, 0.4]);
        translate([micro_e / 2 - 2, 8, micro_trou_dessus - 5]) cube([4, 0.4, 0.4]);
    }
}

module assemblage(eclate = 25) {
    color("dimgray") boitier();
    translate([0, 0, ep_fond]) {
        esp_factice();
        color("orange") translate([0, 0, esp_ep + bride_patin]) bride_esp();
    }
    color("gainsboro") translate([0, 0, z_plateau + eclate * 0.3]) {
        plateau();
        for (a = angles_micro) rotate(a)
            translate([r_micro - micro_e / 2, 0, -z_plateau]) {
                support_micro();
                translate([0, 0, z_trou_micro]) microrupteur_factice();
            }
        for (a = angles_ressorts) rotate(a) translate([r_micro, 0, ep_plateau + 0.8]) {
            color("silver") difference() {
                cylinder(d = ressort_d_ext, h = z_dessous_pastille - z_plateau - ep_plateau - 0.8 - eclate * 0.3 + eclate * 0.8, $fn = 32);
                translate([0, 0, -1]) cylinder(d = ressort_d_ext - 1, h = 40, $fn = 32);
            }
        }
        color("black") translate([0, 0, ep_plateau - 1]) difference() {
            cylinder(r = anneau_r_ext, h = 1.6);
            translate([0, 0, -1]) cylinder(r = anneau_r_int, h = 4);
        }
    }
    for (a = angles_ressorts) rotate(a) translate([r_micro, 0, z_dessous_pastille + eclate * 0.8])
        color("orange") pastille();
    color("lightblue", 0.6) translate([0, 0, h_boitier + eclate * 0.8]) membrane();
    color("white", 0.85) translate([0, 0, h_boitier + ep_feuille + eclate * 1.6]) capuchon();
    color("dimgray") translate([0, 0, h_boitier + ep_feuille + eclate * 2.6]) collerette();
}

// --- Sélection -----------------------------------------------------------------

if (piece == "boitier") boitier();
else if (piece == "plateau") plateau();
else if (piece == "support") rotate([180, 0, 0]) translate([0, 0, -z_dessus_plateau - ep_support]) support_micro();
else if (piece == "bride") rotate([180, 0, 0]) translate([0, 0, -bride_ep]) bride_esp();
else if (piece == "collerette") rotate([180, 0, 0]) translate([0, 0, -h_collerette]) collerette();
else if (piece == "capuchon") rotate([180, 0, 0]) translate([0, 0, -h_bouton]) capuchon();
else if (piece == "pastille") rotate([180, 0, 0]) translate([0, 0, -pastille_ep]) pastille();
else if (piece == "membrane") membrane();
else if (piece == "gabarit") gabarit();
else if (piece == "assemblage") assemblage();
else if (piece == "monte") assemblage(0);
