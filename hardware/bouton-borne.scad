// Bouton géant pour la borne Grizzl-E — modèle paramétrique OpenSCAD
//
// Pièces (choisir avec la variable `piece`, ou en ligne de commande :
//   openscad -D 'piece="capuchon"' -o capuchon.stl bouton-borne.scad)
//
//   "boitier"   : fond fixé au mur, contient l'ESP32 et le plateau   (ASA / PETG)
//   "plateau"   : porte l'anneau de DEL et les 3 microrupteurs       (PETG)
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
ep_patte   = 4;     // patte des microrupteurs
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
angle_fils_anneau = 135;  // fente pour les fils de l'anneau (sous ses pastilles)
long_fils_anneau  = 26;   // longueur de la fente (mm, au milieu de la rainure)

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

// --- Plateau -------------------------------------------------------------------

module patte_micro() {
    // Patte verticale à fentes : le microrupteur se visse dessus (vis M2 × 10),
    // la hauteur s'ajuste pour que le levier touche juste la feuille.
    // Côté intérieur, une rainure hexagonale reçoit l'écrou et l'empêche de
    // tourner ; il glisse avec la vis quand on règle la hauteur.
    difference() {
        translate([-ep_patte, -12, 0]) cube([ep_patte, 24, 18]);
        for (t = [-entraxe_trous_micro / 2, entraxe_trous_micro / 2]) {
            hull() for (z = [5, 14]) translate([-ep_patte - 1, t, z]) rotate([0, 90, 0]) cylinder(d = 2.2, h = ep_patte + 2, $fn = 24);
            hull() for (z = [5, 14]) translate([-ep_patte - 1, t, z]) rotate([0, 90, 0])
                cylinder(d = ecrou_m2 / cos(30), h = prof_ecrou + 1, $fn = 6);
        }
    }
}

module plateau() {
    difference() {
        union() {
            cylinder(r = r_int - jeu, h = ep_plateau);
            // Pattes des microrupteurs (côté intérieur du rupteur)
            for (a = angles_micro) rotate(a)
                translate([r_micro - micro_e / 2, 0, ep_plateau]) patte_micro();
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
        // Fente pour les fils soudés au dos de l'anneau (DI, 5V, GND) :
        // tourner l'anneau pour placer ses pastilles au-dessus
        // (toute la largeur de la rainure)
        arc_fils = long_fils_anneau / ((anneau_r_int + anneau_r_ext) / 2) * 180 / PI;
        rotate(angle_fils_anneau - arc_fils / 2) translate([0, 0, -1])
            rotate_extrude(angle = arc_fils, $fn = 120)
                translate([anneau_r_int - 0.3, 0]) square([anneau_r_ext - anneau_r_int + 0.6, ep_plateau + 2]);
        // Passage des cosses sous chaque microrupteur
        for (a = angles_micro) rotate(a)
            translate([r_micro - micro_e / 2 - 0.3, -micro_l / 2 - 0.5, -1]) cube([micro_e + 0.6, micro_l + 1, ep_plateau + 2]);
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
    color("dimgray") translate([0, -micro_l / 2, 0]) cube([micro_e, micro_l, 10]);
    color("silver") translate([1, -micro_l / 2 + 2, 10]) rotate([0, 0, 0]) cube([1, micro_l - 4, 3.5]);
}

module assemblage(eclate = 25) {
    color("dimgray") boitier();
    color("gainsboro") translate([0, 0, z_plateau + eclate * 0.3]) {
        plateau();
        for (a = angles_micro) rotate(a)
            translate([r_micro - micro_e / 2, 0, ep_plateau]) microrupteur_factice();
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
else if (piece == "collerette") rotate([180, 0, 0]) translate([0, 0, -h_collerette]) collerette();
else if (piece == "capuchon") rotate([180, 0, 0]) translate([0, 0, -h_bouton]) capuchon();
else if (piece == "pastille") rotate([180, 0, 0]) translate([0, 0, -pastille_ep]) pastille();
else if (piece == "membrane") membrane();
else if (piece == "gabarit") gabarit();
else if (piece == "assemblage") assemblage();
else if (piece == "monte") assemblage(0);
