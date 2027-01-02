// Bouton géant pour la borne Grizzl-E, V2 : modèle paramétrique OpenSCAD
// Prototype : voir README.md. La V1 est dans ../bouton-borne.scad.
//
// Idée principale : le plateau s'imprime À L'ENVERS (dessus sur le lit). Tout ce
// qui est dessous (pattes des microrupteurs, support de l'ESP32, logements des
// ressorts) pousse vers le haut à l'impression : ni équerres, ni supports.
//
// La braquette se visse au mur ; le bouton s'y pose, descend et clique.
//
// z = 0 : dos du boîtier (contre la braquette). -Y : bas du bouton (câble USB-C).

piece = "assemblage"; // boitier, plateau, bride, pion, membrane, capuchon, collerette, braquette, assemblage

/* [Matériel, mesuré] */
pile_l = 62; pile_p = 37; pile_h = 16;      // boîte à piles
micro_l = 20; micro_e = 6.4; micro_h = 10;  // KW11 à roulette
micro_trou_dessus = 16;                     // centre des vis -> dessus de la roulette
micro_trou_dessous = 2.5;                   // centre des vis -> dessous du corps
entraxe_trous_micro = 9.5;
cosses = 6;                                 // longueur des cosses sous le corps
anneau_r_ext = 43; anneau_r_int = 36; anneau_h = 3.2; // circuit + DEL
esp_x = 18; esp_y = 22.5; esp_ep = 1.0;     // ESP32-C3 Super Mini
usb_h = 3.2; usb_l = 9; usb_depasse = 1.5;  // prise USB-C
fiche_l = 12; fiche_h = 7; fiche_long = 26; // fiche du câble, mesurée

/* [Hauteurs] */
ep_fond = 5.6;                     // contient les glissières de la braquette
jeu_piles = 2;                     // au-dessus de la boîte à piles
ep_plateau = 3;
h_anneau_feuille = 3.8;             // entre les DEL et la membrane
ep_feuille = 0.8;
h_bouton = 10;                     // capuchon au-dessus de la membrane
ep_dessus = 1.6;                   // dessus du capuchon : laisse passer la lumière
ep_cote = 2;
h_collerette = 6.5; h_serrage = 3.2;
course_max = 3;
dent_l = 4; dent_p = 0.9;          // dent qui empêche le capuchon de tourner

/* [Rayons] */
r_bouton = 46; r_bride = 48.5; chanfrein = 4; jeu = 0.4;
r_int = 56.5; r_ext = 65; r_vis = 60.7;
pli_h = 2.4; pli_l = 5; pli_ep = 1.1;

/* [Fixations : mêmes vis que la V1] */
n_vis = 6; d_insert = 4; prof_insert = 6; d_passage = 3.4;
r_poteaux = 51.5; angles_poteaux = [90, 200, 340]; // inégaux : un seul sens possible
entraxe_mur = 100;                 // vis de la braquette : mêmes trous au mur que la V1

/* [Divers] */
r_ressorts = 47.5; angles_ressorts = [30, 150, 210, 330];
roulettes = [[2, 2.5], [27.2, -16], [-27.2, -16]]; // sous les pattes du capuchon
ep_patte = 4; ecrou_m2 = 4.3; prof_ecrou = 2.4; reglage = 1.5;
ressort_d = 6; h_ressort = 12;     // longueur du ressort au repos (libre : 15)
pion_d = 8; pion_ep = 1.6; tige_d = 3;
angles_vis_anneau = [350, 65, 170, 245]; r_vis_anneau = 41.1;
fentes_anneau = [[298, 318], [222, 240]]; // passage des fils de l'anneau
pile_y = 9;                        // bord inférieur de la boîte à piles
// L'ESP32 est le plus bas possible : la fiche USB traverse la paroi, et
// l'antenne (bout opposé à l'USB) reste loin des microrupteurs et des piles.
esp_y0 = -40;                      // bord de la carte, côté USB
h_esp = 4.6;                       // entre le plateau et la carte : passage des fils
esp_bord = 1;                      // bord de carte libre de soudures, au bout de l'antenne
// Plaque perforée pour les composants, posée au fond
plaque_x = 60; plaque_y = 20; plaque_y0 = -46; plaque_ep = 1.6; plaque_pied = 2;
// Clips : 1,5 x épaisseur x crochet / longueur² = environ 2 % de flexion (PETG)
bras_ep = 1.2; crochet = 0.55;

/* [Braquette murale] */
ep_braq = 3.5;
tenons = [[-34, 22], [34, 22], [-34, -22], [34, -22]];
tenon_l = 12; tenon_large = 14; tenon_h = 3; // queue d'aronde à 45°
course = 14;                       // descente du bouton pour l'accrocher
jeu_tenon = 0.35;
loquet_x = 20; loquet_y = -48; loquet_ep = 3.5; ergot_d = 4; ergot_h = 2.5;
loquet_base = -5; loquet_levee = 2.9; // déplacement de la lame au déclic

$fn = 96;

z_plateau = ep_fond + pile_h + jeu_piles;        // dessous du plateau
z_dessus = z_plateau + ep_plateau;
z_feuille = z_dessus + anneau_h + h_anneau_feuille; // rebord du boîtier
z_trou = z_feuille - micro_trou_dessus;          // vis des microrupteurs
z_usb = z_plateau - h_esp - esp_ep - usb_h / 2;  // axe de la prise
z_creux_ressort = z_feuille - pion_ep - h_ressort;
echo(diametre = 2 * r_ext, depuis_le_mur = ep_braq + z_feuille + ep_feuille + h_bouton,
     del_capuchon = h_anneau_feuille + ep_feuille + h_bouton - ep_dessus);

// Quatre pieds et des butées pour la plaque perforée
module support_plaque() intersection() {
    cylinder(r = r_int + 1, h = 30);
    for (x = [-1, 1]) scale([x, 1, 1]) translate([0, 0, ep_fond - 0.01]) {
        for (y = [plaque_y0, plaque_y0 + plaque_y - 3]) translate([plaque_x / 2 - 3, y, 0]) cube([3, 3, plaque_pied]);
        translate([plaque_x / 2 + 0.4, plaque_y0 + plaque_y - 10, 0]) cube([1.6, 12, plaque_pied + plaque_ep + 1]);
        translate([plaque_x / 2 - 8, plaque_y0 + plaque_y + 0.4, 0]) cube([10, 1.6, plaque_pied + plaque_ep + 1]);
    }
}

module boitier() {
    difference() {
        union() {
            difference() {
                cylinder(r = r_ext, h = z_feuille);
                translate([0, 0, ep_fond]) cylinder(r = r_int, h = z_feuille);
            }
            intersection() {
                cylinder(r = r_ext - 1, h = z_plateau);
                for (a = angles_poteaux) rotate(a) hull() {
                    translate([r_poteaux, 0, 0]) cylinder(d = 8, h = z_plateau);
                    translate([r_int + 1, 0, 0]) cylinder(d = 8, h = z_plateau);
                }
            }
            // Cadre de la boîte à piles
            translate([-pile_l / 2 - 2, pile_y - 2, ep_fond - 0.01]) difference() {
                cube([pile_l + 4, pile_p + 4, 4]);
                translate([1.6, 1.6, -1]) cube([pile_l + 0.8, pile_p + 0.8, 6]);
                for (x = [0, pile_l - 12]) translate([x + 2, -1, -1]) cube([12, pile_p + 6, 6]);
            }
            support_plaque();
        }
        for (i = [0 : n_vis - 1]) rotate(i * 360 / n_vis + 30)
            translate([r_vis, 0, z_feuille - 9]) cylinder(d = d_insert, h = 10);
        // Trou profond sous l'insert : une vis trop longue ne bute plus
        for (a = angles_poteaux) rotate(a) translate([r_poteaux, 0, ep_fond + 1]) {
            cylinder(d = 3.4, h = z_plateau);
            translate([0, 0, z_plateau - prof_insert - ep_fond - 1]) cylinder(d = d_insert, h = prof_insert + 1);
        }
        glissieres();
        // Passage de la fiche USB-C, en face de la prise
        translate([0, -r_ext - 1, z_usb]) rotate([-90, 0, 0]) linear_extrude(14)
            offset(r = 3) square([fiche_l + 1 - 6 + 2, fiche_h + 2 - 6 + 1], center = true);
    }
}

// Queue d'aronde : étroite côté mur, large côté bouton
module queue(l, large, h) rotate([90, 0, 0]) linear_extrude(l, center = true)
    polygon([[-large / 2 + h, 0], [large / 2 - h, 0], [large / 2, h], [-large / 2, h]]);

// Creux au dos du boîtier : entrée large en bas, glissière en haut
module glissieres() {
    j = jeu_tenon;
    for (t = tenons) translate([t[0], t[1], 0]) {
        l = tenon_l + course + 1;
        translate([0, tenon_l / 2 + 0.2 - l / 2, -0.01]) {
            queue(l, tenon_large + 4 * j, tenon_h + j); // jeu j aussi sur les pentes
            // évasement du bas, contre l'élargissement de la première couche
            translate([0, 0, -0.01]) cube([tenon_large - 2 * tenon_h + 2 * j + 0.8, l, 0.6], center = true);
        }
        translate([-tenon_large / 2 - 0.9, -course - tenon_l / 2 - 0.8, -0.01]) cube([tenon_large + 1.8, tenon_l + 1.4, tenon_h + j + 0.01]);
    }
    // Couloir de l'ergot, avec la dent qui le retient
    translate([loquet_x, loquet_y, -0.01]) linear_extrude(ergot_h + 0.7) {
        g = -ergot_d / 2 - 0.4; d = ergot_d / 2 + loquet_levee + 0.6; c = loquet_levee - ergot_d / 2;
        polygon([[g, -course - 3], [d, -course - 3], [d, 2.5], [g, 2.5], [g, -2.4], [c, -2.4], [c, -5], [g, -10]]);
    }
}

module loquet() {
    l = loquet_base - loquet_y;
    translate([loquet_x - loquet_ep / 2, loquet_y - 4, -ep_braq]) cube([loquet_ep, l + 5, ep_braq - 0.2]);
    translate([loquet_x, loquet_y, -1]) { cylinder(d = ergot_d, h = 1 + ergot_h - 0.6, $fn = 32); translate([0, 0, 1 + ergot_h - 0.61]) cylinder(d1 = ergot_d, d2 = ergot_d - 1.2, h = 0.6, $fn = 32); }
    // Languette qui dépasse sous le bouton : pousser à droite pour libérer
    hull() {
        translate([loquet_x - loquet_ep / 2, loquet_y - 5, -ep_braq]) cube([loquet_ep, 2, ep_braq - 0.2]);
        translate([loquet_x - loquet_ep / 2, -70, -ep_braq]) cube([loquet_ep, 2, ep_braq - 0.2]);
    }
    translate([loquet_x - 5, -72, -ep_braq]) cube([10, 5, ep_braq - 0.2]);
}

module socle_braquette() {
    difference() {
        translate([0, 0, -ep_braq]) linear_extrude(ep_braq) offset(r = -3) offset(delta = 3) union() {
            for (x = [-34, 34]) hull() for (y = [-26, 26]) translate([x, y]) circle(d = 18);
            hull() for (x = [-34, 34]) translate([x, 24]) circle(d = 18);
            hull() for (x = [-34, 34]) translate([x, 0]) circle(d = 18);
            hull() for (y = [-1, 1]) translate([0, y * entraxe_mur / 2]) circle(d = 17);
        }
        // Débattement de la lame
        translate([loquet_x - loquet_ep / 2 - 1.5, -80, -ep_braq - 1]) cube([loquet_ep + 1.5 + loquet_levee + 1.5, 80 + loquet_base, ep_braq + 2]);
        // Vis murales #8 (4 mm), têtes noyées ; trou du bas allongé pour la mise à niveau
        for (y = [-1, 1]) hull() for (x = [-1, 1] * (y > 0 ? 0 : 2.5)) translate([x, y * entraxe_mur / 2, -ep_braq - 0.1]) cylinder(d = 4.6, h = 9);
        for (y = [-1, 1]) hull() for (x = [-1, 1] * (y > 0 ? 0 : 2.5)) translate([x, y * entraxe_mur / 2, -2.5]) cylinder(d1 = 4.6, d2 = 9.8, h = 2.6);
        translate([0, 27, -0.7]) linear_extrude(1) text("HAUT", size = 8, halign = "center", valign = "center", font = "Liberation Sans:style=Bold");
    }
    for (t = tenons) translate([t[0], t[1], -0.01]) queue(tenon_l, tenon_large, tenon_h);
}
module braquette() { socle_braquette(); loquet(); }

// Place un enfant devant chacune des 3 pattes. Repère local : x = 0 sur la face de
// la patte, x > 0 vers l'extérieur, roulette vers +y.
module places_micro() {
    translate([roulettes[0][0] - 8, roulettes[0][1] - micro_e / 2, 0]) rotate(90) mirror([0, 1, 0]) children();
    for (m = [0, 1]) mirror([m, 0, 0])
        translate([roulettes[1][0] - micro_e / 2, roulettes[1][1] + 8, 0]) mirror([0, 1, 0]) children();
}

module plateau() { // repère du boîtier
    difference() {
        union() {
            translate([0, 0, z_plateau]) cylinder(r = r_int - jeu, h = ep_plateau);
            places_micro() translate([-ep_patte, -9, z_trou - reglage - 4])
                cube([ep_patte, 18, z_plateau - z_trou + reglage + 4.01]);
            for (a = angles_ressorts) rotate(a)
                translate([r_ressorts, 0, z_creux_ressort - 1.6]) cylinder(d = ressort_d + 3.4, h = z_plateau - z_creux_ressort + 1.7);
            support_esp();
        }
        places_micro() {
            translate([0, -micro_l / 2 - 0.6, z_plateau - 1]) cube([micro_e + 0.6, micro_l + 1.2, ep_plateau + 2]);
            for (t = [-1, 1] * entraxe_trous_micro / 2) {
                hull() for (d = [-1, 1] * reglage) translate([-ep_patte - 1, t, z_trou + d])
                    rotate([0, 90, 0]) cylinder(d = 2.2, h = ep_patte + 2, $fn = 24);
                hull() for (d = [-1, 1] * reglage) translate([-ep_patte - 1, t, z_trou + d])
                    rotate([0, 90, 0]) cylinder(d = ecrou_m2 / cos(30), h = prof_ecrou + 1, $fn = 6);
            }
        }
        for (a = angles_ressorts) rotate(a)
            translate([r_ressorts, 0, z_creux_ressort]) cylinder(d = ressort_d + 0.8, h = 40);
        for (a = angles_poteaux) rotate(a) translate([r_poteaux, 0, z_plateau - 1]) cylinder(d = d_passage, h = 9);
        for (a = angles_vis_anneau) rotate(a) {
            hull() for (d = [-0.6, 0.6]) translate([r_vis_anneau + d, 0, z_plateau - 1]) cylinder(d = 2.4, h = 9, $fn = 24);
            hull() for (d = [-0.6, 0.6]) translate([r_vis_anneau + d, 0, z_plateau - 1]) cylinder(d = ecrou_m2 / cos(30), h = 2.5, $fn = 6);
        }
        for (f = fentes_anneau) rotate(f[0]) translate([0, 0, z_plateau - 1]) rotate_extrude(angle = f[1] - f[0])
            translate([37.2, 0]) square([4.3, 9]);
        // Repères gravés dessous
        gravure("HAUT", 30, 9); gravure("NO = MILIEU", 16, 5.5); gravure("ANTENNE", -10, 4);
    }
}
module gravure(t, y, h) translate([0, y, z_plateau - 0.01]) mirror([1, 0, 0]) linear_extrude(0.7)
    text(t, size = h, halign = "center", valign = "center", font = "Liberation Sans:style=Bold");

// L'ESP32 est tenu par ses deux bouts ; les deux rangées de soudures restent libres
x_cran = 12;                       // crans de la bride, loin des fils
module support_esp() {
    z0 = z_plateau - h_esp;        // dos de la carte
    yb = esp_y0 + esp_y;           // bout de l'antenne
    // Deux appuis au milieu du dos
    for (y = [7.5, 15]) translate([-4, esp_y0 + y, z0]) cube([8, 2.5, h_esp + 0.01]);
    for (x = [-1, 1]) scale([x, 1, 1]) {
        // Rainures des deux coins (rien devant l'antenne)
        difference() {
            translate([5.2, yb - esp_bord, z0 - esp_ep - 1.8]) cube([5.8, esp_bord + 2.4, h_esp + esp_ep + 1.81]);
            translate([4, yb - esp_bord - 1, z0 - esp_ep - 0.15]) cube([5.3, esp_bord + 1.2, esp_ep + 0.3]);
        }
        // Butée côté USB : la carte ne sort pas quand on débranche
        translate([6.9, esp_y0 - 0.3 - 1.8, 0]) rotate([90, 0, 90]) linear_extrude(2.4)
            polygon([[0, z_plateau + 0.01], [0, z0 - esp_ep], [1.2, z0 - esp_ep], [1.8, z0 - esp_ep + 0.5], [1.8, z_plateau + 0.01]]);
        // Cran de la bride
        translate([0, esp_y0 + 3, 0]) rotate([90, 0, 0]) linear_extrude(5, center = true)
            polygon([[x_cran, z_plateau + 0.01], [x_cran, z0 - 0.5], [x_cran + 1.6, z0 - 0.5], [x_cran + 1.6 + crochet, z0 + 1],
                     [x_cran + 1.6 + crochet, z0 + 2.5], [x_cran + 1.6, z0 + 2.5], [x_cran + 1.6, z_plateau + 0.01]]);
    }
}

// Bride : passe par-dessus la prise USB-C, sans toucher aux soudures
module bride() {
    z0 = z_plateau - h_esp; zs = z0 - esp_ep - usb_h; // dessus du métal de la prise
    xb = x_cran + 1.6 + crochet + 0.1;
    translate([0, esp_y0 + 3, 0]) rotate([90, 0, 0]) linear_extrude(4, center = true) {
        translate([-xb - bras_ep, zs - 2.4]) square([2 * (xb + bras_ep), 2.4]);
        for (x = [-1, 1]) scale([x, 1]) {
            translate([usb_l / 2 + 0.2, zs - 0.01]) square([1.4, 1.2]); // centre la prise
            polygon([[xb, zs - 2.4], [xb + bras_ep, zs - 2.4], [xb + bras_ep, z0 + 3.9], [xb, z0 + 3.9],
                     [xb - crochet, z0 + 3.3], [xb - crochet, z0 + 2.6], [xb, z0 + 2.6]]);
        }
    }
}

// Pion : transmet la poussée du ressort ; sa tige bute au fond après course_max
module pion() {
    translate([0, 0, z_feuille - pion_ep]) cylinder(d = pion_d, h = pion_ep, $fn = 48);
    translate([0, 0, z_creux_ressort + course_max]) cylinder(d = tige_d, h = h_ressort - course_max + 0.1, $fn = 32);
}

module trous_collerette(d) for (i = [0 : n_vis - 1]) rotate(i * 360 / n_vis + 30) translate([r_vis, 0]) circle(d = d, $fn = 32);

module membrane() {
    r_pli = (r_bride + jeu + r_int) / 2;
    difference() {
        union() {
            linear_extrude(ep_feuille) difference() { circle(r = r_ext); trous_collerette(d_passage); }
            rotate_extrude() translate([r_pli, 0]) polygon([[-pli_l / 2, 0], [0, pli_h], [pli_l / 2, 0]]);
        }
        rotate_extrude() translate([r_pli, 0])
            polygon([[-pli_l / 2 + pli_ep, -1], [-pli_l / 2 + pli_ep, 0], [0, pli_h - pli_ep], [pli_l / 2 - pli_ep, 0], [pli_l / 2 - pli_ep, -1]]);
    }
}

module capuchon() {
    d = r_bride - r_bouton;
    // Pattes qui enfoncent les roulettes
    for (p = roulettes) translate([p[0], p[1], 0]) cylinder(d = 8, h = h_bouton - ep_dessus + 0.01);
    // Rainure : la dent de la collerette empêche le capuchon de tourner
    difference() {
        union() {
            coque();
            intersection() { cylinder(r = r_bouton - 1, h = h_bouton - chanfrein); translate([-4, -r_bouton, 0]) cube([8, 3.6, h_bouton]); }
        }
        translate([-dent_l / 2 - 0.4, -r_bouton - 5, 1.6]) cube([dent_l + 0.8, 5 + dent_p + 0.3, h_bouton]);
    }
}

module coque() {
    d = r_bride - r_bouton;
    rotate_extrude() difference() {
        polygon([[0, 0], [r_bride, 0], [r_bride, 0.8], [r_bouton, 0.8 + d], [r_bouton, h_bouton - chanfrein], [r_bouton - chanfrein, h_bouton], [0, h_bouton]]);
        polygon([[-1, -1], [r_bouton - ep_cote, -1], [r_bouton - ep_cote, h_bouton - chanfrein - 0.6], [r_bouton - chanfrein - 1, h_bouton - ep_dessus], [-1, h_bouton - ep_dessus]]);
    }
}

module collerette() {
    d = r_bride - r_bouton;
    translate([-dent_l / 2, -r_bouton - 1.5, 3.6]) cube([dent_l, 1.5 + dent_p, h_collerette - 3.6]); // dent, en bas
    difference() {
        hull() { cylinder(r = r_ext, h = h_collerette - 1); cylinder(r = r_ext - 1, h = h_collerette); }
        translate([0, 0, -1]) cylinder(r = r_bouton + jeu + 0.1, h = 20);
        translate([0, 0, -1]) cylinder(r = r_int, h = h_serrage + 1);
        translate([0, 0, -0.01]) cylinder(r1 = r_bride + jeu + 1, r2 = r_bouton + jeu, h = d + 1.6);
        translate([0, 0, -1]) linear_extrude(20) trous_collerette(d_passage);
        translate([0, 0, h_collerette - 3]) linear_extrude(4) trous_collerette(6.2);
    }
}

// --- Matériel factice ------------------------------------------------------------
module piles() translate([-pile_l / 2, pile_y, ep_fond]) cube([pile_l, pile_p, pile_h]);
module micros() places_micro() translate([0, 0, z_trou]) {
    translate([0, -micro_l / 2, -micro_trou_dessous]) cube([micro_e, micro_l, micro_h]);
    for (y = [-8, 0, 8]) translate([micro_e / 2 - 1.5, y - 0.3, -micro_trou_dessous - cosses]) cube([3, 0.6, cosses]);
    for (t = [-1, 1] * entraxe_trous_micro / 2) translate([micro_e, t, 0]) rotate([0, 90, 0]) cylinder(d = 3.8, h = 1.6, $fn = 24);
    hull() {
        translate([micro_e / 2 - 2, -7, 8]) cube([4, 0.4, 0.4]);
        translate([micro_e / 2 - 2, 8, micro_trou_dessus - 5]) cube([4, 0.4, 0.4]);
    }
    translate([micro_e / 2 - 2, 8, micro_trou_dessus - 2.4]) rotate([0, 90, 0]) cylinder(d = 4.8, h = 4, $fn = 32);
}
module anneau() translate([0, 0, z_dessus]) difference() { cylinder(r = anneau_r_ext, h = anneau_h); translate([0, 0, -1]) cylinder(r = anneau_r_int, h = 9); }
module esp() {
    zc = z_plateau - h_esp - esp_ep;
    translate([-esp_x / 2, esp_y0, zc]) cube([esp_x, esp_y, esp_ep]);
    translate([-usb_l / 2, esp_y0 - usb_depasse, zc - usb_h]) cube([usb_l, 7.35, usb_h]);
}
module fiche() {
    translate([-fiche_l / 2, esp_y0 - usb_depasse - fiche_long, z_usb - fiche_h / 2]) cube([fiche_l, fiche_long, fiche_h]);
    translate([0, esp_y0 - usb_depasse - fiche_long, z_usb]) rotate([90, 0, 0]) cylinder(d = 4, h = 25);
}
module pions() for (a = angles_ressorts) rotate(a) translate([r_ressorts, 0, 0]) pion();
// Plaque perforée et composants : C1 Ø10 x 20, MOSFET canal P couché, résistances au centre
module plaque() translate([0, 0, ep_fond + plaque_pied]) {
    translate([-plaque_x / 2, plaque_y0, 0]) cube([plaque_x, plaque_y, plaque_ep]);
    translate([0, 0, plaque_ep]) {
        translate([23, plaque_y0 + plaque_y, 5]) rotate([90, 0, 0]) cylinder(d = 10, h = plaque_y);
        translate([-29, plaque_y0 + 1, 0]) cube([10.5, 18, 4.7]);
        translate([-16, plaque_y0 + 2, 0]) cube([32, 16, 2.6]);
    }
}

module assemblage(e = 0) {
    color("mediumpurple") translate([0, 0, -e * 1.2]) braquette();
    color("dimgray") boitier();
    color("seagreen") translate([0, 0, e * 0.5]) piles();
    color("peru") translate([0, 0, e * 0.5]) plaque();
    translate([0, 0, e * 1.6]) {
        color("gainsboro") plateau();
        color("red") micros();
        color("gold") translate([0, 0, e * 0.3]) anneau();
        color("royalblue") esp();
        color("orange") bride();
        color("orange") translate([0, 0, e * 0.3]) pions();
    }
    color("lightblue", 0.6) translate([0, 0, z_feuille + e * 2.4]) membrane();
    color("white", 0.85) translate([0, 0, z_feuille + ep_feuille + e * 2.8]) capuchon();
    color("dimgray") translate([0, 0, z_feuille + ep_feuille + e * 3.4]) collerette();
}

// --- Sélection (orientation d'impression) ------------------------------------------
if (piece == "boitier") boitier();
else if (piece == "plateau") rotate([180, 0, 0]) translate([0, 0, -z_dessus]) plateau();
else if (piece == "bride") rotate([90, 0, 0]) translate([0, -esp_y0 - 1, 0]) bride(); // à plat : bras solides
else if (piece == "pion") rotate([180, 0, 0]) translate([0, 0, -z_feuille]) pion();
else if (piece == "membrane") membrane();
else if (piece == "capuchon") rotate([180, 0, 0]) translate([0, 0, -h_bouton]) capuchon();
else if (piece == "collerette") rotate([180, 0, 0]) translate([0, 0, -h_collerette]) collerette();
else if (piece == "braquette") translate([0, 0, ep_braq]) braquette();
else if (piece == "assemblage") assemblage();
else if (piece == "eclate") assemblage(25);
