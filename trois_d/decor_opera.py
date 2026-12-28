"""Palais Garnier réutilisable (vidéos 3D), tranché dans sa longueur : on voit la moitié y > 0, la coupe est à y = 0, rue à z = 0.
De gauche à droite : foyer, salle, scène. Dessous : cinq planchers de machinerie, puis la grande cuve voûtée (« le lac »).
Grandes proportions réelles, détails schématiques."""
import math
import random

from .base import entre, pi

SCENE, PLAFOND_CUVE = 7.0, -3.0        # plancher de la scène, dessus des voûtes
DESSOUS = (-3.0, -1.0, 1.0, 3.0, 5.0)  # les cinq niveaux entre la cuve et la scène
FOND, EAU = -11.2, -6.0                # fond de la cuve, niveau de l'eau
XA, XB, PROF, PAS = -24.0, 24.0, 12.5, 6.0
TRAPPE = (7.5, 10.5, 3.8)              # x0, x1, profondeur : le puits de la trappe, ouvert vers nous
E = .05


def rouge(B, o, x0, x1, z0, z1):
    """Face tranchée."""
    o.boite(x0, x1, -E, 0, z0, z1, B.ROUGE)


def matieres(B):
    m = B.obj.setdefault("mo", {})
    if not m:
        m["pierre"] = B.matiere("pierre_opera", (.52, .43, .31), .85)
        m["voute"] = B.matiere("voute", (.40, .33, .26), .9, (.9, .34))
        m["or"] = B.matiere("dorure", (.80, .50, .16), .32, metal=.85)
        m["velours"] = B.matiere("velours_rouge", (.33, .012, .02), .8)
        m["bois"] = B.matiere("bois_scene", (.33, .17, .07), .7)
        m["cuivre"] = B.matiere("cuivre_vert", (.13, .31, .25), .6)
        m["terre"] = B.matiere("terre_coupe", (.20, .028, .024), .95)
        m["vitre"] = B.matiere("vitre_or", (1, .52, .18), lueur=2.4)
        m["flamme"] = B.matiere("flamme_opera", (1, .60, .22), lueur=11)
        m["nappe"] = B.matiere("nappe", (.02, .13, .30), .25, lueur=.25)
        v = m["pane"] = B.matiere("eau_coupe", (.015, .10, .15), .1)
        next(x for x in v.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Alpha"].default_value = .42
    return m


def terrain(B):
    """Sol tranché autour de la cuve, nappe d'eau dessous. Commun au chantier et à l'Opéra."""
    m = matieres(B)
    rue = B.matiere("rue_opera", (.13, .12, .12), .9)
    o = B.mailles("terrain")
    for a, b in ((-75, XA - 1), (XB + 1, 62)):
        o.boite(a, b, 0, 34, -13, 0, m["terre"], rue)
    o.boite(XA - 1, XB + 1, PROF + 1, 34, -13, 0, m["terre"], rue)
    o.boite(-75, 62, 0, 34, -18, -13, m["nappe"])
    o.boite(-75, 62, 0, 34, -20, -18, m["terre"])
    rnd = random.Random(1861)            # cailloux et veines dans la terre tranchée
    clair, sombre = B.matiere("caillou", (.34, .10, .075), .95), B.matiere("veine", (.115, .016, .016), .95)
    for i in range(260):
        x, z = rnd.uniform(-74, 61), rnd.uniform(-12.6, -1)
        if XA - 2.4 < x < XB + 2.4:
            continue
        if i % 4:
            a, n = rnd.uniform(.10, .34), 7
            pts = [(x + a * rnd.uniform(.8, 1.2) * math.cos(2 * pi * j / n), -.03, z + .7 * a * math.sin(2 * pi * j / n)) for j in range(n)]
            o.face(pts, None, clair if i % 3 else sombre)
        else:
            w = rnd.uniform(1.5, 5)
            o.face([(x - w, -.02, z), (x, -.02, z - .12), (x + w, -.02, z + .05), (x, -.02, z + .14)], None, sombre)
    # cuve : murs et fond épais, tranchés
    o.boite(XA - 1, XA, 0, PROF + 1, -13, -.6, m["voute"])
    o.boite(XB, XB + 1, 0, PROF + 1, -13, -.6, m["voute"])
    o.boite(XA, XB, PROF, PROF + 1, -13, -.6, m["voute"])
    o.boite(XA, XB, 0, PROF, -13, FOND, m["voute"])
    rouge(B, o, XA - 1, XA, -13, -.6)
    rouge(B, o, XB, XB + 1, -13, -.6)
    rouge(B, o, XA, XB, -13, FOND)
    return o.fin()


def piliers(B):
    m = matieres(B)
    o = B.mailles("piliers")
    for i in range(1, 8):
        x = XA + PAS * i
        for y in (0, 4.2, 8.4):
            o.boite(x - .4, x + .4, y, y + .8, FOND, -5.2, m["voute"])
            o.boite(x - .5, x + .5, y, y + .9, -5.25, -5, m["pierre"])
        rouge(B, o, x - .4, x + .4, FOND, -5.02)
    return o.fin()


def voutes(B):
    m = matieres(B)
    o = B.mailles("voutes")
    n = 12
    for i in range(8):
        x0 = XA + PAS * i
        y0 = TRAPPE[2] if x0 < TRAPPE[0] < x0 + PAS else 0
        pts = [(x0 + PAS / 2 - 2.6 * math.cos(pi * k / n), -5 + 1.5 * math.sin(pi * k / n)) for k in range(n + 1)]
        for (xa, za), (xb, zb) in zip(pts, pts[1:]):
            o.face([(xa, y0, za), (xb, y0, zb), (xb, PROF, zb), (xa, PROF, za)], [(0, xa), (0, xb), (PROF, xb), (PROF, xa)], m["voute"])
            o.face([(xa, y0 - E, za), (xb, y0 - E, zb), (xb, y0 - E, -3.23), (xa, y0 - E, -3.23)], None, B.ROUGE)
        for a, b in ((x0, x0 + .4), (x0 + PAS - .4, x0 + PAS)):
            o.boite(a, b, y0, PROF, -5, -3.23, m["voute"])
            o.boite(a, b, y0 - E, y0, -5, -3.23, B.ROUGE)
        for y in (4.2, 8.4):          # arcs doubleaux
            for (xa, za), (xb, zb) in zip(pts, pts[1:]):
                o.face([(xa, y, za - .28), (xb, y, zb - .28), (xb, y, zb), (xa, y, za)], None, m["pierre"])
                o.face([(xa, y, za - .28), (xa, y + .8, za - .28), (xb, y + .8, zb - .28), (xb, y, zb - .28)], None, m["pierre"])
    return o.fin()


def dessous(B):
    """Cinq planchers de machinerie percés par la trappe, poteaux, tambours et cordages."""
    m = matieres(B)
    a, b, p = TRAPPE
    o = B.mailles("dessous")
    for z in DESSOUS + (SCENE,):
        for x0, x1, y0 in ((-4, a, 0), (b, XB, 0), (a, b, p)):
            o.boite(x0, x1, y0, PROF, z - .22, z, m["bois"])
            o.boite(x0, x1, y0 - E, y0, z - .22, z, B.ROUGE)
    for z in DESSOUS:
        for x in (-2.5, 1.5, 5.2, 12.8, 16.5, 20.5):
            for y in (.5, 6, 11):
                o.boite(x - .11, x + .11, y, y + .22, z, z + 1.8, B.BOIS)
        for x in (3.3, 14.7, 18.5):
            if (int(z) + int(x)) % 4 != 1:
                o.tube([(x - .9, 1), (x + .9, 1)], .42, m=m["bois"], y=4, z=z + .75, seg=18)
                for s in (-1, 1):
                    o.tube([(x + s * .95 - .05, 1), (x + s * .95 + .05, 1)], .72, m=B.BOIS, y=4, z=z + .8, seg=18)
        for x in (-1, 11.6, 19.5):
            o.anneau(x, 5.5, 0, .09, z + 1.25, z + 1.5, 0, 2 * pi, m["flamme"], seg=8)
    o.boite(XB - .4, XB, 0, PROF, -3, SCENE, m["pierre"])
    o.boite(-4, XB - .4, PROF, PROF + .4, -3, SCENE - .22, m["voute"])
    o.boite(-4.6, -4, 0, PROF, -3, SCENE, m["pierre"])
    rouge(B, o, -4.6, -4, -3, SCENE)
    rouge(B, o, XB - .4, XB, -3, SCENE)
    # sous la salle : massif de caves voûtées
    o.boite(XA, -4.6, 0, PROF, -3, -.2, m["pierre"])
    rouge(B, o, XA, -4.6, -3, -2.4)
    for i in range(5):
        x = XA + .6 + 3.75 * i
        o.boite(x, x + 3, -E, 0, -2.4, 1.6, B.NOIR)
    return o.fin()


def elevation(B):
    """Foyer, salle, cage de scène, coupole et toits."""
    m = matieres(B)
    G = 27.0                             # demi-largeur visible
    o = B.mailles("opera")
    # --- salle : parterre en pente, corbeille de balcons, plafond, coupole
    cx = -14.0
    o.boite(XA, -4.6, 0, G - 10, -.2, 3.2, m["pierre"])
    rouge(B, o, XA, -4.6, 1.6, 3.2)
    for i in range(14):
        x = -5.8 - 1.1 * i
        z = 5.2 + .13 * i
        o.boite(x - 1.1, x, 0, 9.6, 3.2, z, m["bois"])
        rouge(B, o, x - 1.1, x, 3.2, z)
        for j in range(12):
            y = .15 + .78 * j
            if math.hypot(x - cx, y) < 9.4:
                o.boite(x - .55, x - .05, y, y + .66, z + .1, z + .5, m["velours"])
                o.boite(x - .66, x - .5, y, y + .66, z + .1, z + 1.05, m["velours"])
    for k, z in enumerate((9.2, 12.6, 16.0, 19.4)):
        r = 9.2 + .5 * k
        o.anneau(cx, 0, r, 12.4, z - .35, z, .28, pi, m["pierre"], coupe=B.ROUGE, seg=60)
        o.anneau(cx, 0, r - .12, r + .1, z - .35, z + .95, .28, pi, m["or"], seg=60)
        o.anneau(cx, 0, r + .1, r + .45, z + .95, z + 1.05, .28, pi, m["velours"], seg=60)
        for i in range(15):
            t = .32 + (pi - .36) * i / 14
            x, y = cx + (r + 1.3) * math.cos(t), (r + 1.3) * math.sin(t)
            o.anneau(x, y, 0, .15, z, z + 3.1, 0, 2 * pi, m["or"], seg=8)
            x, y = cx + (r - .2) * math.cos(t), (r - .2) * math.sin(t)
            o.anneau(x, y, 0, .11, z + .4, z + .66, 0, 2 * pi, m["flamme"], seg=6)
    o.anneau(cx, 0, 12.3, 12.7, 3.2, 24, .28, pi, m["velours"], coupe=B.ROUGE, seg=60)
    o.anneau(cx, 0, 0, 12.7, 24, 24.5, 0, pi, m["pierre"], coupe=B.ROUGE, dessus=m["or"], seg=60)
    for z0, z1, r0, r1 in ((24.5, 31, 13.4, 13.4), (31, 37, 13.8, 11.2), (37, 41, 11.2, 6.2), (41, 42.8, 6.2, 1.6)):
        o.anneau(cx, 0, r0 - .6, r0, z0, z1, 0, pi, m["pierre"] if z0 < 30 else m["cuivre"], coupe=B.ROUGE, ro1=r1, ri1=max(.1, r1 - .6), seg=48)
    o.anneau(cx, 0, 0, 1.6, 42.8, 45.5, 0, pi, m["or"], ro1=.5, seg=20)
    # lustre
    for z, r in ((20.1, 1.0), (19.2, 1.9), (18.4, 1.5)):
        o.anneau(cx, 1.9, r - .12, r, z, z + .12, 0, 2 * pi, m["or"], seg=28)
        for i in range(16):
            t = 2 * pi * i / 16
            o.anneau(cx + r * math.cos(t), 1.9 + r * math.sin(t), 0, .13, z + .12, z + .46, 0, 2 * pi, m["flamme"], ro1=.03, seg=6)
    o.anneau(cx, 1.9, 0, .06, 18.4, 24, 0, 2 * pi, m["or"], seg=6)
    o.anneau(cx, 1.9, 0, .5, 17.4, 18.4, 0, 2 * pi, m["or"], ro1=1.4, seg=20)
    # --- cadre de scène : 15,5 m d'ouverture, rideau relevé
    for y0, y1, z0, z1 in ((7.75, G, SCENE - .4, 51), (0, 7.75, 21, 51)):
        o.boite(-4.6, -3.6, y0, y1, z0, z1, m["pierre"])
    rouge(B, o, -4.6, -3.6, 21, 51)
    o.boite(-4.95, -4.6, 7.0, 8.6, SCENE - .4, 21.8, m["or"])
    o.boite(-4.95, -4.6, 0, 7.75, 20.4, 21.8, m["or"])
    for i in range(9):
        o.anneau(-3.1, 4.4 + .42 * i, 0, .3, SCENE, 21, 0, 2 * pi, m["velours"], seg=8)
        o.anneau(-3.1, .2 + .95 * i, 0, .5, 17.4 + .25 * abs(4 - i), 21, 0, 2 * pi, m["velours"], seg=8)
    # --- cage de scène : murs, toiles peintes, grils
    for x0, x1, y0, y1 in ((XB - 1, XB, 0, G), (-3.6, XB, G - 1, G)):
        o.boite(x0, x1, y0, y1, 0 if x0 > 0 else SCENE, 51, m["pierre"])
    rouge(B, o, XB - 1, XB, SCENE, 51)
    o.boite(-3.6, XB, PROF, G, SCENE - .22, SCENE, m["bois"])
    foret = [B.matiere(f"toile{i}", c, .95) for i, c in enumerate(((.05, .12, .14), (.07, .18, .20), (.12, .26, .30)))]
    rnd = random.Random(1875)
    for i, x in enumerate((13.5, 16.5, 19.5)):    # forêt peinte sur trois plans
        for j in range(9):
            y = .3 + 2.1 * j + rnd.uniform(-.4, .4)
            h = 9 + 1.6 * i + rnd.uniform(0, 3)
            o.boite(x, x + .1, y, y + .5, SCENE, SCENE + h, foret[i])
            o.boite(x - .02, x + .1, y - 1.0, y + 1.5, SCENE + h * .5, SCENE + h, foret[i])
    o.boite(21.6, 21.8, 0, 20, SCENE, 24, B.matiere("ciel_peint", (.10, .20, .42), .9, lueur=.15))
    for z in (30, 37, 44):
        o.boite(-3.6, XB - 1, 0, G - 1, z, z + .3, B.ACIER)
        rouge(B, o, -3.6, XB - 1, z, z + .3)
        for x in range(-2, 22, 4):
            o.boite(x, x + .08, 2, 2.08, 24.5 if z == 30 else z - 6.7, z, B.IVOIRE)
    for i, x in enumerate((1, 5, 9)):
        o.boite(x, x + .12, 1, 16, 25, 29.5, foret[i])
    # fronton de la cage de scène et sa statue
    for x0, x1 in ((-5.4, XB + .8),):
        o.face([(x0, G + .8, 51), (x0, -0, 61), (x1, -0, 61), (x1, G + .8, 51)], None, m["cuivre"])
        o.face([(x0, 0, 60.2), (x0, G + .8, 50.3), (x1, G + .8, 50.3), (x1, 0, 60.2)], None, m["pierre"])
        for x in (x0, x1):
            o.face([(x, 0, 51), (x, G + .8, 51), (x, 0, 61)], None, m["pierre"])
        rouge(B, o, x0, x1, 60, 61)
        o.boite(x0, x1, G - .2, G + .8, 50, 51, m["pierre"])
    o.boite(-6, -4.4, 0, .9, 59, 62.6, m["pierre"])
    o.anneau(-5.2, .3, 0, .8, 62.6, 66.2, 0, 2 * pi, m["or"], ro1=.35, seg=12)
    for s in (-1, 1):
        o.boite(-5.2 + s * .8 - .12, -5.2 + s * .8 + .12, .2, .45, 65.6, 68, m["or"])
    o.boite(-6.1, -4.3, .2, .45, 65.5, 65.8, m["or"])
    # --- enveloppe latérale de la salle
    o.boite(XA, -4.6, G - 4, G - 3, 0, 24.5, m["pierre"])
    o.boite(XA, -4.6, 13.4, G - 3, 24.5, 25.2, m["cuivre"])
    # --- foyer et grande façade à gauche
    F = -44.0
    for z, h in ((0, 6.6), (7, 9.4), (17, 5.6)):
        o.boite(F, XA, 0, G, z - .4 if z else -.6, z, m["pierre"])
        rouge(B, o, F, XA, z - .4 if z else -.6, z)
        o.boite(F, XA, G - 1, G, z, z + h, m["pierre"])
        for i in range(6):
            x = F + 2.2 + 3.4 * i
            o.anneau(x, 5.5, 0, .42, z, z + h, 0, 2 * pi, m["or"] if z == 7 else m["pierre"], seg=14)
            o.anneau(x, 12, 0, .42, z, z + h, 0, 2 * pi, m["or"] if z == 7 else m["pierre"], seg=14)
            o.boite(x + .7, x + 2.6, G - 1.1, G - 1, z + 1, z + h - 1.2, m["vitre"])
            o.anneau(x + 1.7, 3, 0, .28, z + h - 1.9, z + h - 1.4, 0, 2 * pi, m["flamme"], seg=8)
    o.boite(F, XA, 0, G, 22.6, 23.4, m["pierre"], m["cuivre"])
    rouge(B, o, F, XA, 22.6, 23.4)
    for x0, x1 in ((F - .9, F), (XA - .9, XA)):
        for y0, y1, z0, z1 in ((0, G, 6.6, 7), (0, G, 16.4, 17), (0, G, 22.6, 24.5), (0, 1.2, 0, 23), (4.6, 6, 0, 23), (9.4, 10.8, 0, 23), (14.2, 15.6, 0, 23), (19, 20.4, 0, 23), (24, G, 0, 23)):
            o.boite(x0, x1, y0, y1, z0, z1, m["pierre"])
        rouge(B, o, x0, x1, 0, 24.5)
    for y in (2.2, 24.6):                # groupes dorés de la façade
        o.anneau(F + .6, y, 0, 1.1, 24.5, 28.5, 0, 2 * pi, m["or"], ro1=.3, seg=10)
    # escalier d'honneur (schématique)
    for i in range(16):
        o.boite(F + 8 + .5 * i, F + 8.5 + .5 * i, 6.5, 11.5, 0, .42 * (i + 1), B.IVOIRE)
    # arrière du bâtiment : administration
    o.boite(XB, 44, 0, G - 4, -.4, 0, m["pierre"])
    for z in (0, 6, 12, 18):
        o.boite(XB, 44, 0, G - 4, z + 5.6, z + 6, m["pierre"])
        rouge(B, o, XB, 44, z + 5.6, z + 6)
        o.boite(XB, 44, G - 5, G - 4, z, z + 5.6, m["pierre"])
        for x in (30, 37):
            o.boite(x, x + .4, 0, G - 5, z, z + 5.6, m["pierre"])
            rouge(B, o, x, x + .4, z, z + 5.6)
        for x in (26, 32.5, 39.5):
            o.boite(x, x + 2, G - 5.1, G - 5, z + 1.2, z + 4.4, m["vitre"])
    o.boite(43.2, 44, 0, G - 4, 0, 24, m["pierre"])
    rouge(B, o, 43.2, 44, 0, 24)
    return o.fin()


def surface(B):
    """Plan d'eau de la cuve et sa tranche translucide, à l'origine z = niveau. Renvoie (surface, tranche) ; tranche.scale.z = profondeur."""
    m = matieres(B)
    o = B.mailles("surface")
    o.face([(XA, 0, 0), (XB, 0, 0), (XB, PROF, 0), (XA, PROF, 0)], None, B.EAU)
    s = o.fin()
    o = B.mailles("tranche_eau")
    o.face([(XA, .02, -1), (XB, .02, -1), (XB, .02, 0), (XA, .02, 0)], None, m["pane"])
    return s, o.fin()


def barque(B):
    """3,8 m de long, avant vers +x, ligne de flottaison à z = 0. Lanterne à l'avant (point (1.55, 0, 1.75))."""
    m = matieres(B)
    o = B.mailles("barque")
    st = [(-1.9, .30, .50), (-1.5, .50, .38), (-.7, .62, .30), (.3, .62, .30), (1.1, .48, .36), (1.65, .22, .50), (1.95, .03, .66)]
    for (xa, wa, za), (xb, wb, zb) in zip(st, st[1:]):
        for s in (-1, 1):
            a, b = (xa, s * wa, za), (xb, s * wb, zb)
            c, d = (xb, s * wb * .55, -.12), (xa, s * wa * .55, -.12)
            o.face([a, b, c, d] if s > 0 else [d, c, b, a], None, m["bois"])
            o.face([(xa, s * wa, za), (xb, s * wb, zb), (xb, s * (wb + .05), zb + .06), (xa, s * (wa + .05), za + .06)], None, B.BOIS)
        o.face([(xa, -wa * .55, -.05), (xb, -wb * .55, -.05), (xb, wb * .55, -.05), (xa, wa * .55, -.05)], None, B.BOIS)
    o.boite(-1.93, -1.88, -.3, .3, -.1, .52, m["bois"])
    for x in (-1.1, .75):
        o.boite(x, x + .3, -.55, .55, .2, .26, B.BOIS)
    o.boite(1.52, 1.58, -.03, .03, .4, 1.95, B.NOIR)
    o.boite(1.42, 1.68, -.13, .13, 1.55, 1.6, B.LAITON)
    o.boite(1.42, 1.68, -.13, .13, 1.92, 1.97, B.LAITON)
    o.anneau(1.55, 0, 0, .1, 1.6, 1.9, 0, 2 * pi, m["flamme"], seg=10)
    return o.fin()


def rame(B):
    o = B.mailles("rame")
    m = matieres(B)
    o.boite(-.03, .03, -.03, .03, -1.5, .9, m["bois"])
    o.boite(-.10, .10, -.02, .02, -2.1, -1.4, m["bois"])
    return o.fin()


def pompe(B):
    """Pompe à vapeur schématique : (corps, volant). Volant : origine à son axe (0, -.75, 1.5), tourne avec rotation_euler.y."""
    m = matieres(B)
    o = B.mailles("pompe")
    rivet = B.matiere("chaudiere", (.10, .13, .12), .4, metal=.7)
    o.boite(-2.2, 2.2, -.9, .9, 0, .3, B.BOIS)
    o.tube([(-2.0, .7), (-1.9, 1), (.6, 1), (.7, .7)], .62, m=rivet, z=1.15, seg=26)
    for x in (-1.6, -.7, .2):
        o.tube([(x, 1), (x + .1, 1)], .65, m=B.LAITON, z=1.15, seg=26)
    o.anneau(-1.5, 0, 0, .2, 1.6, 4.4, 0, 2 * pi, B.NOIR, seg=16)
    o.anneau(-1.5, 0, 0, .3, 4.4, 4.7, 0, 2 * pi, B.LAITON, ro1=.36, seg=16)
    o.anneau(-.4, 0, 0, .25, 1.7, 2.1, 0, 2 * pi, B.LAITON, ro1=.12, seg=14)
    o.boite(1.0, 1.7, -.4, .4, .3, 1.3, rivet)
    o.anneau(1.35, 0, 0, .16, 1.3, 2.2, 0, 2 * pi, B.ACIER, seg=12)
    corps = o.fin()
    o = B.mailles("volant")
    n = 28
    for i in range(n):
        a, b = 2 * pi * i / n, 2 * pi * (i + 1) / n
        for r0, r1, y in ((.85, 1.0, -.06), (.85, 1.0, .06)):
            f = [(r * math.cos(t), y, r * math.sin(t)) for r, t in ((r0, a), (r1, a), (r1, b), (r0, b))]
            o.face(f, None, B.ROUGE)
        for r in (.85, 1.0):
            o.face([(r * math.cos(a), -.06, r * math.sin(a)), (r * math.cos(b), -.06, r * math.sin(b)), (r * math.cos(b), .06, r * math.sin(b)), (r * math.cos(a), .06, r * math.sin(a))], None, B.ROUGE)
    for i in range(3):
        t = pi * i / 3
        c, s = math.cos(t), math.sin(t)
        o.face([(-.9 * c - .04 * s, 0, -.9 * s + .04 * c), (.9 * c - .04 * s, 0, .9 * s + .04 * c), (.9 * c + .04 * s, 0, .9 * s - .04 * c), (-.9 * c + .04 * s, 0, -.9 * s - .04 * c)], None, B.LAITON)
    return corps, o.fin()


def jet(B, nom, m, r0=.07, r1=.17):
    """Filet d'eau d'un mètre, vers +z."""
    o = B.mailles(nom)
    o.anneau(0, 0, 0, r0, 0, 1, 0, 2 * pi, m, ro1=r1, seg=12)
    return o.fin()


def cone(B, nom, m, r=.5, h=1.0):
    """Flèche pleine pointée vers +z, origine à sa base."""
    o = B.mailles(nom)
    o.anneau(0, 0, 0, r * .45, 0, h * .6, 0, 2 * pi, m, seg=16)
    o.anneau(0, 0, 0, r, h * .6, h, 0, 2 * pi, m, ro1=.01, seg=16)
    return o.fin()
