"""Tour Eiffel réutilisable (vidéos 3D) : grandes dimensions réelles, treillis schématique, sans éclairage de nuit.
tour(B) rend une liste de tranches (de bas en haut), pour la démonter ou la recopier ; sommet(B) = campanile et mât."""
import math

from .base import entre, pi

# hauteur : (demi-largeur extérieure, largeur d'un pilier)
PROFIL = [(0, 62.5, 25), (20, 51, 21.5), (40, 41.5, 18), (57, 34.5, 15.5), (80, 27, 13), (100, 21.8, 11.4), (116, 18.6, 10.3), (140, 14.8, 9.6),
          (165, 11.9, 9.2), (190, 9.7, 9.7), (215, 8.1, 8.1), (240, 6.8, 6.8), (270, 5.6, 5.6), (281, 5.2, 5.2)]
PLATEAU = 285.0                       # plancher de l'appartement
BORD = 8.2                            # demi-largeur du balcon
TRANCHES = (0, 57, 116, 165, 215, 285)


def demi(z):
    """(demi-largeur extérieure, largeur du pilier) à la hauteur z."""
    for (a, oa, wa), (b, ob, wb) in zip(PROFIL, PROFIL[1:]):
        if a <= z <= b:
            t = (z - a) / (b - a)
            return entre(oa, ob, t), entre(wa, wb, t)
    return PROFIL[-1][1:]


def fer(B):
    return B.mats.get("fer") or B.matiere("fer", (.30, .165, .085), .55)


def poutre(o, a, b, r, m):
    """Barre carrée de demi-épaisseur r entre deux points (bouts ouverts : ils sont cachés dans les noeuds)."""
    from mathutils import Vector      # ici et pas en tête : le script se lit aussi sans Blender
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    s = d.cross(Vector((0, 0, 1)) if abs(d.z) < .95 else Vector((1, 0, 0))).normalized() * r
    t = d.cross(s).normalized() * r
    c = [s + t, t - s, -s - t, s - t]
    for i in range(4):
        p, q = c[i], c[(i + 1) % 4]
        o.face([a + q, a + p, b + p, b + q], None, m)


def _pilier(o, sx, sy, z0, z1, m, fin):
    def coins(z):
        e, w = demi(z)
        i = max(0, e - w)
        return [(sx * e, sy * e, z), (sx * i, sy * e, z), (sx * i, sy * i, z), (sx * e, sy * i, z)]
    a, b = coins(z0), coins(z1)
    ep = entre(1.0, .30, min(1, z0 / 230)) * fin
    for i in range(4):
        j = (i + 1) % 4
        poutre(o, a[i], b[i], ep, m)
        poutre(o, b[i], b[j], ep * .6, m)
        poutre(o, a[i], b[j], ep * .5, m)
        poutre(o, a[j], b[i], ep * .5, m)
        # seconde maille, plus fine : le treillis reste lisible de près
        mi = [tuple((p + q) / 2 for p, q in zip(u, v)) for u, v in ((a[i], a[j]), (a[j], b[j]), (b[i], b[j]), (a[i], b[i]))]
        for k in range(4):
            poutre(o, mi[k], mi[(k + 1) % 4], ep * .27, m)


def tour(B, m=None, nom="tour"):
    m = m or fer(B)
    dalle = B.mats.get("dalle_fer") or B.matiere("dalle_fer", (.17, .10, .06), .8)
    vitre = B.mats.get("vitre_tour") or B.matiere("vitre_tour", (.85, .36, .10), .35, lueur=.55)
    res = []
    for bas, haut in zip(TRANCHES, TRANCHES[1:]):
        o = B.mailles(f"{nom}_{bas}")
        z = bas
        niveaux = [z]
        lim = min(haut, 281)
        while z < lim - .5:
            e, w = demi(z)
            z = min(lim, z + max(4.2, w * .62))
            if lim - z < 2.5:
                z = lim
            niveaux.append(z)
        for a, b in zip(niveaux, niveaux[1:]):
            if a >= 189:                # fût unique
                ea, eb = demi(a)[0], demi(b)[0]
                pa = [(ea, ea, a), (-ea, ea, a), (-ea, -ea, a), (ea, -ea, a)]
                pb = [(eb, eb, b), (-eb, eb, b), (-eb, -eb, b), (eb, -eb, b)]
                for i in range(4):
                    j = (i + 1) % 4
                    poutre(o, pa[i], pb[i], .42, m)
                    poutre(o, pb[i], pb[j], .24, m)
                    c, d = [tuple((p + q) / 2 for p, q in zip(u, v)) for u, v in ((pa[i], pa[j]), (pb[i], pb[j]))]
                    poutre(o, c, d, .3, m)
                    for u, v in ((pa[i], d), (c, pb[i]), (c, pb[j]), (pa[j], d)):
                        poutre(o, u, v, .15, m)
            else:
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        _pilier(o, sx, sy, a, b, m, 1)
        if bas == 0:
            for sx in (-1, 1):          # socles de pierre
                for sy in (-1, 1):
                    x0, x1 = sorted((sx * 36, sx * 64))
                    y0, y1 = sorted((sy * 36, sy * 64))
                    o.boite(x0, x1, y0, y1, 0, 2.2, B.PIERRE)
            for k in range(4):          # grandes arches décoratives
                rot = [lambda x, y, z: (x, -y, z), lambda x, y, z: (x, y, z), lambda x, y, z: (y, x, z), lambda x, y, z: (-y, x, z)][k]
                n = 26
                def p(i, r):
                    t = pi * i / n
                    zz = 9 + r * math.sin(t)
                    return rot(r * math.cos(t), demi(zz)[0], zz)
                for i in range(n):
                    poutre(o, p(i, 37), p(i + 1, 37), .55, m)
                    poutre(o, p(i, 40.5), p(i + 1, 40.5), .45, m)
                    poutre(o, p(i, 37), p(i + 1, 40.5), .22, m)
                    poutre(o, p(i, 40.5), p(i, 37), .22, m)
        for zz, e, h in ((57, 35.4, 5.5), (116, 20.6, 4.6)):
            if zz != haut:
                continue
            ei = e * .36
            for x0, x1, y0, y1 in ((-e, e, -e, -ei), (-e, e, ei, e), (-e, -ei, -ei, ei), (ei, e, -ei, ei)):
                o.boite(x0, x1, y0, y1, zz - .8, zz, dalle)
            for f in (lambda s, q, w: (s, q * e, w), lambda s, q, w: (q * e, s, w)):
                for q in (-1, 1):       # poutres sous le plancher, galerie, garde-corps
                    k = int(e / 1.6)
                    for a, b, r in ((-6.5, -6.5, .5), (-.4, -.4, .55), (h, h, .5), (1.2, 1.2, .12)):
                        poutre(o, f(-e, q, zz + a), f(e, q, zz + b), r, m)
                    for i in range(-k, k):
                        s0, s1 = i * e / k, (i + 1) * e / k
                        poutre(o, f(s0, q, zz - 6.5), f(s1, q, zz - .4), .16, m)
                        poutre(o, f(s1, q, zz - 6.5), f(s0, q, zz - .4), .16, m)
                        poutre(o, f(s0, q, zz), f(s0, q, zz + h), .17, m)
            q = e * .62
            for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a, b = (e * .16, q * .55) if sx else (q * .55, e * .16)
                o.boite(sx * q - a, sx * q + a, sy * q - b, sy * q + b, zz, zz + h * .85, m, dalle)
                o.boite(sx * q - a - .05, sx * q + a + .05, sy * q - b - .05, sy * q + b + .05, zz + 1.2, zz + h * .5, vitre)
        if haut == 285:                 # encorbellement, galerie vitrée du public, balcon privé
            for s in (-1, 1):
                for i in range(-3, 4):
                    t = i / 3
                    for f in (lambda u, v, w: (u, v, w), lambda u, v, w: (v, u, w)):
                        poutre(o, f(t * 5.4, s * 5.5, 271), f(t * 7.6, s * 7.6, 279.4), .16, m)
            o.boite(-7.9, 7.9, -7.9, 7.9, 279.4, 280.2, dalle)
            o.boite(-7.3, 7.3, -7.3, 7.3, 280.2, 283.9, vitre)
            for f in (lambda u, v, w: (u, v, w), lambda u, v, w: (v, u, w)):
                for s in (-1, 1):
                    for i in range(-6, 7):
                        poutre(o, f(i * 7.6 / 6, s * 7.45, 280.1), f(i * 7.6 / 6, s * 7.45, 284.2), .15, m)
                    poutre(o, f(-7.6, s * 7.45, 281.3), f(7.6, s * 7.45, 281.3), .11, m)
            o.boite(-BORD, BORD, -BORD, BORD, 283.9, PLATEAU, dalle)
            for bout, f in ((16, lambda u, v, w: (u, v, w)), (15, lambda u, v, w: (v, u, w))):
                for s in (-1, 1):       # garde-corps
                    for zz, r in ((286.12, .055), (285.6, .03), (285.12, .03)):
                        poutre(o, f(-BORD + .1, s * (BORD - .1), zz), f(BORD - .1, s * (BORD - .1), zz), r, m)
                    for i in range(-bout, bout + 1):
                        poutre(o, f(i * (BORD - .1) / 16, s * (BORD - .1), PLATEAU), f(i * (BORD - .1) / 16, s * (BORD - .1), 286.12), .028, m)
        res.append(o.fin())
    return res


def sommet(B, z=289.0, moderne=False, m=None):
    """Campanile : arcs, lanterne, puis mât (drapeau en 1889, antennes aujourd'hui : 330 m)."""
    m = m or fer(B)
    o = B.mailles("sommet")
    for sx in (-1, 1):
        for sy in (-1, 1):
            pts = [(sx * r, sy * r, h) for r, h in ((4.1, z - .3), (4.05, z + 3), (3.6, z + 6), (2.6, z + 8.6), (1.3, z + 10.2))]
            for a, b in zip(pts, pts[1:]):
                poutre(o, a, b, .2, m)
                poutre(o, [v * .84 for v in a[:2]] + [a[2] - .3], [v * .84 for v in b[:2]] + [b[2] - .3], .11, m)
                poutre(o, a, [v * .84 for v in b[:2]] + [b[2] - .3], .07, m)
    for r, h in ((4.0, z + 3.4), (2.9, z + 8)):
        for a, b in (((-r, -r), (r, -r)), ((r, -r), (r, r)), ((r, r), (-r, r)), ((-r, r), (-r, -r))):
            poutre(o, (*a, h), (*b, h), .1, m)
    o.anneau(0, 0, 0, 1.9, z + 10, z + 10.4, 0, 2 * pi, m, seg=20)
    o.anneau(0, 0, 0, 1.25, z + 10.4, z + 13, 0, 2 * pi, B.mats["vitre_tour"], seg=16)
    for i in range(8):
        a = 2 * pi * i / 8
        poutre(o, (1.32 * math.cos(a), 1.32 * math.sin(a), z + 10.4), (1.32 * math.cos(a), 1.32 * math.sin(a), z + 13), .07, m)
    o.anneau(0, 0, 0, 1.55, z + 13, z + 14.8, 0, 2 * pi, m, ro1=.35, seg=20)
    if moderne:
        o.anneau(0, 0, 0, .75, z + 14.6, z + 27, 0, 2 * pi, m, ro1=.6, seg=12)
        for k in range(5):
            for s in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                o.boite(s[0] * .9 - .35, s[0] * .9 + .35, s[1] * .9 - .35, s[1] * .9 + .35, z + 16 + 2.2 * k, z + 17.6 + 2.2 * k, B.BLANC)
        o.anneau(0, 0, 0, .35, z + 27, 330, 0, 2 * pi, B.BLANC, ro1=.12, seg=10)
    else:
        o.anneau(0, 0, 0, .16, z + 14.6, 312.3, 0, 2 * pi, m, ro1=.07, seg=8)
        for k, c in enumerate((B.MARINE, B.IVOIRE, B.ROUGE)):
            o.boite(.1 + 1.1 * k, 1.2 + 1.1 * k, -.04, .04, 309.6, 312.0, c)
    return o.fin()


def cabine(B, m=None):
    """Cabine du sommet vue de l'extérieur, sans intérieur (décors lointains)."""
    m = m or fer(B)
    o = B.mailles("cabine")
    o.boite(-6, 6, -4.4, 4.6, PLATEAU, 288.7, m)
    o.boite(-6.05, 6.05, -4.45, 4.65, 286, 287.6, B.mats["vitre_tour"])
    o.boite(-6.5, 6.5, -4.9, 5.1, 288.7, 289, m)
    for i in range(13):                 # montants des fenêtres
        for y in (-4.46, 4.66):
            o.boite(-6.04 + i, -5.92 + i, y - .06, y + .06, 285, 288.7, m)
    for i in range(10):
        for x in (-6.06, 6.06):
            o.boite(x - .06, x + .06, -4.4 + i, -4.28 + i, 285, 288.7, m)
    o.boite(-6.12, 6.12, -4.52, 4.72, 286.75, 286.85, m)
    return o.fin()
