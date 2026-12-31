"""Château-Gaillard vers 1204, réutilisable (vidéos 3D) : éperon de craie, châtelet, basse-cour, haute cour festonnée, donjon, Seine.
Plan d'ensemble et ordre des enceintes respectés, dimensions arrondies (200 m de long, donjon de 18 m), détails schématiques.
L'éperon suit l'axe x : le plateau des assiégeants est vers -x, la Seine vers +y. Sol des cours à z = 0."""
import math
import random

from .base import lisse, pi
from .decor_eiffel import poutre

T1 = (-33.0, 0.0, 5.5)                  # grosse tour du châtelet, face à l'attaque (x, y, rayon)
H1 = 17.0
FOSSE1, FOSSE2 = -11.0, -8.0            # fonds des fossés
PORTE = 9.0                             # mur d'entrée de la basse-cour
HC = (60.0, 2.0, 17.0, 15.0)            # haute cour : centre, demi-axes
DJ = (63.0, 5.0, 7.5)                   # donjon


def relief(x, y):
    larg = 36 + min(70, max(0, -50 - x) * 1.6)
    d = max(abs(y) - larg, x - 90, 0)
    z = -52 * lisse(d / 72) + (1.6 * math.sin(x * .21 + y * .13) * min(1, d / 12) if d > 0 else 0)
    if -50 < x < -38:
        z = min(z, FOSSE1)
    if -2 < x < 8:
        z = min(z, FOSSE2)
    e = math.hypot((x - HC[0]) / HC[2], (y - HC[1]) / HC[3])
    if 1.12 < e < 1.45:
        z = min(z, -5.5)
    return z


def terrain(B):
    herbe, craie = B.matiere("herbe_g", (.13, .17, .06), .95), B.matiere("craie", (.60, .54, .43), .95)
    terre = B.matiere("terre_g", (.27, .22, .13), .95)
    o = B.mailles("eperon")
    p, x0, x1, y0, y1 = 2.0, -170, 150, -132, 150
    nx, ny = int((x1 - x0) / p), int((y1 - y0) / p)
    g = [[relief(x0 + p * i, y0 + p * j) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny):
            z = (g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1])
            a, b = x0 + p * i, y0 + p * j
            raide = max(z) - min(z)
            m = craie if raide > 1.15 else terre if (-37 < a < 78 and abs(b) < 26) or z[0] in (FOSSE1, FOSSE2, -5.5) else herbe
            o.face([(a, b, z[0]), (a + p, b, z[1]), (a + p, b + p, z[2]), (a, b + p, z[3])], None, m)
    for i in range(nx):                 # tranche rouge de la maquette, côté spectateur
        a = x0 + p * i
        o.face([(a, y0, -60), (a + p, y0, -60), (a + p, y0, g[i + 1][0]), (a, y0, g[i][0])], None, B.ROUGE)
    for j in range(ny):
        b = y0 + p * j
        o.face([(x0, b + p, -60), (x0, b, -60), (x0, b, g[0][j]), (x0, b + p, g[0][j + 1])], None, B.ROUGE)
    o.boite(x0, x1, 104, 300, -60, -49.5, B.EAU)
    o.boite(x0, x1, 300, 420, -60, -48, B.ROUGE, herbe)
    return [o.fin(), B.socle(x0, x1, y0, 420, -60)]


def pave(o, a, b, ep, z0, z1, m, dessus=None):
    """Mur droit d'épaisseur ep entre deux points du plan."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    lo = math.hypot(dx, dy)
    n = (-dy / lo * ep / 2, dx / lo * ep / 2)
    c = [(a[0] - n[0], a[1] - n[1]), (b[0] - n[0], b[1] - n[1]), (b[0] + n[0], b[1] + n[1]), (a[0] + n[0], a[1] + n[1])]
    for i in range(4):
        p, q = c[i], c[(i + 1) % 4]
        L = math.dist(p, q)
        o.face([(*p, z0), (*q, z0), (*q, z1), (*p, z1)], [(0, z0), (L, z0), (L, z1), (0, z1)], m)
    o.face([(*p, z1) for p in c], None, dessus or m)


def courtine(B, o, a, b, z0, z1, ep=2.6):
    pave(o, a, b, ep, z0, z1, B.PIERRE, B.DALLE)
    lo = math.dist(a, b)
    u = ((b[0] - a[0]) / lo, (b[1] - a[1]) / lo)
    n = (u[1], -u[0])                   # créneaux du côté droit de a → b : l'extérieur
    k = max(1, int(lo / 2.4))
    for i in range(k):
        s, t = lo * (i + .15) / k, lo * (i + .75) / k
        e = ep / 2 - .35
        p, q = [(a[0] + u[0] * w + n[0] * e, a[1] + u[1] * w + n[1] * e) for w in (s, t)]
        pave(o, p, q, .7, z1, z1 + 1.5, B.PIERRE)


def tour_ronde(B, o, x, y, r, z0, h, a0=0, a1=2 * pi, creneaux=True, plein=False):
    m = B.PIERRE
    ri = 0 if plein else r - 2.2
    o.anneau(x, y, ri, r + .9, z0, z0 + 4, a0, a1, m, ro1=r, coupe=B.ROUGE, seg=40)
    o.anneau(x, y, ri, r, z0 + 4, h, a0, a1, m, coupe=B.ROUGE, seg=40)
    o.anneau(x, y, 0, r - .1, h - .3, h + .05, a0, a1, B.DALLE, coupe=B.ROUGE, seg=40)
    if creneaux:
        n = round(r * 2.2)
        for i in range(n):
            a = a0 + (a1 - a0) * (i + .2) / n
            o.anneau(x, y, r - .7, r + .05, h, h + 1.5, a, a + (a1 - a0) * .6 / n, m, seg=60)
    for i in range(5):
        a = 2 * pi * i / 5 + .5
        if a0 <= a <= a1:
            o.anneau(x, y, r - .1, r + .04, h * .45, h * .45 + 1.7, a - .03, a + .03, B.NOIR, seg=200)


def morceaux(B, x, y, r, z0, h, niveaux=7, secteurs=9, graine=1204):
    """Tour en blocs qui peut s'écrouler : liste de (objet, repos, arrivée, rotation, retard)."""
    rnd = random.Random(graine)
    res = []
    for k in range(niveaux):
        za, zb = z0 + (h - z0) * k / niveaux, z0 + (h - z0) * (k + 1) / niveaux
        for s in range(secteurs):
            a, b = 2 * pi * (s + .5 * (k % 2)) / secteurs, 2 * pi * (s + 1 + .5 * (k % 2)) / secteurs
            c = (x + (r - 1.2) * math.cos((a + b) / 2), y + (r - 1.2) * math.sin((a + b) / 2), (za + zb) / 2)
            o = B.mailles("bloc_tour", c)
            f = lambda z: r + .9 * max(0, 1 - (z - z0) / 4)
            o.anneau(x, y, r - 2.4, f(za), za, zb, a, b, B.PIERRE, ro1=f(zb), coupe=B.ROUGE, seg=36)
            if k == niveaux - 1:
                o.anneau(x, y, 0, r - 2.3, zb - .4, zb, a, b, B.DALLE, coupe=B.ROUGE, seg=36)
                o.anneau(x, y, r - .7, r + .05, zb, zb + 1.5, a + .12, b - .12, B.PIERRE, seg=60)
            w = rnd.uniform(0, 1)
            fin = (x - 3 - 9 * w + rnd.uniform(-2, 2), y + rnd.uniform(-7, 7), z0 + .8 + (1 - w) * rnd.uniform(2, 7.0))
            res.append((o.fin(), c, fin, (rnd.uniform(-2, 2), rnd.uniform(-2.5, 1), rnd.uniform(-1, 1)), .30 * k / niveaux + rnd.uniform(0, .08)))
    return res


def ecroule(blocs, t):
    """t de 0 (debout) à 1 (tas de pierres)."""
    for ob, c, f, rot, ret in blocs:
        q = max(0, min(1, (t - ret) / .55))
        ob.location = (c[0] + (f[0] - c[0]) * q, c[1] + (f[1] - c[1]) * q, c[2] + (f[2] - c[2]) * q * q)
        ob.rotation_euler = [v * q for v in rot]
        ob.hide_render = False


def feston(i, n=20, k=1.0):
    a = 2 * pi * i / n + pi / n
    return HC[0] + HC[2] * k * math.cos(a), HC[1] + HC[3] * k * math.sin(a)


def chateau(B):
    """Rend un dict : fixe (murs), tour1 (blocs), muraille (blocs de la haute cour, face à l'attaque), pont (tablier du pont-levis)."""
    p = {}
    o = B.mailles("chatelet")
    A, C, D = T1[:2], (-9, -15), (-9, 15)
    M1, M2 = (-22, -7.0), (-22, 7.0)
    for a, b in ((D, M2), (M2, A), (A, M1), (M1, C)):
        courtine(B, o, a, b, -11, 11)
    for x, y in (C, D):
        tour_ronde(B, o, x, y, 4.4, -10, 14.5)
    for x, y in (M1, M2):
        tour_ronde(B, o, x, y, 3.2, -10, 13.5)
    g = B.mailles("gorge")               # mur du fond, à part : il gêne la vue sur le pont-levis
    courtine(B, g, C, D, -9, 10)
    p["chatelet"] = [o.fin(), g.fin()]
    p["tour1"] = morceaux(B, *T1, FOSSE1, H1)
    # basse-cour : front d'entrée à deux tours, longs côtés, chapelle contre le mur sud
    o = B.mailles("basse_cour")
    x = PORTE + 1.4
    for a, b in (((x, 22), (x, 2.4)), ((x, -2.4), (x, -22))):
        courtine(B, o, a, b, -9, 11.5, 2.8)
    pave(o, (x, 2.5), (x, -2.5), 2.8, 5.2, 11.5, B.PIERRE, B.DALLE)
    for i in range(2):
        pave(o, (x - 1.05, -2.0 + 2.2 * i), (x - 1.05, -.6 + 2.2 * i), .7, 11.5, 13, B.PIERRE)
    for s in (-1, 1):
        tour_ronde(B, o, x, s * 6.2, 3.3, -9, 14.5)
        tour_ronde(B, o, x, s * 22, 4.2, -10, 14.5)
        tour_ronde(B, o, 46, s * 27, 3.6, -8, 13)
        tour_ronde(B, o, 84, s * 16, 4.0, -8, 13)
    for a, b in (((46, 27), (x, 22)), ((84, 16), (46, 27)), ((84, -16), (84, 16)), ((x, -22), (46, -27)), ((46, -27), (84, -16))):
        courtine(B, o, a, b, -8, 10)
    o.boite(22, 36, -21.5, -14.5, 0, 9.5, B.PIERRE)
    for y0, y1, s in ((-22, -18, 1), (-18, -14, -1)):
        f = [(21.6, y0, 9.4 if s > 0 else 14), (36.4, y0, 9.4 if s > 0 else 14), (36.4, y1, 14 if s > 0 else 9.4), (21.6, y1, 14 if s > 0 else 9.4)]
        o.face(f, None, B.TOIT)
    for q in (22, 36):
        o.face([(q, -21.5, 9.5), (q, -14.5, 9.5), (q, -18, 13.9)], None, B.PIERRE)
    p["basse_cour"] = [o.fin()]
    # haute cour festonnée ; les festons face à l'attaque sont en blocs
    n, dev = 20, (8, 9, 10, 11)
    o = B.mailles("haute_cour")
    p["muraille"] = []
    rnd = random.Random(6)
    for i in range(n):
        a, b = feston(i - .5), feston(i + .5)
        c = feston(i)
        t = 2 * pi * i / n + pi / n
        nor = math.atan2(math.sin(t) / HC[3], math.cos(t) / HC[2])
        R = .54 * math.dist(a, b)
        if i not in dev:
            o.anneau(c[0], c[1], 0, R, -6.5, 12, nor - pi / 2, nor + pi / 2, B.PIERRE, dessus=B.DALLE, seg=28)
            pave(o, b, a, 2.2, -6.5, 12.05, B.PIERRE, B.DALLE)
            for d in (-.9, 0, .9):
                o.anneau(c[0], c[1], R - .7, R, 12, 13.4, nor + d - .24, nor + d + .24, B.PIERRE, seg=40)
        else:
            for k in range(6):
                z0, z1 = -6.5 + 18.5 * k / 6, -6.5 + 18.5 * (k + 1) / 6
                for moit in (-1, 1):
                    q = (c[0] + R * .4 * math.cos(nor) + moit * R * .45 * -math.sin(nor), c[1] + R * .4 * math.sin(nor) + moit * R * .45 * math.cos(nor), (z0 + z1) / 2)
                    w = B.mailles("bloc_mur", q)
                    w.anneau(c[0], c[1], 0, R, z0, z1, *sorted((nor, nor + moit * pi / 2)), B.PIERRE, dessus=B.DALLE, coupe=B.ROUGE, seg=28)
                    e = a if moit < 0 else b
                    pave(w, *((c, e) if moit < 0 else (e, c)), 2.2, z0, z1 + (.05 if k == 5 else 0), B.PIERRE, B.DALLE)
                    if k == 5:
                        w.anneau(c[0], c[1], R - .7, R, 12, 13.4, nor + moit * .75 - .3, nor + moit * .75 + .3, B.PIERRE, seg=40)
                    v = rnd.uniform(0, 1)
                    fin = (c[0] - 1 - 5 * v, c[1] + rnd.uniform(-2.5, 2.5), -5 + (1 - v) * rnd.uniform(1, 5) + .4 * k)
                    p["muraille"].append((w.fin(), q, fin, (rnd.uniform(-1.5, 1.5), rnd.uniform(-2, 1), rnd.uniform(-1, 1)), .25 * (5 - k) / 6 + rnd.uniform(0, .10)))
    p["haute_cour"] = [o.fin()]
    # donjon : tour ronde à éperon, contreforts en pyramide renversée
    o = B.mailles("donjon")
    x, y, r = DJ
    o.anneau(x, y, 0, r + 2, -1, 5, 0, 2 * pi, B.PIERRE, ro1=r, seg=48)
    o.anneau(x, y, 0, r, 5, 18, 0, 2 * pi, B.PIERRE, dessus=B.DALLE, seg=48)
    f = [(x - r * .75, y - r * .66), (x - r * 1.5, y), (x - r * .75, y + r * .66)]
    for a, b in ((f[1], f[0]), (f[2], f[1])):
        o.face([(*a, 0), (*b, 0), (*b, 18), (*a, 18)], [(0, 0), (7, 0), (7, 18), (0, 18)], B.PIERRE)
    o.face([(*q, 18) for q in f[::-1]], None, B.DALLE)
    for i in range(14):
        a = 2 * pi * i / 14
        if abs(a - pi) < .5:
            continue
        ca, sa = math.cos(a), math.sin(a)
        for s in (-1, 1):                # contrefort évasé vers le haut
            g = [(x + q * ca - s * .35 * sa, y + q * sa + s * .35 * ca, z) for q, z in ((r - .1, 9), (r + 1.3, 16.5), (r - .1, 16.5))]
            o.face(g, None, B.PIERRE)
        g = [(x + q * ca - s * .35 * sa, y + q * sa + s * .35 * ca, z) for q, z, s in ((r - .05, 9, -1), (r - .05, 9, 1), (r + 1.3, 16.5, 1), (r + 1.3, 16.5, -1))]
        o.face(g, None, B.PIERRE)
    o.anneau(x, y, r - .5, r + 1.35, 16.5, 18.2, 0, 2 * pi, B.PIERRE, dessus=B.DALLE, seg=48)
    for i in range(18):
        a = 2 * pi * i / 18
        o.anneau(x, y, r + .65, r + 1.35, 18.2, 19.8, a, a + .21, B.PIERRE, seg=90)
    for a, z in ((-1.9, 10), (-1.2, 10), (-2.5, 13), (-.6, 13)):
        o.anneau(x, y, r - .1, r + .04, z, z + 1.9, a - .045, a + .045, B.NOIR, seg=200)
    p["donjon"] = [o.fin()]
    # tablier du pont-levis, charnière à (PORTE, 0, 0), relevé = rotation y de +90°
    o = B.mailles("pont_levis")
    for i in range(12):
        o.boite(-11.4 + .95 * i, -10.53 + .95 * i, -2.1, 2.1, -.28, 0, B.mats["bois_clair"] if i % 2 else B.BOIS)
    for s in (-1, 1):
        o.boite(-11.4, 0, s * 1.8 - .14, s * 1.8 + .14, -.5, -.28, B.BOIS)
    p["pont"] = o.fin()
    p["pont"].location = (PORTE, 0, 0)
    return p


def camp(B, places):
    """Tentes rayées des assiégeants."""
    raye = B.matiere("raye", (.10, .16, .42), .8)
    o = B.mailles("camp")
    for i, (x, y, r) in enumerate(places):
        n = 12
        for k in range(n):
            a, b = 2 * pi * k / n, 2 * pi * (k + 1) / n
            m = (raye if i % 3 else B.ROUGE) if k % 2 else B.IVOIRE
            o.anneau(x, y, r - .05, r, 0, r * .9, a, b, m, seg=n)
            o.face([(x + r * 1.12 * math.cos(a), y + r * 1.12 * math.sin(a), r * .88), (x + r * 1.12 * math.cos(b), y + r * 1.12 * math.sin(b), r * .88), (x, y, r * 2.0)], None, m)
        poutre(o, (x, y, r * 1.9), (x, y, r * 2.5), .05, B.BOIS)
        o.boite(x, x + .9, y - .02, y + .02, r * 2.25, r * 2.5, B.LAITON)
    return o.fin()


def machine(B):
    """Grande machine à contrepoids tournée vers +x. Rend (bâti, bras) ; bras : origine au pivot (0, 0, 6.2), à tourner autour de y."""
    b, c = B.BOIS, B.mats["bois_clair"]
    o = B.mailles("bati")
    for s in (-1, 1):
        y = s * 1.5
        for x in (-3.4, 3.4):
            poutre(o, (x, y, .3), (0, y, 6.4), .2, c)
        poutre(o, (-5, y, .3), (5, y, .3), .24, b)
        poutre(o, (-1.8, y, 3), (1.8, y, 3), .15, b)
        poutre(o, (0, y, .3), (0, y, 6.2), .18, c)
    for x in (-4.6, -1.5, 1.5, 4.6):
        poutre(o, (x, -2, .3), (x, 2, .3), .2, b)
    poutre(o, (0, -1.9, 6.2), (0, 1.9, 6.2), .16, B.ACIER)
    bati = o.fin()
    o = B.mailles("bras")
    poutre(o, (-9.5, 0, 0), (2.6, 0, 0), .24, c)
    for x in (-8, -5, -2, 1):
        o.boite(x - .1, x + .1, -.28, .28, -.28, .28, B.ACIER)
    o.boite(1.7, 3.7, -1.05, 1.05, -2.6, -.4, b)
    for x in (1.7, 3.5):
        o.boite(x, x + .2, -1.1, 1.1, -2.65, -.35, B.ACIER)
    bras = o.fin()
    return bati, bras


def echelle(B, haut, larg=.8):
    """Échelle de bois, pied à l'origine, dressée le long de z."""
    o = B.mailles("echelle_siege")
    for s in (-1, 1):
        o.boite(s * larg / 2 - .06, s * larg / 2 + .06, -.06, .06, 0, haut, B.mats["bois_clair"])
    for i in range(int(haut / .45)):
        o.boite(-larg / 2, larg / 2, -.045, .045, .3 + .45 * i, .39 + .45 * i, B.BOIS)
    return o.fin()
