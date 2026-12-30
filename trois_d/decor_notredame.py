"""Notre-Dame de Paris réutilisable (vidéos 3D) : cathédrale, flèche démontable, charpente, coq (fermé, ouvert, cabossé), île de la Cité.
Grandes dimensions réelles (128 m de long, tours 69 m, faîte 43 m, coq à 96 m), détails schématiques.
Axe X : façade ouest à x = -64, croisée à l'origine, chevet à x = 64. Sud vers -y, sol à z = 0. Prend la base B (voir base.py)."""
import math
import random

from .base import entre, pi
from .decor_eiffel import poutre
from .decor_mont import _baie, _pinacle
from .decor_paris import arbre, copie, immeuble

EAVE, FAITE, NEF = 33.0, 43.0, 7.0            # bas du toit, faîte, demi-largeur du vaisseau
CHEM = 9.3                                     # bord extérieur du chemin de ronde
COQ_Z = 95.05                                  # pattes du coq
CASSE = 61.0                                   # la flèche casse ici


def matieres(B):
    if "nd_pierre" in B.mats:
        return
    B.matiere("nd_pierre", (.62, .54, .42), .9, (1.7, .7))
    B.matiere("nd_clair", (.68, .60, .47), .85)
    B.matiere("nd_plomb", (.17, .20, .25), .45)
    B.matiere("nd_vitre", (.03, .035, .06), .2)
    B.matiere("nd_lum", (1, .50, .17), lueur=2.6)
    B.matiere("nd_noir", (.02, .018, .016), .95)
    B.matiere("nd_chene", (.30, .16, .07), .8)
    B.matiere("nd_brule", (.035, .028, .024), .95)
    B.matiere("nd_statue", (.16, .34, .28), .6)


def _rose(o, x, y, z, r, axe, sens, M):
    """Grande rose : disque de verre et rayons de pierre, en saillie sur un mur perpendiculaire à l'axe."""
    def P(a, q, d):
        u, v = q * math.cos(a), q * math.sin(a)
        return (x + sens * d, y + u, z + v) if axe == "x" else (x + u, y + sens * d, z + v)
    n = 36
    for i in range(n):
        a, b = 2 * pi * i / n, 2 * pi * (i + 1) / n
        o.face([P(a, 0, .1), P(a, r, .1), P(b, r, .1)], None, M["nd_lum"] if i % 3 else M["nd_vitre"])
        o.face([P(a, r, .5), P(a, r * 1.12, .5), P(b, r * 1.12, .5), P(b, r, .5)], None, M["nd_clair"])
        o.face([P(a, r, .1), P(a, r, .5), P(b, r, .5), P(b, r, .1)], None, M["nd_clair"])
        o.face([P(a, r * .5, .25), P(a, r * .56, .25), P(b, r * .56, .25), P(b, r * .5, .25)], None, M["nd_clair"])
    for i in range(16):
        a = 2 * pi * i / 16
        poutre(o, P(a, .1, .2), P(a, r, .2), r * .022, M["nd_clair"])


def _facade(B, o):
    M, c, m = B.mats, B.mats["nd_clair"], B.mats["nd_pierre"]
    x0, x1 = -64, -51
    o.boite(x0, x1, -20.5, 20.5, 0, 43, m, c)
    for z, d in ((15.6, .7), (19.6, .8), (33.6, .8), (42.6, .9)):       # bandeaux
        o.boite(x0 - d, x1, -20.5 - d, 20.5 + d, z, z + .7, c)
    for y in (-20, -7.2, 7.2, 20):                                      # contreforts
        o.boite(x0 - 1.5, x0, y - 1.3, y + 1.3, 0, 33, c)
    for y, w, h in ((-13.6, 4.2, 11), (0, 4.6, 12.5), (13.6, 4.2, 11)):  # portails
        for k in range(5):
            q = w - .5 * k
            pts = [(-q, 0), (q, 0), (q, h * .55 - .2 * k), (q * .6, h * .82 - .35 * k), (0, h - .5 * k), (-q * .6, h * .82 - .35 * k), (-q, h * .55 - .2 * k)]
            f = [(x0 - .15 - .07 * k, y + u, v) for u, v in pts]
            o.face(f[::-1], None, (c, m)[k % 2] if k < 4 else B.BOIS)
        o.boite(x0 - .7, x0 - .45, y - .15, y + .15, 0, h * .55, c)
    for i in range(28):                                                  # galerie des rois
        y = -18.9 + 1.4 * i
        o.boite(x0 - .55, x0, y - .32, y + .32, 16.4, 19.3, c)
        o.anneau(x0 - .6, y, 0, .24, 16.5, 18.9, 0, 2 * pi, m, ro1=.16, seg=7)
    _rose(o, x0, 0, 26.5, 4.9, "x", -1, M)
    for s in (-1, 1):
        for u in (-2.1, 2.1):
            _baie(o, x0, s * 13.6 + u, 21.3, 1.5, 9.5, -1, M["nd_vitre"], c, "x")
    for i in range(38):                                                  # grande galerie à jour
        y = -19.4 + 1.05 * i
        o.boite(x0 - .5, x0 - .2, y - .13, y + .13, 34.3, 42.6, c)
    o.boite(x0 - .05, x0, -20, 20, 34.3, 42.4, M["nd_noir"])
    for s in (-1, 1):                                                    # tours
        a, b = sorted((s * 7.2, s * 20.2))
        o.boite(x0 + .3, x1 - .3, a, b, 43, 67.4, m, c)
        o.boite(x0 - .4, x1 + .4, a - .7, b + .7, 66.4, 67.3, c)
        for t in range(12):
            for y in (a - .5, b + .3):
                o.boite(x0 - .2 + 1.12 * t, x0 + .15 + 1.12 * t, y, y + .2, 67.3, 69, c)
            for x in (x0 - .3, x1 + .1):
                o.boite(x, x + .2, a - .4 + 1.18 * t, a - .05 + 1.18 * t, 67.3, 69, c)
        o.boite(x0 - .4, x1 + .4, a - .7, a - .45, 68.8, 69, c)
        o.boite(x0 - .4, x1 + .4, b + .45, b + .7, 68.8, 69, c)
        o.boite(x0 - .4, x0 - .15, a - .7, b + .7, 68.8, 69, c)
        for q in (x0 + .3, x1 - .3):
            for y in (a, b):
                o.boite(q - .9, q + .9, y - .9, y + .9, 43, 66.4, c)
        for u in (-2.6, 2.6):                                            # baies des cloches
            _baie(o, x0 + .3, (a + b) / 2 + u, 46, 1.7, 18.5, -1, M["nd_noir"], c, "x")
            _baie(o, x1 - .3, (a + b) / 2 + u, 46, 1.7, 18.5, 1, M["nd_noir"], c, "x")
            for y, t in ((a, -1), (b, 1)):
                _baie(o, (x0 + x1) / 2 + u, y, 46, 1.7, 18.5, t, M["nd_noir"], c)
            for k in range(6):
                o.boite(x0 + .02, x0 + .2, (a + b) / 2 + u - 1.6, (a + b) / 2 + u + 1.6, 47.5 + 2.1 * k, 47.7 + 2.1 * k, B.BOIS)


def corps(B):
    """Murs, façade, bas-côtés, arcs-boutants : tout ce qui est en pierre."""
    matieres(B)
    M, c, m = B.mats, B.mats["nd_clair"], B.mats["nd_pierre"]
    rnd = random.Random(1163)
    vit = lambda: M["nd_lum"] if rnd.random() < .55 else M["nd_vitre"]
    o = B.mailles("notre_dame")
    _facade(B, o)
    for s in (-1, 1):
        for a, b in ((-51, -7), (7, 44)):
            for y, h, z0 in ((20, 12, 0), (13, 21.5, 12), (NEF, EAVE, 21.5)):
                y0, y1 = sorted((s * (y - (1.1 if y == NEF else 7)), s * y))
                o.boite(a, b, y0, y1, z0, h, m, c)
            for y, h, z in ((13, 3.2, 12), (NEF, 2.8, 21.5)):            # toits en appentis
                e = 20 if y == 13 else 13
                f = [(a, s * (e + .3), z), (b, s * (e + .3), z), (b, s * y, z + h), (a, s * y, z + h)]
                o.face(f if s < 0 else f[::-1], None, M["nd_plomb"])
            n = round((b - a) / 5.5)
            p = (b - a) / n
            for i in range(n + 1):                                       # contreforts, arcs-boutants
                x = a + p * i
                if i in (0, n) and abs(x) == 7:
                    continue
                o.boite(x - .7, x + .7, *sorted((s * 18, s * 21.4)), 0, 20, c)
                _pinacle(o, x, s * 19.8, 20, 24.5, .85, c)
                q = [(x, s * (19.6 - 12.3 * k / 6), 21.2 + 9.2 * math.sin(pi / 2 * k / 6)) for k in range(7)]
                for u, v in zip(q, q[1:]):
                    poutre(o, u, v, .42, c)
                poutre(o, (x, s * 19.4, 23), (x, s * 7.2, 31.6), .30, c)
            for i in range(n):
                x = a + p * (i + .5)
                _baie(o, x, s * 20, 3.2, 1.45, 7.6, s, vit(), c)
                _baie(o, x, s * 13, 15.6, 1.2, 4.6, s, vit(), c)
                _baie(o, x, s * NEF, 24, 1.5, 8.2, s, vit(), c)
        # croisillon : pignon, rose, contreforts
        a, b = sorted((s * 6, s * 24))
        for x0, x1 in ((-7.4, -6.2), (6.2, 7.4)):
            o.boite(x0, x1, a, b, 0, EAVE, m, c)
        y0, y1 = sorted((s * 23, s * 24.2))
        o.boite(-7.4, 7.4, y0, y1, 0, EAVE + 1, m, c)
        ye = s * 24.2
        for y in (y0, y1):
            o.face([(-7.4, y, EAVE + 1), (7.4, y, EAVE + 1), (0, y, FAITE + 2.6)], None, m)
        poutre(o, (-7.4, ye, EAVE + 1), (0, ye, FAITE + 2.8), .45, c)
        poutre(o, (7.4, ye, EAVE + 1), (0, ye, FAITE + 2.8), .45, c)
        _rose(o, 0, ye, 23.8, 6.2, "y", s, M)
        _rose(o, 0, ye, 37.6, 1.7, "y", s, M)
        for i in range(9):
            _baie(o, -5.2 + 1.3 * i, ye, 12.4, .48, 4.6, s, vit(), c)
        o.face([(u, ye + s * .15, v) for u, v in ((-2.6, 0), (2.6, 0), (2.6, 5.5), (0, 8.6), (-2.6, 5.5))], None, B.BOIS)
        poutre(o, (-4.2, ye + s * .3, 5.5), (0, ye + s * .3, 11.8), .3, c)
        poutre(o, (4.2, ye + s * .3, 5.5), (0, ye + s * .3, 11.8), .3, c)
        for x in (-7.6, 7.6):
            o.boite(x - 1.1, x + 1.1, *sorted((s * 22.4, s * 25)), 0, EAVE + 2, c)
            _pinacle(o, x, s * 23.7, EAVE + 2, EAVE + 7, 1.0, c)
    # chevet
    for r, z0, z1, z2, r2 in ((20, 0, 12, 15.2, 13), (13, 12, 21.5, 24.3, 7)):
        o.anneau(44, 0, 0, r, z0, z1, -pi / 2, pi / 2, m, seg=40)
        o.anneau(44, 0, 0, r + .3, z1, z2, -pi / 2, pi / 2, M["nd_plomb"], ro1=r2, seg=40)
    o.anneau(44, 0, NEF - 1.1, NEF, 21.5, EAVE, -pi / 2, pi / 2, m, seg=40, dessus=c)
    for i in range(7):
        t = -pi / 2 + pi * (i + .5) / 7
        k, d = math.cos(t), math.sin(t)
        _pinacle(o, 44 + 20.6 * k, 20.6 * d, 0, 24, .95, c)
        q = [(44 + (20 - 12.8 * j / 6) * k, (20 - 12.8 * j / 6) * d, 20.6 + 9.8 * math.sin(pi / 2 * j / 6)) for j in range(7)]
        for u, v in zip(q, q[1:]):
            poutre(o, u, v, .42, c)
        for r, z, w, h in ((20.05, 3.4, .06, 7.4), (NEF + .06, 24, .15, 8.2)):
            t2 = t + (pi / 14 if r > 10 else 0)
            f = [(44 + r * math.cos(t2 + g), r * math.sin(t2 + g), zz) for g, zz in ((-w, z), (w, z), (w, z + h * .72), (0, z + h), (-w, z + h * .72))]
            o.face(f, None, vit())
    # chemin de ronde et balustrade, au pied du grand toit
    for s in (-1, 1):
        for a, b in ((-51, -7.4), (7.4, 44)):
            o.boite(a, b, *sorted((s * 6.2, s * CHEM)), EAVE - .5, EAVE, c)
            o.boite(a, b, *sorted((s * (CHEM - .3), s * CHEM)), EAVE + 1.0, EAVE + 1.18, c)
            for i in range(int((b - a) / .6)):
                x = a + .3 + .6 * i
                o.boite(x - .1, x + .1, *sorted((s * (CHEM - .26), s * (CHEM - .04))), EAVE, EAVE + 1.0, c)
    return o.fin()


def _versants(o, m, ep=0):
    """Grand toit en croix : nef, choeur, transept, croupe du chevet."""
    e = NEF + .1
    z0, z1 = EAVE + .05, FAITE
    for s in (-1, 1):
        for a, b in ((-51, 0), (0, 44)):
            f = [(a, s * e, z0), (b, s * e, z0), (b, 0, z1), (a, 0, z1)]
            o.face(f if s < 0 else f[::-1], None, m)
        for x in (-1, 1):
            y0, y1 = sorted((0, s * 23))
            f = [(x * e, y0, z0), (x * e, y1, z0), (0, y1, z1), (0, y0, z1)]
            o.face(f, None, m)
    o.anneau(44, 0, 0, e, z0, z1, -pi / 2, pi / 2, m, ro1=.05, seg=14)


def toit(B):
    matieres(B)
    m = B.mats["nd_plomb"]
    o = B.mailles("toit_nd")
    _versants(o, m)
    o.boite(-51, 46, -.3, .3, FAITE - .1, FAITE + .35, m)               # crête
    for i in range(80):
        x = -50.5 + 1.2 * i
        if abs(x) > 4:
            o.boite(x - .1, x + .1, -.08, .08, FAITE + .3, FAITE + 1.0, m)
    o.boite(-.3, .3, -23, 23, FAITE - .1, FAITE + .3, m)
    for i in range(33):                                                  # joints des feuilles de plomb
        x = -50 + 2.9 * i
        for s in (-1, 1):
            if abs(x) > 7.5 and x < 44:
                poutre(o, (x, s * NEF, EAVE + .1), (x, 0, FAITE + .05), .07, m)
    for i in range(7):
        for s in (-1, 1):
            for t in (-1, 1):
                y = s * (8.5 + 2.4 * i)
                poutre(o, (t * NEF, y, EAVE + .1), (0, y, FAITE + .05), .07, m)
    return o.fin()


def foret(B, m=None, manque=0.0, graine=3, pas=2.2):
    """Charpente de chêne : fermes en triangle. manque = part de fermes tombées (après l'incendie)."""
    matieres(B)
    m = m or B.mats["nd_brule"]
    r = random.Random(graine)
    o = B.mailles("foret")

    def ferme(P):
        """P(u, z) : point de la ferme, u en largeur."""
        if r.random() < manque:
            return
        k = 1 if not manque else r.uniform(.35, 1)
        for s in (-1, 1):
            poutre(o, P(s * 6.6, EAVE + .2), P(s * 6.6 * (1 - k), EAVE + .2 + 9.4 * k), .17, m)
        poutre(o, P(-6.6, EAVE + .4), P(6.6, EAVE + .4), .19, m)
        if k > .5:
            poutre(o, P(-3.6, EAVE + 4.8), P(3.6, EAVE + 4.8), .14, m)
        if k > .8:
            poutre(o, P(0, EAVE + .4), P(0, FAITE - .5), .16, m)
            for s in (-1, 1):
                poutre(o, P(s * 3.4, EAVE + .4), P(s * .3, EAVE + 7.6), .11, m)
    for i in range(int(43 / pas)):
        ferme(lambda u, z, x=-50 + pas * i: (x, u, z))
    for i in range(int(37 / pas)):
        ferme(lambda u, z, x=8 + pas * i: (x, u, z))
    for s in (-1, 1):
        for i in range(int(15 / pas)):
            ferme(lambda u, z, y=s * (8 + pas * i): (u, y, z))
    return o.fin()


def voutes(B):
    """Dos des voûtes, vu quand le toit a disparu. La croisée est crevée."""
    matieres(B)
    m, noir = B.matiere("nd_extrados", (.20, .17, .14), .95), B.mats["nd_noir"]
    o = B.mailles("voutes")
    n = 10
    for x0, x1 in ((-51, -7), (7, 45)):
        k = round((x1 - x0) / 5.5)
        p = (x1 - x0) / k
        for i in range(k):
            for j in range(n):
                f = []
                for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    y = -6.2 + 12.4 * (j + b) / n
                    f.append((x0 + p * (i + a), y, 29.6 + 2.6 * math.cos(y / 6.2 * pi / 2)))
                o.face(f, None, m)
            o.boite(x0 + p * i - .3, x0 + p * i + .3, -6.2, 6.2, 29.4, 32.5, m)
    for s in (-1, 1):
        o.boite(-6.2, 6.2, *sorted((s * 6.5, s * 23)), 29.5, 32, m)
    o.boite(-6.3, 6.3, -6.6, 6.6, 6, 6.2, noir)
    return o.fin()


def _octo(r, z, k=0):
    return [(r * math.cos(pi / 8 + pi / 4 * i + k), r * math.sin(pi / 8 + pi / 4 * i + k), z) for i in range(8)]


def fleche(B, m=None):
    """Flèche de Viollet-le-Duc, schématique : [base à jour, aiguille]. L'aiguille a son origine au point de cassure."""
    matieres(B)
    m = m or B.mats["nd_plomb"]
    res = []
    o = B.mailles("fleche_base")
    o.anneau(0, 0, 0, 5.0, 38.5, 44.5, 0, 2 * pi, m, ro1=3.9, seg=8)
    for r0, r1, z0, z1 in ((3.7, 3.3, 44.5, 51.5), (2.9, 2.5, 52.5, 60.5)):
        a, b = _octo(r0, z0), _octo(r1, z1)
        for i in range(8):
            j = (i + 1) % 8
            poutre(o, a[i], b[i], .27, m)
            poutre(o, b[i], b[j], .24, m)
            poutre(o, a[i], a[j], .22, m)
            mid = tuple((p + q) / 2 for p, q in zip(b[i], b[j]))
            bas = [tuple(entre(p, q, .62) for p, q in zip(a[k], b[k])) for k in (i, j)]
            poutre(o, bas[0], mid, .15, m)                              # arcs brisés
            poutre(o, bas[1], mid, .15, m)
            h = 1.9 if r0 > 3 else 1.6
            som = (mid[0], mid[1], z1 + h)
            poutre(o, b[i], som, .15, m)                                # gâbles
            poutre(o, b[j], som, .15, m)
            _pinacle(o, b[i][0] * 1.12, b[i][1] * 1.12, z0 + 2, z1 + 1.2, .2, m)
        o.anneau(0, 0, 0, r0 * .5, z0, z1, 0, 2 * pi, B.mats["nd_noir"], seg=8)
        o.anneau(0, 0, 0, r1 + .15, z1, z1 + .3, 0, 2 * pi, m, seg=8)
        o.anneau(0, 0, 0, r1, z1 + .3, z1 + 1.2, 0, 2 * pi, m, ro1=r1 * .8, seg=8)
    res.append(o.fin())
    o = B.mailles("aiguille", (0, 0, CASSE))
    z0, z1, r0, r1 = CASSE, 86.0, 1.95, .17
    o.anneau(0, 0, 0, r0, z0, z1, pi / 8, pi / 8 + 2 * pi, m, ro1=r1, seg=8)
    for z in (66, 71, 76):                                               # bagues
        r = entre(r0, r1, (z - z0) / (z1 - z0))
        o.anneau(0, 0, 0, r + .16, z, z + .28, 0, 2 * pi, m, seg=16)
    for k in range(19):                                                  # crochets
        z = z0 + .8 + 1.28 * k
        r = entre(r0, r1, (z - z0) / (z1 - z0))
        for x, y, zz in _octo(r, z):
            q = 1 + .30 / max(r, .3)
            poutre(o, (x, y, zz), (x * q, y * q, zz + .34), .075, m)
    # croix, boules et volutes
    or_ = B.LAITON
    o.anneau(0, 0, 0, .14, 86, 94.4, 0, 2 * pi, m, ro1=.07, seg=10)
    for z, r in ((86.2, .46), (88.0, .3), (94.45, .16)):
        for i in range(8):
            t0, t1 = -pi / 2 + pi * i / 8, -pi / 2 + pi * (i + 1) / 8
            o.anneau(0, 0, 0, r * math.cos(t0) + 1e-3, z + r * math.sin(t0), z + r * math.sin(t1), 0, 2 * pi, or_, ro1=r * math.cos(t1) + 1e-3, seg=16)
    for s in (-1, 1):
        poutre(o, (0, 0, 91.2), (s * 1.7, 0, 91.2), .085, or_)
        for h in (-1, 1):
            q = [(s * (.15 + 1.1 * math.sin(t * .75)), 0, 91.2 + h * (.12 + 1.1 * (1 - math.cos(t * .75)))) for t in [i * .3 for i in range(6)]]
            for u, v in zip(q, q[1:]):
                poutre(o, u, v, .05, or_)
        o.anneau(s * 1.75, 0, 0, .16, 91.06, 91.34, 0, 2 * pi, or_, seg=10)
    o.anneau(0, 0, 0, .05, 94.4, COQ_Z + .05, 0, 2 * pi, or_, seg=10)
    res.append(o.fin())
    return res


def apotres(B):
    """Seize statues de cuivre au pied de la flèche (pions verts), dans les noues du toit."""
    matieres(B)
    res = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for k in range(4):
                d = 2.5 + 1.15 * k
                res.append(B.pion(sx * d, sy * d, FAITE - (d - .1) * 10 / 7.1 + .1, B.mats["nd_statue"], 3.2))
    return res


# --------------------------------------------------------------------------- le coq
CORPS = [(-.235, .505, .028, .035), (-.20, .50, .075, .062), (-.14, .47, .118, .095), (-.06, .435, .140, .118), (.02, .435, .142, .120), (.085, .475, .128, .108),
         (.128, .545, .104, .086), (.150, .62, .080, .066), (.165, .69, .064, .053), (.178, .745, .058, .047), (.196, .785, .055, .045), (.226, .80, .034, .032), (.245, .80, .010, .012)]


def coq(B, m, ouvert=False, bosses=0.0, graine=1):
    """Coq-girouette de 90 cm, bec vers +x, pattes à l'origine. ouvert : demi-coque côté -y enlevée, tranche rouge. bosses : déformation (m)."""
    r = random.Random(graine)
    o = B.mailles("coq")
    n = 26
    jit = {}

    def P(i, a, k=1.0):
        x, z, rz, ry = CORPS[i]
        i0, i1 = max(0, i - 1), min(len(CORPS) - 1, i + 1)
        dx, dz = CORPS[i1][0] - CORPS[i0][0], CORPS[i1][1] - CORPS[i0][1]
        lo = math.hypot(dx, dz)
        nx, nz = -dz / lo, dx / lo
        b = 0
        if bosses:
            c = (i, round(a * n / (2 * pi)) % n)
            b = jit.setdefault(c, r.uniform(-1.6, .4) * bosses)
        u, v = (rz * k + b) * math.sin(a), (ry * k + b) * math.cos(a)
        return (x + nx * u, v, z + nz * u)
    a0, a1 = (-pi / 2, pi / 2) if ouvert else (0, 2 * pi)
    k = n // 2 if ouvert else n
    for i in range(len(CORPS) - 1):
        for j in range(k):
            a, b = a0 + (a1 - a0) * j / k, a0 + (a1 - a0) * (j + 1) / k
            o.face([P(i, a), P(i, b), P(i + 1, b), P(i + 1, a)], None, m)
            if ouvert:
                o.face([P(i, a, .86), P(i, b, .86), P(i + 1, b, .86), P(i + 1, a, .86)], None, B.obj.get("dedans_coq") or m)
        if ouvert:
            for a in (a0, a1):
                o.face([P(i, a, .84), P(i, a, 1.02), P(i + 1, a, 1.02), P(i + 1, a, .84)], None, B.ROUGE)

    def plaque(pts, y0, y1, ep=.012, mm=None):
        """Plume ou crête : polygone (x, z) épais, penché de y0 (premier point) à y1 (dernier)."""
        q = len(pts)
        yy = [entre(y0, y1, min(i, q - i) / (q / 2)) for i in range(q)]
        d = [r.uniform(-1, 1) * bosses * 1.3 for _ in pts]
        A = [(x + e, y - ep, z + e) for (x, z), y, e in zip(pts, yy, d)]
        C = [(x + e, y + ep, z + e) for (x, z), y, e in zip(pts, yy, d)]
        o.face(A, None, mm or m)
        o.face(C[::-1], None, mm or m)
        for i in range(q):
            j = (i + 1) % q
            o.face([A[i], C[i], C[j], A[j]], None, mm or m)
    # queue : grandes faucilles recourbées
    for i, (h, l, y) in enumerate(((.44, .20, -.05), (.42, .27, .05), (.36, .31, -.03), (.30, .335, .03), (.22, .345, -.015), (.13, .335, .015))):
        base = (-.17, .50)
        ha, ba = [], []
        for q in range(9):
            t = q / 8
            x = base[0] - l * math.sin(t * 1.9) * (.55 + .5 * t)
            z = base[1] + h * math.sin(min(1, t * 1.25) * pi / 2) - .24 * max(0, t - .55) ** 1.2 * (1 + i * .1)
            w = .034 * math.sin(pi * min(1, .15 + t * .95)) + .004
            ha.append((x - w * .5, z + w))
            ba.append((x + w * .5, z - w))
        plaque(ha + ba[::-1], y * .4, y * 1.6, .009)
    # crête, barbillons, bec
    plaque([(.135, .815), (.13, .87), (.155, .85), (.165, .90), (.187, .865), (.205, .905), (.217, .86), (.238, .875), (.235, .82), (.20, .82)], 0, 0, .012, B.obj.get("crete_coq") or m)
    plaque([(.215, .775), (.235, .77), (.24, .72), (.222, .69), (.205, .72)], 0, 0, .014, B.obj.get("crete_coq") or m)
    plaque([(.238, .815), (.292, .795), (.24, .785)], 0, 0, .014)
    # ailes et oeil
    for s in (-1, 1):
        if ouvert and s < 0:
            continue
        for i in range(5):
            x, z = .07 - .035 * i, .53 - .035 * i
            q = [(x, z), (x - .02, z + .035), (x - .16, z + .03), (x - .235 + .01 * i, z - .005), (x - .16, z - .025), (x - .02, z - .03)]
            plaque(q, s * (.112 - .004 * i), s * (.150 - .004 * i), .008)
        o.anneau(.203, s * .043, 0, .011, .787, .805, 0, 2 * pi, B.NOIR, seg=10)
    # cuisses et pattes
    for s in (-1, 1):
        o.anneau(-.03, s * .05, 0, .028, .19, .34, 0, 2 * pi, m, ro1=.055, seg=10)
        o.anneau(-.03, s * .05, 0, .014, .02, .19, 0, 2 * pi, m, seg=8)
        for a in (-.5, 0, .5, pi):
            poutre(o, (-.03, s * .05, .018), (-.03 + .085 * math.cos(a), s * .05 + .085 * math.sin(a), .010), .011, m)
    o.boite(-.13, .08, -.075, .075, -.03, .008, m)
    ob = o.fin()
    if not bosses:
        for p in ob.data.polygons:
            p.use_smooth = len(p.vertices) == 4 and p.index < (len(CORPS) - 1) * k * (2 if ouvert else 1)
        _souder(ob)
    return ob


def _souder(ob):
    """Soude les sommets confondus, pour un corps vraiment lisse."""
    import bmesh
    b = bmesh.new()
    b.from_mesh(ob.data)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=.0004)
    b.to_mesh(ob.data)
    b.free()


# --------------------------------------------------------------------------- la ville
def cite(B):
    """Parvis, île de la Cité, deux bras de Seine et quais bordés d'immeubles schématiques."""
    matieres(B)
    rnd = random.Random(1859)
    pave, rue = B.matiere("nd_pave", (.30, .27, .23), .9), B.matiere("nd_rue", (.10, .10, .11), .9)
    o = B.mailles("ile")
    o.boite(-330, 78, -46, 150, -9, 0, B.QUAI, pave)
    o.anneau(78, 52, 0, 98, -9, 0, -pi / 2, pi / 2, B.QUAI, dessus=pave, seg=40)
    o.boite(-900, 900, -86, -46, -9, -7, B.QUAI, B.EAU)
    o.boite(-900, 900, 150, 235, -9, -7, B.QUAI, B.EAU)
    o.boite(176, 900, -46, 150, -9, -7, B.QUAI, B.EAU)
    o.boite(-900, -330, -46, 150, -9, -7, B.QUAI, B.EAU)
    o.boite(-900, 900, -900, -86, -9, 0, B.QUAI, rue)
    o.boite(-900, 900, 235, 900, -9, 0, B.QUAI, rue)
    for x0, x1, y in ((-330, 78, -46.4), (-900, 900, -86), (-900, 900, 235)):
        o.boite(x0, x1, y - .3, y + .3, 0, 1.0, B.PIERRE)
    o.boite(-168, -152, -87, -45, -2, .3, B.PIERRE)
    res = [o.fin(), B.socle(-900, 900, -900, 900, -9)]
    im = immeuble(B, 24, 14)
    im.hide_render = True

    def rang(y, x0, x1, rot, sauf=lambda x: False):
        x = x0
        while x < x1:
            if not sauf(x):
                res.append(copie(B, im, (x, y, 0), rot, rnd.uniform(.82, 1.02)))
            x += 24.4
    for k in range(9):                                                   # rive gauche
        rang(-104 - 62 * k, -560, 560, pi)
        rang(-120 - 62 * k, -560, 560, 0)
    for k in range(7):                                                   # rive droite
        rang(262 + 62 * k, -560, 560, 0)
        rang(292 + 62 * k, -560, 560, pi)
    for y in (66, 112):
        rang(y, -120, 110, 0)
        rang(y + 30, -120, 110, pi)
    for y in (10, 70, 120):
        rang(y, -320, -170, 0)
        rang(y + 28, -320, -170, pi)
    ar = arbre(B, 9)
    ar.hide_render = True
    for i in range(18):
        res.append(copie(B, ar, (-46 + 8 * i, -40, 0), rnd.uniform(0, 6), rnd.uniform(.8, 1.1)))
    for i in range(6):
        res.append(copie(B, ar, (92 + 9 * i, rnd.uniform(-15, 25), 0), rnd.uniform(0, 6), rnd.uniform(.9, 1.2)))
    return res
