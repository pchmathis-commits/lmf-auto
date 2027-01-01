"""Décor de Versailles en maison de poupée (vidéos 3D) : chambre de la Reine, passage caché, Œil-de-bœuf, chambre du Roi,
passage du Roi en dessous, escalier de la Reine. Pièces alignées et simplifiées, coupe rouge vers -y.
x de gauche à droite : Roi (-37 à -26), Œil-de-bœuf (-25,5 à -13,5), passage (-13 à 3), Reine (0 à 11), antichambre (11,5 à 20), escalier (20 à 36)."""
import math
import random

from .base import pi
from .decor_eiffel import poutre

YF, YB = 9.5, 18.0                # moitié gauche : plan de coupe, mur du fond des chambres
YC = 12.0                         # fond du passage
HP, BAS = 7.5, -4.9               # hauteur des grandes pièces, dessous de la maquette
PX0, PX1 = 1.5, 2.75              # porte cachée, dans le mur du fond de la chambre (y = 9)


def matieres(B):
    m = B.matiere
    m("soie", (.66, .60, .48), .6)
    m("rose", (.55, .17, .20), .7)
    m("vert_soie", (.13, .27, .15), .7)
    m("boiserie", (.62, .60, .55), .5)
    m("parquet", (.27, .15, .07), .35, (1.1, .28))
    m("marbre", (.50, .33, .26), .3)
    m("marbre_vert", (.10, .17, .14), .3)
    m("soie_roi", (.035, .07, .20), .6)
    m("miroir", (.55, .6, .66), .06, metal=1)
    m("flamme_b", (1, .62, .25), lueur=16)
    m("couloir", (.27, .33, .35), .7)
    m("linge", (.80, .77, .72), .8)


def coupe_x(B, o, x0, x1, z0, z1, y, e=.03):
    """Plaque rouge : ce qui est tranché, vu de face."""
    o.boite(x0, x1, y - e, y, z0, z1, B.ROUGE)


def mur_x(B, o, x0, x1, y0, y1, z0, z1, m, porte=None, coupe=True):
    """Mur perpendiculaire à x. porte = (ya, yb, h)."""
    if porte:
        a, b, h = porte
        o.boite(x0, x1, y0, a, z0, z1, m)
        o.boite(x0, x1, b, y1, z0, z1, m)
        o.boite(x0, x1, a, b, z0 + h, z1, m)
        for x, s in ((x0, -1), (x1, 1)):                # chambranle doré
            p, q = sorted((x, x + s * .05))
            for u, v, w, t in ((a - .14, a, z0, z0 + h + .14), (b, b + .14, z0, z0 + h + .14), (a, b, z0 + h, z0 + h + .14)):
                o.boite(p, q, u, v, w, t, B.LAITON)
    else:
        o.boite(x0, x1, y0, y1, z0, z1, m)
    if coupe:
        coupe_x(B, o, x0, x1, z0, z1, y0)


def cadre(B, o, x0, x1, z0, z1, y, e=.07, m=None):
    """Cadre doré sur un mur du fond (face vers -y)."""
    m = m or B.LAITON
    for a, b, c, d in ((x0, x1, z0, z0 + e), (x0, x1, z1 - e, z1), (x0, x0 + e, z0, z1), (x1 - e, x1, z0, z1)):
        o.boite(a, b, y - .05, y, c, d, m)


def bouquets(B, o, x0, x1, z0, z1, y, pas=.62, sauf=None, mats=("rose", "vert_soie"), k=1):
    """Semis de fleurs sur une tenture (face vers -y)."""
    nz, nx = max(1, int((z1 - z0) / pas)), max(1, int((x1 - x0) / pas))
    for j in range(nz):
        for i in range(nx):
            x = x0 + (x1 - x0) * (i + .5 + (.25 if j % 2 else -.25)) / nx
            z = z0 + (z1 - z0) * (j + .5) / nz
            if sauf and sauf(x, z):
                continue
            yy = y - .012
            for dx, dz, r, m in ((0, .06, .085, mats[0]), (-.09, -.03, .05, mats[0]), (.09, -.03, .05, mats[0]), (0, -.11, .06, mats[1])):
                r *= k
                o.face([(x + dx * k - r, yy, z + dz * k), (x + dx * k, yy, z + dz * k - r), (x + dx * k + r, yy, z + dz * k), (x + dx * k, yy, z + dz * k + r)], None, B.mats[m])


def lustre(B, x, y, z, r=.8):
    o = B.mailles("lustre", (x, y, z))
    poutre(o, (x, y, z), (x, y, HP), .03, B.LAITON)
    o.anneau(x, y, 0, .12, z - .5, z + .3, 0, 2 * pi, B.LAITON, ro1=.04, seg=10)
    for i in range(10):
        a = 2 * pi * i / 10
        p = (x + r * math.cos(a), y + r * math.sin(a), z)
        poutre(o, (x, y, z - .3), p, .03, B.LAITON)
        o.anneau(p[0], p[1], 0, .035, z, z + .2, 0, 2 * pi, B.IVOIRE, seg=8)
        o.anneau(p[0], p[1], 0, .045, z + .2, z + .36, 0, 2 * pi, B.mats["flamme_b"], ro1=.005, seg=8)
        o.anneau(x + .7 * r * math.cos(a + .3), y + .7 * r * math.sin(a + .3), 0, .01, z - .5, z - .28, 0, 2 * pi, B.mats["miroir"], ro1=.05, seg=6)
    return o.fin()


def lit(B, nom, x, y, soie, semis, vide=True):
    """Grand lit à la duchesse adossé au mur du fond (tête en y), dais et plumes."""
    o = B.mailles(nom)
    l, p = 1.25, 2.5
    o.boite(x - l, x + l, y - p, y, .25, .62, B.LAITON)
    for a in (-1, 1):
        for b in (-p + .1, -.1):
            o.boite(x + a * l - .07, x + a * l + .07, y + b - .07, y + b + .07, 0, .3, B.LAITON)
    o.boite(x - l + .05, x + l - .05, y - p + .05, y, .62, .92, B.mats["linge"])
    o.boite(x - l - .04, x + l + .04, y - p - .04, y - 1.1, .30, .98, soie)        # courtepointe
    o.boite(x - .9, x - .05, y - .75, y - .2, .92, 1.12, B.mats["linge"])
    o.boite(x + .05, x + .9, y - .75, y - .2, .92, 1.12, B.mats["linge"])
    bouquets(B, o, x - l, x + l, .34, .96, y - p - .04, .42, mats=semis, k=.8)
    o.boite(x - l - .1, x + l + .1, y - .12, y, .6, 2.3, B.LAITON)                # tête de lit
    o.boite(x - l + .05, x + l - .05, y - .15, y - .1, .8, 2.15, soie)
    zd = 4.7
    o.boite(x - l - .25, x + l + .25, y - 2.0, y, zd, zd + .28, B.LAITON)         # dais
    o.boite(x - l - .15, x + l + .15, y - 1.9, y, zd - .45, zd, soie)
    for i in range(9):                                                         # lambrequin
        xx = x - l - .15 + (2 * l + .3) * i / 9
        w = (2 * l + .3) / 9
        o.face([(xx, y - 1.91, zd - .4), (xx + w / 2, y - 1.91, zd - .72), (xx + w, y - 1.91, zd - .4)], None, soie)
        o.boite(xx + w / 2 - .03, xx + w / 2 + .03, y - 1.93, y - 1.89, zd - .82, zd - .7, B.LAITON)
    for s in (-1, 1):                                                          # rideaux plissés
        for i in range(8):
            yy = y - .12 - .13 * i
            a, b = sorted((x + s * (l + .02 + .06 * (i % 2)), x + s * (l + .17 + .06 * (i % 2))))
            o.boite(a, b, yy - .13, yy, .15, zd - .4, soie)
        for yy in (y - 1.85, y - .2):                                          # plumes
            for k in range(6):
                o.anneau(x + s * (l + .05) + .05 * math.cos(k), yy + .05 * math.sin(k), 0, .05 + .025 * k, zd + .28 + .12 * k, zd + .40 + .12 * k, 0, 2 * pi, B.mats["linge"],
                         ro1=.08 + .025 * k if k < 5 else .01, seg=10)
    return o.fin()


def balustrade(B, o, x0, x1, y, h=.85, m=None):
    m = m or B.LAITON
    o.boite(x0, x1, y - .09, y + .09, 0, .1, m)
    o.boite(x0, x1, y - .09, y + .09, h - .1, h, m)
    n = max(2, int((x1 - x0) / .24))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        o.anneau(x, y, 0, .07, .1, .35, 0, 2 * pi, m, ro1=.035, seg=8)
        o.anneau(x, y, 0, .035, .35, h - .1, 0, 2 * pi, m, ro1=.055, seg=8)


def applique(B, o, x, y, z):
    o.boite(x - .05, x + .05, y - .1, y, z - .3, z + .1, B.LAITON)
    for s in (-1, 1):
        poutre(o, (x, y - .08, z - .1), (x + s * .17, y - .2, z), .025, B.LAITON)
        o.anneau(x + s * .17, y - .2, 0, .03, z, z + .16, 0, 2 * pi, B.IVOIRE, seg=8)
        o.anneau(x + s * .17, y - .2, 0, .04, z + .16, z + .3, 0, 2 * pi, B.mats["flamme_b"], ro1=.005, seg=8)


def cheminee_x(B, o, x, y, s):
    """Cheminée et miroir contre un mur perpendiculaire à x ; s = sens vers la pièce."""
    def b(d0, d1, y0, y1, z0, z1, m):
        p, q = sorted((x + s * d0, x + s * d1))
        o.boite(p, q, y0, y1, z0, z1, m)
    b(0, .4, y - .9, y - .6, 0, 1.15, B.mats["marbre"])
    b(0, .4, y + .6, y + .9, 0, 1.15, B.mats["marbre"])
    b(0, .48, y - 1, y + 1, 1.15, 1.28, B.mats["marbre"])
    b(0, .02, y - .6, y + .6, 0, 1.15, B.NOIR)
    b(0, .04, y - .8, y + .8, 1.5, 4.2, B.mats["miroir"])
    for p, q, c, d in ((-.92, -.8, 1.4, 4.3), (.8, .92, 1.4, 4.3), (-.92, .92, 4.2, 4.34), (-.92, .92, 1.38, 1.5)):
        b(0, .08, y + p, y + q, c, d, B.LAITON)


def porte_secrete(B):
    """Feuille de porte couverte de la même tenture que le mur, charnière à gauche, s'ouvre vers le passage (rotation z positive)."""
    o = B.mailles("porte_secrete", (PX0, 9.02, 0))
    o.boite(PX0 + .015, PX1 - .015, 9.0, 9.07, .02, 1.0, B.mats["boiserie"])
    o.boite(PX0 + .015, PX1 - .015, 9.0, 9.07, 1.0, 2.55, B.mats["soie"])
    cadre(B, o, PX0 + .12, PX1 - .12, .22, .85, 9.0, .04)
    bouquets(B, o, PX0 + .05, PX1 - .05, 1.08, 2.5, 9.0, .55)
    o.boite(PX0 + .015, PX1 - .015, 9.07, 9.09, .02, 2.55, B.BOIS)
    o.anneau(PX1 - .15, 8.97, 0, .035, 1.16, 1.23, 0, 2 * pi, B.LAITON, seg=10)
    return o.fin()


def porte_double(B, x, ya, yb, h, m=None):
    """Deux battants blanc et or dans un mur perpendiculaire à x. Fermés à rotation 0 ; l'un tourne en +, l'autre en -."""
    res, mid = [], (ya + yb) / 2
    for y0, y1, g in ((ya, mid, ya), (mid, yb, yb)):
        o = B.mailles("battant", (x, g, 0))
        o.boite(x - .05, x + .05, y0 + .01, y1 - .01, .02, h - .02, m or B.mats["boiserie"])
        for s in (-1, 1):
            p, q = sorted((x + s * .05, x + s * .08))
            for z0, z1 in ((.2, h * .36), (h * .42, h - .2)):
                for a, b, c, d in ((y0 + .12, y1 - .12, z0, z0 + .05), (y0 + .12, y1 - .12, z1 - .05, z1), (y0 + .12, y0 + .17, z0, z1), (y1 - .17, y1 - .12, z0, z1)):
                    o.boite(p, q, a, b, c, d, B.LAITON)
        res.append(o.fin())
    return res


def chateau(B):
    """Construit tout. Renvoie un dictionnaire d'objets (portes, lustres…)."""
    matieres(B)
    M, R = B.mats, {}
    par, boi, soi, orr = M["parquet"], M["boiserie"], M["soie"], B.LAITON
    # ------------------------------------------------ chambre de la Reine
    o = B.mailles("reine")
    o.boite(-.5, 11.5, 0, 9.5, -.45, 0, par)
    coupe_x(B, o, -.5, 11.5, -.45, 0, 0)
    for a, b, c, d in ((0, PX0, 0, HP), (PX1, 11, 0, HP), (PX0, PX1, 2.57, HP)):        # mur du fond, percé
        o.boite(a, b, 9.0, 9.5, c, d, soi)
    cache = lambda x, z: PX0 - .1 < x < PX1 + .1 and z < 2.6
    for a, b in ((0, PX0), (PX1, 4.1), (7.3, 11)):                                     # lambris bas
        o.boite(a, b, 8.96, 9.0, 0, 1.0, boi)
        cadre(B, o, a + .12, b - .12, .22, .85, 8.96, .04)
        o.boite(a, b, 8.93, 9.0, 1.0, 1.06, orr)
    bouquets(B, o, .15, 4.0, 1.15, 5.6, 9.0, sauf=cache)
    bouquets(B, o, 7.4, 10.85, 1.15, 5.6, 9.0)
    bouquets(B, o, 4.3, 7.1, 2.3, 4.2, 9.0)
    for a, b in ((.05, 4.15), (7.25, 10.95)):
        for c, d, e, f in ((a, b, 5.62, 5.72), (a, a + .07, 1.06, 5.7), (b - .07, b, 1.06, 5.7)):
            o.boite(c, d, 8.94, 9.0, e, f, orr)
    o.boite(0, 11, 8.7, 9.0, 5.9, 6.3, orr)                                            # corniche
    o.boite(0, 11, 8.5, 9.0, 6.3, 6.5, boi)
    for i in range(18):
        o.boite(.25 + .6 * i, .55 + .6 * i, 8.62, 8.72, 5.95, 6.25, boi)
    for x in (3.0, 8.9):                                                               # tableaux ovales
        for r0, r1, m, y in ((0, .55, M["couloir"], 8.9), (.55, .68, orr, 8.86)):
            n = 28
            for i in range(n):
                a, b = 2 * pi * i / n, 2 * pi * (i + 1) / n
                P = lambda r, t: (x + r * math.cos(t), y, 7.0 - .0 + .75 * r * math.sin(t))
                o.face([P(r0, a), P(r1, a), P(r1, b), P(r0, b)][::-1] if r0 else [P(0, 0), P(r1, a), P(r1, b)][::-1], None, m)
    mur_x(B, o, -.5, 0, 0, 9.5, 0, HP, boi)
    mur_x(B, o, 11, 11.5, 0, 9.5, 0, HP, boi, porte=(2.6, 4.8, 3.3))
    for y0, y1 in ((.4, 2.1), (5.3, 8.6)):                                             # panneaux dorés du mur de droite
        for a, b, c, d in ((y0, y1, 1.2, 1.26), (y0, y1, 5.5, 5.56), (y0, y0 + .06, 1.2, 5.5), (y1 - .06, y1, 1.2, 5.5)):
            o.boite(10.95, 11, a, b, c, d, orr)
    for x in (.0, 10.92):
        o.boite(x, x + .08, 0, 9, 5.9, 6.3, orr)
        o.boite(x, x + .08, 0, 9, .95, 1.03, orr)
    cheminee_x(B, o, 0, 4.2, 1)
    o.boite(-.5, 11.5, 0, 9.5, HP, HP + .45, boi)
    coupe_x(B, o, -.5, 11.5, HP, HP + .45, 0)
    balustrade(B, o, 3.5, 7.9, 5.3)
    for s, x in ((1, 3.5), (1, 7.9)):
        for k in range(12):                       # retours de la balustrade
            yy = 5.3 + 3.6 * k / 12
            if x == 3.5 or k < 12:
                o.anneau(x, yy, 0, .06, .1, .75, 0, 2 * pi, orr, ro1=.05, seg=8)
        o.boite(x - .08, x + .08, 5.3, 8.9, .75, .85, orr)
        o.boite(x - .08, x + .08, 5.3, 8.9, 0, .1, orr)
    o.boite(8.5, 10.2, 8.1, 8.9, 0, 1.0, B.BOIS)                                       # commode et fauteuils
    o.boite(8.4, 10.3, 8.0, 8.9, 1.0, 1.07, M["marbre"])
    cadre(B, o, 8.65, 10.05, .2, .9, 8.1, .05)
    for x, y in ((9.4, 5.9), (1.0, 6.6)):
        o.boite(x - .38, x + .38, y - .35, y + .35, .32, .52, soi)
        o.boite(x - .38, x + .38, y + .28, y + .38, .5, 1.25, soi)
        for a in (-.34, .34):
            for b in (-.3, .3):
                o.boite(x + a - .03, x + a + .03, y + b - .03, y + b + .03, 0, .32, orr)
            o.boite(x + a - .04, x + a + .04, y - .33, y + .3, .72, .78, orr)
    applique(B, o, .8, 8.96, 2.6)
    applique(B, o, 3.45, 8.96, 2.6)
    R["reine"] = o.fin()
    R["lit_reine"] = lit(B, "lit_reine", 5.7, 9.0, soi, ("rose", "vert_soie"))
    R["lustre_reine"] = lustre(B, 5.7, 3.2, 4.9, 1.0)
    R["secrete"] = porte_secrete(B)
    R["battants"] = porte_double(B, 11.25, 2.6, 4.8, 3.3)
    # ------------------------------------------------ passage caché, derrière le mur, et cabinet au-dessus
    o = B.mailles("passage")
    for a, b, c, d in ((-13, -4.4, YF, YC), (-1.2, 3.2, YF, YC), (-4.4, -1.2, YF + 1.15, YC)):     # sol, percé par l'escalier du Roi
        o.boite(a, b, c, d, -.45, 0, par)
    for a, b in ((-13, -4.4), (-1.2, -.5)):
        coupe_x(B, o, a, b, -.45, 0, YF)
    coupe_x(B, o, -4.4, -1.2, -.45, 0, YF + 1.15)
    o.boite(-13, 3.2, YC, YC + .3, 0, HP, M["couloir"])
    o.boite(3.2, 3.5, YF, YC, 0, 3, M["couloir"])
    o.boite(-13, 3.5, YC - .05, YC, 0, .22, B.BOIS)
    for i in range(7):
        a = -12.7 + 1.95 * i
        cadre(B, o, a, a + 1.55, .45, 2.65, YC, .035, B.mats["boiserie"])
    for x in (-10.0, -5.15, -.3):
        applique(B, o, x, YC, 1.95)
    o.boite(-13, 3.5, YF, YC + .3, 3.0, 3.4, par)
    coupe_x(B, o, -13, -.5, 3.0, 3.4, YF)
    for i in range(6):                            # bibliothèque du cabinet, à l'étage
        a = -12.3 + 2.0 * i
        o.boite(a, a + 1.7, YC - .35, YC, 3.4, 6.2, B.BOIS)
        rnd = random.Random(i)
        for j in range(4):
            x = a + .1
            while x < a + 1.5:
                w = rnd.uniform(.06, .14)
                o.boite(x, x + w, YC - .42, YC - .34, 3.55 + .66 * j, 3.55 + .66 * j + rnd.uniform(.35, .5), rnd.choice((M["couloir"], M["marbre"], B.MARINE, orr, soi)))
                x += w + .01
    o.boite(-13, -.5, YF, YC + .3, HP, HP + .45, boi)
    coupe_x(B, o, -13, -.5, HP, HP + .45, YF)
    R["passage"] = o.fin()
    # ------------------------------------------------ Œil-de-bœuf et chambre du Roi
    o = B.mailles("roi")
    for a, b in ((-25.5, -13), (-37.5, -25.5)):
        o.boite(a, b, YF, YB + .4, -.45, 0, par)
        o.boite(a, b, YF, YB + .4, HP, HP + .45, boi)
    for z in (-.45, HP):
        coupe_x(B, o, -37.5, -13, z, z + .45, YF)
    mur_x(B, o, -13.5, -13, YF, YB + .4, 0, HP, boi, porte=(10.3, 11.7, 2.6))
    mur_x(B, o, -26, -25.5, YF, YB + .4, 0, HP, boi, porte=(12.2, 14.2, 3.3))
    mur_x(B, o, -37.5, -37, YF, YB + .4, 0, HP, boi)
    o.boite(-25.5, -13.5, YB, YB + .4, 0, HP, boi)
    for i in range(5):                            # miroirs et pilastres
        a = -25.1 + 2.34 * i
        if i != 2:
            o.boite(a + .25, a + 1.95, YB - .04, YB, 1.2, 4.6, M["miroir"])
            cadre(B, o, a + .15, a + 2.05, 1.1, 4.7, YB, .1)
        cadre(B, o, a + .15, a + 2.05, .2, .95, YB, .05)
    o.boite(-20.5, -18.3, YB - .03, YB, 0, 3.3, M["boiserie"])
    cadre(B, o, -20.5, -18.3, 0, 3.4, YB, .12)
    o.boite(-25.5, -13.5, YB - .3, YB, 4.95, 5.15, orr)
    o.boite(-25.5, -13.5, YB - .12, YB, 5.15, 6.9, orr)                             # la frise dorée
    for i in range(30):
        o.boite(-25.4 + .4 * i, -25.2 + .4 * i, YB - .2, YB - .1, 5.25 + .1 * (i % 3), 6.3 + .15 * (i % 2), boi)
    n = 36                                        # la fenêtre ovale qui donne son nom à la pièce
    for i in range(n):
        a, b = 2 * pi * i / n, 2 * pi * (i + 1) / n
        P = lambda r, t, y: (-19.4 + 1.35 * r * math.cos(t), y, 6.0 + .9 * r * math.sin(t))
        o.face([P(0, 0, YB - .32), P(1, b, YB - .32), P(1, a, YB - .32)], None, M["vitre_aube"] if "vitre_aube" in M else B.matiere("vitre_aube", (.30, .42, .70), lueur=1.6))
        o.face([P(1, a, YB - .34), P(1.22, a, YB - .34), P(1.22, b, YB - .34), P(1, b, YB - .34)], None, orr)
    for x in (-24.2, -21.6, -17.2):               # banquettes
        o.boite(x - .7, x + .7, YB - .75, YB - .15, .3, .5, M["soie_roi"])
        for a in (-.6, .6):
            o.boite(x + a - .04, x + a + .04, YB - .7, YB - .2, 0, .3, orr)
    # chambre du Roi : soie bleue
    o.boite(-37, -26, YB, YB + .4, 0, HP, M["soie_roi"])
    bouquets(B, o, -36.9, -26.1, 1.2, 5.6, YB, .7, mats=("or_semis", "or_semis") if "or_semis" in M or B.matiere("or_semis", (.55, .36, .12), .5) else None)
    o.boite(-37, -26, YB - .05, YB, 0, 1.0, boi)
    for i in range(6):
        cadre(B, o, -36.8 + 1.8 * i, -35.2 + 1.8 * i, .2, .85, YB - .05, .05)
    o.boite(-37, -26, YB - .08, YB, 1.0, 1.08, orr)
    o.boite(-37, -26, YB - .3, YB, 5.9, 6.4, orr)
    applique(B, o, -34.3, YB, 2.6)
    applique(B, o, -28.7, YB, 2.6)
    cheminee_x(B, o, -37, 13.5, 1)
    for x in (-28.0,):
        o.boite(x - .38, x + .38, 14.6, 15.3, .32, .52, M["soie_roi"])
        o.boite(x - .38, x + .38, 15.22, 15.32, .5, 1.25, M["soie_roi"])
        for a in (-.34, .34):
            for b in (14.65, 15.25):
                o.boite(x + a - .03, x + a + .03, b - .03, b + .03, 0, .32, orr)
    R["roi"] = o.fin()
    R["lit_roi"] = lit(B, "lit_roi", -31.5, YB, M["soie_roi"], ("or_semis", "or_semis"))
    R["lustre_oeil"] = lustre(B, -19.4, 13.8, 5.0, 1.0)
    R["lustre_roi"] = lustre(B, -31.5, 12.4, 5.0, 1.0)
    R["porte_oeil"] = porte_double(B, -13.25, 10.3, 11.7, 2.6)
    # ------------------------------------------------ passage du Roi, à l'entresol
    o = B.mailles("entresol")
    zb = -3.15
    o.boite(-37.5, -.5, YF, YC + .3, BAS, zb, B.QUAI, par)
    coupe_x(B, o, -37.5, -.5, zb - .35, zb, YF)
    o.boite(-37.5, -.5, YC, YC + .3, zb, -.45, B.PIERRE)
    o.boite(-37.5, -37, YF, YC, zb, -.45, B.PIERRE)
    for k in range(13):                           # escalier qui remonte vers la porte cachée
        o.boite(-4.4 + .245 * k, -4.4 + .245 * (k + 1), YF, YF + 1.1, zb, zb + .242 * (k + 1), B.DALLE)
        coupe_x(B, o, -4.4 + .245 * k, -4.4 + .245 * (k + 1), zb, zb + .242 * (k + 1), YF)
    for x in (-33, -28, -23, -18, -13.5, -9.3, -5.6):
        applique(B, o, x, YC, -1.35)
    R["entresol"] = o.fin()
    # ------------------------------------------------ dessous de la Reine, antichambre, escalier
    o = B.mailles("escalier")
    o.boite(-.5, 20, 0, 12.3, BAS, -.45, B.PIERRE)
    coupe_x(B, o, -.5, 20, BAS, BAS + .3, 0)
    mv, ma = M["marbre_vert"], M["marbre"]
    o.boite(11.5, 20, 0, 9.5, -.45, 0, par)
    coupe_x(B, o, 11.5, 20, -.45, 0, 0)
    o.boite(11.5, 20, 9, 9.5, 0, HP, ma)
    o.boite(20, 36, 9, 9.5, BAS, HP, boi)
    o.boite(11.5, 20, 0, 9.5, HP, HP + .45, boi)
    coupe_x(B, o, 11.5, 20, HP, HP + .45, 0)
    for i in range(4):
        o.boite(11.9 + 2.0 * i, 13.3 + 2.0 * i, 8.95, 9, 1.2, 5.2, mv)
        cadre(B, o, 11.8 + 2.0 * i, 13.4 + 2.0 * i, 1.1, 5.3, 8.95, .08)
    o.boite(11.5, 20, 8.7, 9, 5.9, 6.3, orr)
    mur_x(B, o, 19.7, 20.2, 0, 9.5, 0, HP, boi, porte=(1.6, 6.4, 4.4))
    nb = 22
    for k in range(nb):
        x0, x1, z = 20.2 + .42 * k, 20.2 + .42 * (k + 1), -.2 * (k + 1)
        o.boite(x0, x1, .3, 9, BAS, z, ma if k % 2 else boi)
        coupe_x(B, o, x0, x1, z - .5, z, .3)
    xe = 20.2 + .42 * nb
    o.boite(xe, 38, .3, 9.5, BAS, -4.4, boi)
    for i in range(7):                            # panneaux de marbre du grand escalier
        o.boite(20.8 + 2.15 * i, 22.4 + 2.15 * i, 8.94, 9, .4, 5.0, (ma, mv)[i % 2])
        cadre(B, o, 20.7 + 2.15 * i, 22.5 + 2.15 * i, .3, 5.1, 8.94, .09)
        o.boite(20.8 + 2.15 * i, 22.4 + 2.15 * i, 8.94, 9, -4, -.3, mv)
    for k in range(0, nb, 1):                     # rampe du fond
        x, z = 20.4 + .42 * k, -.2 * (k + 1)
        o.anneau(x, 8.2, 0, .1, z, z + .75, 0, 2 * pi, mv, ro1=.07, seg=8)
    poutre(o, (20.2, 8.2, .7), (xe, 8.2, .7 - .2 * nb), .16, ma)
    R["escalier"] = o.fin()
    # ------------------------------------------------ toiture-terrasse à balustres
    o = B.mailles("toiture")
    for a, b, y in ((-37.5, -.6, YF + .35), (-.4, 20, .35)):
        z = HP + .45
        o.boite(a, b, y - .2, y + .2, z, z + .2, B.PIERRE)
        o.boite(a, b, y - .2, y + .2, z + 1.0, z + 1.2, B.PIERRE)
        for i in range(int((b - a) / .42)):
            o.anneau(a + .2 + .42 * i, y, 0, .13, z + .2, z + 1.0, 0, 2 * pi, B.PIERRE, ro1=.08, seg=8)
        for i in range(int((b - a) / 5) + 1):
            o.boite(a + 5 * i, a + .5 + 5 * i, y - .25, y + .25, z, z + 1.3, B.PIERRE)
    R["toiture"] = o.fin()
    o = B.mailles("cour")                         # dallage noir et blanc, comme la cour de Marbre
    for i in range(62):
        for j in range(8):
            o.boite(-37.5 + 1.218 * i, -37.5 + 1.218 * (i + 1), -1 + 1.3 * j, -1 + 1.3 * (j + 1), BAS, BAS + .03, (boi, mv)[(i + j) % 2])
    R["cour"] = o.fin()
    R["socle"] = B.socle(-37.5, 38, -1, 19, BAS)
    return R
