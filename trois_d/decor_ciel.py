"""Décor de plein ciel réutilisable (vidéos 3D) : monoplan des années 1910, parachute, campagne vue d'en haut, nuages.
Chaque fonction prend la base B (voir base.py). Volumes à la bonne taille, détails schématiques."""
import math
import random

from .base import pi
from .decor_eiffel import poutre
from .decor_paris import arbre, copie


def monoplan(B):
    """Monoplan des années 1910 : environ 7,6 m de long, 8 m d'envergure, nez vers +x, siège à l'origine.
    Renvoie (avion, hélice) ; l'hélice est accrochée à l'avion et tourne avec rotation_euler.x."""
    toile = B.matiere("toile_ciel", (.74, .66, .50), .8)
    nerv = B.matiere("nervure", (.42, .33, .21), .8)
    clair = B.mats.get("bois_clair") or B.matiere("bois_clair", (.50, .27, .11), .7)
    o = B.mailles("monoplan")
    # fuselage : caisse en frêne, entoilée devant, treillis nu derrière
    avant, arriere = 1.75, -5.3

    def coin(x):
        t = max(0, (.1 - x) / (.1 - arriere))
        return .38 * (1 - t) + .05 * t, -.55 + .42 * t, .32 - .14 * t
    xs = [avant, 1.0, .1, -.8, -1.7, -2.6, -3.5, -4.4, arriere]
    for a, b in zip(xs, xs[1:]):
        (wa, ba, ha), (wb, bb, hb) = coin(a), coin(b)
        A = [(a, -wa, ba), (a, wa, ba), (a, wa, ha), (a, -wa, ha)]
        C = [(b, -wb, bb), (b, wb, bb), (b, wb, hb), (b, -wb, hb)]
        for i in range(4):
            j = (i + 1) % 4
            poutre(o, A[i], C[i], .035, clair)
            poutre(o, C[i], C[j], .025, clair)
            if a <= -.8:
                poutre(o, A[i], C[j], .010, B.NOIR)
                poutre(o, A[j], C[i], .010, B.NOIR)
            elif i != 2 or a > .1:
                o.face([A[i], C[i], C[j], A[j]], None, toile)
    # ailes bombées, bouts arrondis, nervures
    profil = [(1.55, .10), (1.35, .24), (.9, .31), (.3, .27), (-.3, .13)]
    for s in (-1, 1):
        ys = [(.40, 1), (2.8, 1), (3.5, .93), (3.85, .78), (4.0, .5)]
        for (y0, k0), (y1, k1) in zip(ys, ys[1:]):
            def P(x, z, y, k):
                return (.65 + (x - .65) * k, s * y, z + .035 * y)
            for (xa, za), (xb, zb) in zip(profil, profil[1:]):
                f = [P(xa, za, y0, k0), P(xb, zb, y0, k0), P(xb, zb, y1, k1), P(xa, za, y1, k1)]
                o.face(f if s > 0 else f[::-1], None, toile)
        for i in range(9):
            y = .45 + .37 * i
            for (xa, za), (xb, zb) in zip(profil, profil[1:]):
                poutre(o, (xa, s * y, za + .035 * y + .005), (xb, s * y, zb + .035 * y + .005), .018, nerv)
        for y in (1.6, 3.0):
            for x in (1.2, .1):
                poutre(o, (.75, 0, 1.25), (x, s * y, .28 + .035 * y), .010, B.NOIR)
                poutre(o, (.9, 0, -1.25), (x, s * y, .10 + .035 * y), .010, B.NOIR)
    # cabane, train, roues à rayons
    for x in (.45, 1.05):
        for s in (-1, 1):
            poutre(o, (x, s * .36, .3), (.75, 0, 1.28), .03, clair)
    for s in (-1, 1):
        for x in (1.05, 1.65):
            poutre(o, (x, s * .55, -1.3), (x, s * .55, .1), .035, clair)
        poutre(o, (.9, s * .75, -1.45), (1.65, s * .55, -.4), .03, B.ACIER)
        cx, cy, cz, r = .9, s * .78, -1.45, .33
        n = 22
        for i in range(n):
            a, b = 2 * pi * i / n, 2 * pi * (i + 1) / n
            poutre(o, (cx + r * math.cos(a), cy, cz + r * math.sin(a)), (cx + r * math.cos(b), cy, cz + r * math.sin(b)), .045, B.NOIR)
            if i % 2 == 0:
                poutre(o, (cx, cy, cz), (cx + r * math.cos(a), cy, cz + r * math.sin(a)), .009, B.ACIER)
    poutre(o, (.9, -.8, -1.45), (.9, .8, -1.45), .03, B.ACIER)
    for z in (-1.3, -.95):
        poutre(o, (1.35, -.55, z), (1.35, .55, z), .035, clair)
    # empennage et gouvernail
    o.boite(-5.0, -4.0, -1.35, 1.35, -.24, -.19, toile)
    for y in (-1.3, -.65, 0, .65, 1.3):
        o.boite(-5.0, -4.0, y - .02, y + .02, -.25, -.18, nerv)
    o.boite(-5.95, -5.3, -.025, .025, -.45, .62, toile)
    o.boite(-5.34, -5.26, -.04, .04, -.5, .66, clair)
    poutre(o, (-4.1, 0, -.15), (-4.3, 0, -.85), .03, clair)
    # moteur rotatif en étoile
    o.tube([(1.75, 1), (2.05, 1)], .22, m=B.LAITON, z=-.1, seg=16)
    for i in range(7):
        a = 2 * pi * i / 7 + .2
        poutre(o, (1.9, .15 * math.cos(a), -.1 + .15 * math.sin(a)), (1.9, .48 * math.cos(a), -.1 + .48 * math.sin(a)), .085, B.ACIER)
    # siège
    o.boite(-.75, -.68, -.28, .28, -.2, .55, B.BOIS)
    corps = o.fin()
    o = B.mailles("helice_mono")
    o.boite(0, .06, -.11, .11, -1.15, 1.15, clair)
    o.boite(-.05, .1, -.13, .13, -.13, .13, B.LAITON)
    h = o.fin()
    h.parent, h.location = corps, (2.12, 0, -.1)
    return corps, h


def parachute(B, rayon=5.5, cordes=7.5, bande=None):
    """Voile ronde ouverte vers le bas, 11 m de diamètre. Origine : l'attache, en bas des cordes. Se déplie avec scale (x, y)."""
    toile = B.matiere("voile", (.80, .77, .70), .75)
    m2 = bande or B.matiere("voile2", (.58, .54, .47), .75)
    o = B.mailles("parachute")
    n, k = 24, 7

    def P(i, j):
        t = pi / 2 * (1 - j / k)                   # j = 0 : sommet
        a = 2 * pi * i / n
        r = rayon * math.cos(t) * (1 + (.045 if i % 2 else 0) * j / k)
        return (r * math.cos(a), r * math.sin(a), cordes + 3.6 * math.sin(t) - .25 * (i % 2) * (j == k))
    for i in range(n):
        for j in range(k):
            f = [P(i, j), P(i, j + 1), P(i + 1, j + 1), P(i + 1, j)]
            o.face(f, None, B.ROUGE if j == k - 1 else m2 if (i // 2) % 2 else toile)
    for i in range(0, n, 2):
        poutre(o, P(i, k), (0, 0, .15), .022, B.IVOIRE)
    return o.fin()


def nuages(B, places, graine=3):
    """Paquets de coton : places = [(x, y, z, taille), …]."""
    m = B.matiere("nuage", (.80, .80, .84), 1)
    rnd = random.Random(graine)
    res = []
    for x, y, z, t in places:
        o = B.mailles("nuage", (x, y, z))
        for _ in range(9):
            r = t * rnd.uniform(.28, .55)
            cx, cy, cz = x + rnd.uniform(-1, 1) * t, y + rnd.uniform(-.5, .5) * t, z + rnd.uniform(-.05, .28) * t
            for i in range(9):
                t0, t1 = -pi / 2 + pi * i / 9, -pi / 2 + pi * (i + 1) / 9
                a = .55 if t0 < 0 else .85
                b = .55 if t1 < 0 or i == 3 else .85
                o.anneau(cx, cy, 0, r * math.cos(t0) + 1e-3, cz + a * r * math.sin(t0), cz + b * r * math.sin(t1), 0, 2 * pi, m,
                         ro1=r * math.cos(t1) + 1e-3, seg=22)
        res.append(o.fin(lisser=True))
    return res


def campagne(B, x0=-430, x1=430, y0=-330, y1=330, libre=lambda x, y: False, foret=lambda x, y: False, graine=1913):
    """Champs, haies, fermes, bois : plateau de maquette, tranche de terre rouge. Sol à z = 0."""
    rnd = random.Random(graine)
    tons = [B.matiere(f"champ{i}", c, .95) for i, c in enumerate(((.16, .22, .07), (.42, .32, .11), (.10, .17, .06), (.30, .26, .10), (.22, .15, .08)))]
    chemin = B.matiere("chemin", (.45, .38, .27), .95)
    o = B.mailles("campagne")
    o.boite(x0, x1, y0, y1, -9, -.06, B.ROUGE, chemin)
    res, haies = [], []
    x = x0
    while x < x1 - 1:
        w = min(rnd.uniform(42, 78), x1 - x)
        if x1 - x - w < 25:
            w = x1 - x
        y = y0
        while y < y1 - 1:
            h = min(rnd.uniform(34, 70), y1 - y)
            if y1 - y - h < 20:
                h = y1 - y
            m = rnd.choice(tons)
            a, b, c, d = x + 1.4, x + w - 1.4, y + 1.4, y + h - 1.4
            o.face([(a, c, 0), (b, c, 0), (b, d, 0), (a, d, 0)], None, m)
            if m in (tons[1], tons[3], tons[4]):       # sillons
                for k in range(int((d - c) / 3.2)):
                    yy = c + 1.6 + 3.2 * k
                    o.face([(a, yy - .35, .02), (b, yy - .35, .02), (b, yy + .35, .02), (a, yy + .35, .02)], None, tons[4] if m != tons[4] else tons[3])
            haies += [(a + 5.5 * k, d + 1.4) for k in range(int(w / 5.5))] if rnd.random() < .5 else []
            y += h
        x += w
    res.append(o.fin())
    ar = arbre(B, 9)
    ar.hide_render = True
    for x, y in haies:
        if not libre(x, y):
            res.append(copie(B, ar, (x, y, 0), rnd.uniform(0, 6), rnd.uniform(.35, .85)))
    x = x0 + 4
    while x < x1 - 4:
        y = y0 + 4
        while y < y1 - 4:
            if foret(x, y) and not libre(x, y):
                res.append(copie(B, ar, (x + rnd.uniform(-2, 2), y + rnd.uniform(-2, 2), 0), rnd.uniform(0, 6), rnd.uniform(.95, 1.45)))
            y += 6.5
        x += 6.5
    res.append(B.socle(x0, x1, y0, y1, -9))
    return res


def village(B, x, y, graine=7, n=16):
    """Bourg schématique : maisons à toit d'ardoise autour d'un clocher."""
    rnd = random.Random(graine)
    o = B.mailles("village")
    for i in range(n):
        a, r = 2 * pi * i / n * 2.4, 16 + 2.6 * i
        B.maison(o, x + r * math.cos(a), y + r * math.sin(a), rnd.uniform(8, 13), rnd.uniform(6, 8), rnd.uniform(4, 6), 3.5)
    o.boite(x - 9, x + 9, y - 4, y + 4, 0, 9, B.PIERRE)
    o.boite(x - 14, x - 9, y - 2.6, y + 2.6, 0, 17, B.PIERRE)
    for a, b in (((x - 14, y - 2.6), (x - 9, y - 2.6)), ((x - 9, y - 2.6), (x - 9, y + 2.6)), ((x - 9, y + 2.6), (x - 14, y + 2.6)), ((x - 14, y + 2.6), (x - 14, y - 2.6))):
        o.face([(*a, 17), (*b, 17), (x - 11.5, y, 28)], None, B.TOIT)
    o.face([(x - 9, y - 4.4, 9), (x + 9, y - 4.4, 9), (x + 9, y, 14), (x - 9, y, 14)], None, B.TOIT)
    o.face([(x + 9, y + 4.4, 9), (x - 9, y + 4.4, 9), (x - 9, y, 14), (x + 9, y, 14)], None, B.TOIT)
    o.face([(x + 9, y - 4, 9), (x + 9, y + 4, 9), (x + 9, y, 14)], None, B.PIERRE)
    return o.fin()
