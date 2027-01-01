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


def biplan_v(B, demi=4.5):
    """Petit biplan de 1917-1919 à mâts en V : 2 x demi mètres d'envergure, environ 6 m de long, nez vers +x, train compris (roues à z = -1.45).
    Renvoie (avion, hélice) ; l'hélice est accrochée et tourne avec rotation_euler.x. Poste de pilotage en x = -1.15."""
    toile = B.matiere("toile_v", (.72, .65, .50), .75)
    nerv = B.matiere("nervure_v", (.50, .42, .29), .8)
    bois = B.mats.get("bois_clair") or B.matiere("bois_clair", (.50, .27, .11), .7)
    alu = B.matiere("capot", (.62, .63, .66), .28, metal=1)
    o = B.mailles("biplan_v")
    o.tube([(-4.35, .10), (-3.2, .36), (-2.0, .66), (-.9, .90), (0, 1), (.65, 1)], .52, m=toile, seg=22)
    o.tube([(.62, 1.05), (.70, 1.10), (1.2, 1.10), (1.40, .98), (1.50, .72), (1.50, .30)], .52, m=alu, seg=26)
    for x in (.64, .98):
        o.tube([(x, 1.115), (x + .03, 1.115)], .52, m=B.NOIR, seg=26)
    for x in (-3.2, -2.6, -2.0, -1.5):                       # couples visibles sous la toile
        r = .52 * (.36 + (x + 3.2) / 1.2 * .30 if x < -2 else .66 + (x + 2) / 1.1 * .24)
        o.tube([(x - .015, 1), (x + .015, 1)], r + .006, m=nerv, seg=22)
    o.anneau(-1.15, 0, .27, .36, .36, .50, 0, 2 * pi, B.BOIS, seg=22)
    o.anneau(-1.15, 0, 0, .28, .36, .42, 0, 2 * pi, B.NOIR, seg=22)
    o.boite(-.72, -.69, -.17, .17, .46, .72, B.matiere("parebrise", (.35, .45, .55), .1))

    def aile(xc, corde, env, z, diedre, y0):
        profil = [(.5, .02), (.38, .10), (.12, .13), (-.2, .09), (-.5, 0)]
        ys = [(y0, 1), (env * .78, 1), (env * .90, .96), (env * .97, .80), (env, .45)]

        def P(t, h, y, k, s):
            return (xc + .08 + (t - .08) * corde * k, s * y, z + h * corde * .8 * k + diedre * y)
        for s in (-1, 1):
            for (ya, ka), (yb, kb) in zip(ys, ys[1:]):
                for (ta, ha), (tb, hb) in zip(profil, profil[1:]):
                    f = [P(ta, ha, ya, ka, s), P(tb, hb, ya, ka, s), P(tb, hb, yb, kb, s), P(ta, ha, yb, kb, s)]
                    o.face(f if s > 0 else f[::-1], None, toile)
                f = [P(.5, 0, ya, ka, s), P(.5, 0, yb, kb, s), P(-.5, -.01, yb, kb, s), P(-.5, -.01, ya, ka, s)]
                o.face(f if s > 0 else f[::-1], None, toile)
            n = int((env * .9 - y0) / .36)
            for i in range(n + 1):
                y = y0 + .36 * i
                for (ta, ha), (tb, hb) in zip(profil, profil[1:]):
                    poutre(o, P(ta, ha + .012, y, 1, s), P(tb, hb + .012, y, 1, s), .016, nerv)
            for r0, r1, m, e in ((0, .15, B.MARINE, .012), (.15, .31, B.IVOIRE, .009), (.31, .46, B.ROUGE, .006)):   # cocardes
                y = env * .74
                zz = z + diedre * y
                k = 26
                for i in range(k):
                    a, b = 2 * pi * i / k, 2 * pi * (i + 1) / k
                    for h, d in ((.13 * corde * .8 + e + .02, 1), (-.02 - e, -1)):
                        q = lambda r, t: (xc + r * corde * .95 * math.cos(t), s * y + r * corde * .95 * math.sin(t), zz + h)
                        f = [q(r1, a), q(r1, b), q(r0, b), q(r0, a)] if r0 else [q(r1, a), q(r1, b), q(0, 0)]
                        o.face(f if d > 0 else f[::-1], None, m)
    aile(.15, 1.25, demi, 1.12, .012, 0)
    aile(.0, .80, demi * .93, -.34, .03, .42)
    for s in (-1, 1):                                        # mâts en V, cabane, haubans
        y = demi * .66
        for x in (-.35, .60):
            poutre(o, (0, s * y * .97, -.22), (x, s * y, 1.14), .055, bois)
            poutre(o, (x, s * .34, .40), (x * .8, s * .30, 1.14), .045, bois)
        for x in (-.3, .55):
            poutre(o, (x, s * .3, 1.12), (0, s * y * .97, -.24), .012, B.NOIR)
            poutre(o, (x, s * y, 1.14), (.1, s * .45, -.32), .012, B.NOIR)
        for x in (.15, .95):                                 # train
            poutre(o, (x, s * .36, -.36), (.62, s * .74, -1.12), .05, bois)
        cx, cy, cz, r, n = .62, s * .86, -1.12, .33, 24
        for i in range(n):
            a, b = 2 * pi * i / n, 2 * pi * (i + 1) / n
            p, q = (cx + r * math.cos(a), cy, cz + r * math.sin(a)), (cx + r * math.cos(b), cy, cz + r * math.sin(b))
            poutre(o, p, q, .085, B.NOIR)
            for d in (-.045, .045):
                f = [(cx, cy + d * 1.6, cz), (p[0], cy + d, p[2]), (q[0], cy + d, q[2])]
                o.face(f if d < 0 else f[::-1], None, toile)
    poutre(o, (.62, -.9, -1.12), (.62, .9, -1.12), .05, B.ACIER)
    plan = [(-3.35, .05), (-3.55, .75), (-3.95, 1.25), (-4.35, 1.38), (-4.62, 1.15), (-4.62, .05)]   # empennage
    for z, sens in ((.16, 1), (.11, -1)):
        f = [(x, y, z) for x, y in plan] + [(x, -y, z) for x, y in plan[::-1]]
        o.face(f[::-1] if sens > 0 else f, None, toile)
    poutre(o, (-4.02, -1.2, .14), (-4.02, 1.2, .14), .04, nerv)
    bord = [(-4.22, -.20, .78), (-4.45, -.26, .95), (-4.68, -.22, .92), (-4.90, -.08, .72)]                         # gouverne bleu, blanc, rouge
    for (xa, a0, a1), (xb, b0, b1), m in zip(bord, bord[1:], (B.MARINE, B.IVOIRE, B.ROUGE)):
        for y, sens in ((-.03, 1), (.03, -1)):
            f = [(xa, y, a0 + .1), (xa, y, a1 + .1), (xb, y, b1 + .1), (xb, y, b0 + .1)]
            o.face(f[::-1] if sens < 0 else f, None, m)
    poutre(o, (-3.7, 0, -.05), (-4.15, 0, -.55), .05, bois)
    corps = o.fin()
    o = B.mailles("helice_v")
    for s in (-1, 1):
        for z0, z1, w0, w1, m in ((.08, .45, .07, .13, bois), (.45, .95, .13, .12, bois), (.95, 1.2, .12, .05, B.LAITON)):
            for x, sens in ((0, 1), (.05, -1)):
                f = [(x, -w0, s * z0), (x, w0, s * z0), (x, w1, s * z1), (x, -w1, s * z1)]
                o.face(f if s * sens < 0 else f[::-1], None, m)
    o.tube([(-.06, 1), (.08, 1), (.16, .4)], .13, m=B.LAITON, seg=14)
    h = o.fin()
    h.parent, h.location = corps, (1.56, 0, 0)
    return corps, h
