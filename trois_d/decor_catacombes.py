"""Paris souterrain : carrefour de galeries, mur d'ossements, labyrinthe vu du dessus, ville doublée, coupe rue + galerie + escalier, pavillon d'octroi.
Volumes schématiques. Voir scenes/catacombes.py."""
import math
import random

from . import decor_paris as P
from .base import pi

GZ, GH = -20.0, 3.0                      # sol de la galerie sous la rue, sa hauteur
SX, SR = 3.6, 1.75                       # axe et rayon de l'escalier
NM = 130                                 # marches


def matieres(B):
    if "calcaire" in B.mats:
        return B.mats
    B.matiere("calcaire", (.60, .50, .35), .92, (.85, .34))
    B.matiere("masse", (.50, .42, .31), .95)
    B.matiere("terre", (.24, .19, .14), .95)
    B.matiere("os", (.68, .57, .40), .75)
    B.matiere("os_bout", (.56, .45, .30), .8)
    B.matiere("email", (.015, .05, .20), .3)
    B.matiere("email_vert", (.02, .13, .07), .35)
    B.matiere("poussiere", (.40, .34, .25), 1)
    B.matiere("lampe_lum", (1, .60, .22), lueur=14)
    B.matiere("fen", (1, .54, .2), lueur=2.6)
    return B.mats


def mur_perce(o, x0, x1, y0, y1, h, arches, m, n=16):
    """Mur dans l'axe x percé d'arches [(centre, demi-largeur, naissance)]."""
    arches = sorted(arches)
    x = x0
    for c, d, z in arches:
        o.boite(x, c - d, y0, y1, 0, h, m)
        x = c + d
        pts = [(c - d * math.cos(pi * i / n), z + d * math.sin(pi * i / n)) for i in range(n + 1)]
        for (xa, za), (xb, zb) in zip(pts, pts[1:]):
            uv = [(xa, za), (xb, zb), (xb, h), (xa, h)]
            o.face([(xa, y0, za), (xb, y0, zb), (xb, y0, h), (xa, y0, h)], uv, m)
            o.face([(xb, y1, zb), (xa, y1, za), (xa, y1, h), (xb, y1, h)], uv, m)
            o.face([(xa, y1, za), (xb, y1, zb), (xb, y0, zb), (xa, y0, za)], None, m)
    o.boite(x, x1, y0, y1, 0, h, m)


# --------------------------------------------------------------------------- le carrefour
MY, HC, AX, AD = 3.2, 5.6, 1.5, .78       # mur du fond, hauteur de la salle, axe et demi-largeur des deux arches


def carrefour(B):
    M = matieres(B)
    r = random.Random(1774)
    o = B.mailles("carrefour")
    c = M["calcaire"]
    mur_perce(o, -4.2, 4.2, MY, MY + .9, HC, [(-AX, AD, 1.75), (AX, AD, 1.75)], c)
    for s in (-1, 1):                     # claveaux des arches
        for i in range(9):
            a, b = pi * i / 9 + .03, pi * (i + 1) / 9 - .03
            f = [(s * AX + q * math.cos(t), MY - .05, 1.75 + q * math.sin(t)) for q, t in ((AD, a), (AD + .32, a), (AD + .32, b), (AD, b))]
            o.face(f[::-1], None, M["masse"])
            for p, q in zip(f, f[1:] + f[:1]):
                o.face([p, q, (q[0], MY, q[2]), (p[0], MY, p[2])], None, M["masse"])
    for s in (-1, 1):
        a, b = sorted((s * 2.75, s * 4.2))
        o.boite(a, b, -16, MY, 0, HC, c)
        for dx in (-1, 1):                # galeries derrière les arches
            a, b = sorted((s * AX + dx * (AD + .05), s * AX + dx * (AD + .7)))
            o.boite(a, b, MY + .9, 26, 0, 3, c)
        o.boite(s * AX - 1.5, s * AX + 1.5, 26, 27, 0, 3, B.NOIR)
    o.boite(-4.2, 4.2, MY + .9, 27, 2.7, 3.2, M["masse"])
    o.boite(-4.2, 4.2, -16, 27, -.4, 0, M["terre"])
    o.boite(-4.2, 4.2, -16, MY + .9, HC, HC + .5, M["masse"])
    o.boite(-4.2, 4.2, -17, -16, 0, HC, B.NOIR)
    for y in (-3.4, -8.2, -13):           # piliers engagés et linteaux
        for s in (-1, 1):
            a, b = sorted((s * 2.3, s * 2.8))
            o.boite(a, b, y, y + .8, 0, HC, M["masse"])
        o.boite(-2.3, 2.3, y, y + .8, HC - .5, HC, M["masse"])
    for _ in range(60):                   # éboulis au pied des murs
        s, y, k = r.choice((-1, 1)), r.uniform(-9, 3), r.uniform(.05, .17)
        x = s * r.uniform(2.25, 2.75)
        o.boite(x - k, x + k, y - k, y + k * .8, 0, k * 1.4, M["masse"])
    res = [o.fin()]
    o = B.mailles("flaques")
    for x, y, a, b in ((.5, -.4, .8, .45), (-1.3, -2.3, .55, .8), (1.3, -4.2, .6, .9)):
        n = 26
        f = [(x + a * (1 + .18 * math.sin(3 * t + x)) * math.cos(t), y + b * (1 + .15 * math.sin(2 * t)) * math.sin(t), .006) for t in [2 * pi * i / n for i in range(n)]]
        o.face(f, None, B.EAU)
    res.append(o.fin())
    return res


def plaque(B, texte, l=1.9, h=.52, t=.27, gravee=False):
    """Plaque de rue, face vers -y, centrée à l'origine. gravee : pierre et lettres sombres ; sinon émail bleu."""
    import os
    import bpy
    M = matieres(B)
    o = B.mailles("plaque")
    o.boite(-l / 2, l / 2, -.05, .02, -h / 2, h / 2, M["os"] if gravee else M["email_vert"])
    e = .045
    o.boite(-l / 2 + e, l / 2 - e, -.06, -.05, -h / 2 + e, h / 2 - e, B.IVOIRE if gravee else M["email"])
    res = [o.fin()]
    lignes = texte.split("\n")
    for i, ligne in enumerate(lignes):
        cu = bpy.data.curves.new("texte", "FONT")
        cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = ligne, t, .006, "CENTER", "CENTER"
        cu.font = bpy.data.fonts.load(os.path.join(os.path.dirname(__file__), "..", "assets", "fonts", "Inter-900.ttf"))
        cu.materials.append(B.NOIR if gravee else B.IVOIRE)
        ob = bpy.data.objects.new("texte", cu)
        ob.rotation_euler = (pi / 2, 0, 0)
        ob.location = (0, -.065, ((len(lignes) - 1) / 2 - i) * t * 1.15)
        ob.parent = res[0]
        B.S.collection.objects.link(ob)
        res.append(ob)
    return res


# --------------------------------------------------------------------------- l'ossuaire
def crane(B):
    M = matieres(B)
    o = B.mailles("crane")
    def bosse(cx, cy, cz, a, b, c, m, n=7, k=14):
        for i in range(n):
            t0, t1 = -pi / 2 + pi * i / n, -pi / 2 + pi * (i + 1) / n
            for j in range(k):
                u, v = 2 * pi * j / k, 2 * pi * (j + 1) / k
                o.face([(cx + a * math.cos(t) * math.cos(w), cy + b * math.cos(t) * math.sin(w), cz + c * math.sin(t)) for t, w in ((t0, u), (t0, v), (t1, v), (t1, u))], None, m)
    bosse(0, 0, .12, .088, .11, .092, M["os"])
    bosse(0, -.045, .045, .058, .06, .058, M["os"])
    for s in (-1, 1):
        bosse(s * .035, -.090, .088, .025, .018, .024, B.NOIR, 5, 10)
    bosse(0, -.103, .050, .010, .008, .017, B.NOIR, 4, 8)
    for i in range(5):
        o.boite(-.032 + .013 * i, -.022 + .013 * i, -.108, -.095, .006, .024, M["os_bout"])
    return o.fin(lisser=True)


def ossuaire(B, l=3.4, h=3.0):
    """Mur d'ossements rangés (face à y = 0, vers -y), voûte et couloir vers -y."""
    M = matieres(B)
    r = random.Random(1786)
    modele = crane(B)
    modele.hide_render = True
    o = B.mailles("os")
    res = []
    rangs = {5, 11, 17, 23}
    z = 0
    for i in range(28):
        if i in rangs:
            for k in range(int(l / .185)):
                x = -l / 2 + .1 + .185 * k
                q = P.copie(B, modele, (x, -.02 + r.uniform(-.02, .02), z), r.uniform(-.2, .2), r.uniform(.92, 1.06))
                res.append(q)
            z += .185
            continue
        for k in range(int(l / .105)):
            x = -l / 2 + .06 + .105 * k + (.05 if i % 2 else 0)
            y, e = r.uniform(-.05, .03), r.uniform(.040, .052)
            n = 8
            f = [(x + e * math.cos(2 * pi * j / n), y, z + .05 + e * math.sin(2 * pi * j / n)) for j in range(n)]
            g = [(x + e * .7 * math.cos(2 * pi * j / n), y - .03, z + .05 + e * .7 * math.sin(2 * pi * j / n)) for j in range(n)]
            m = M["os"] if r.random() < .6 else M["os_bout"]
            o.face(g[::-1], None, m)
            for j in range(n):
                o.face([f[j], f[(j + 1) % n], g[(j + 1) % n], g[j]][::-1], None, m)
        z += .092
    o.boite(-l / 2, l / 2, .04, .5, 0, h + 1.2, M["terre"])
    c = M["calcaire"]
    for s in (-1, 1):
        a, b = sorted((s * l / 2, s * (l / 2 + .7)))
        o.boite(a, b, -13, .5, 0, h + 1.2, c)
        for y in (-2.6, -7.2):
            a, b = sorted((s * (l / 2 - .32), s * l / 2))
            o.boite(a, b, y, y + .7, 0, h + .3, M["masse"])
    n = 12                                # voûte
    for i in range(n):
        u, v = pi * i / n, pi * (i + 1) / n
        p = lambda t, y: (l / 2 * math.cos(t), y, h + .1 + .95 * math.sin(t))
        o.face([p(u, -13), p(v, -13), p(v, .5), p(u, .5)], [(u * 2, 0), (v * 2, 0), (v * 2, 13), (u * 2, 13)], c)
    o.boite(-l / 2 - .7, l / 2 + .7, -13, .5, -.4, 0, M["terre"])
    o.boite(-l / 2 - .7, l / 2 + .7, -13.5, -13, 0, h + 1.2, B.NOIR)
    res.append(o.fin())
    return res


# --------------------------------------------------------------------------- plans de rues
def _grille(n, pas, jeu, graine):
    r = random.Random(graine)
    return {(i, j): ((i - .5) * pas + r.uniform(-jeu, jeu), (j - .5) * pas + r.uniform(-jeu, jeu)) for i in range(-n, n + 2) for j in range(-n, n + 2)}


def _retrait(q, d):
    """Quadrilatère rétréci de d mètres sur chaque bord (sens direct)."""
    dr = []
    for a, b in zip(q, q[1:] + q[:1]):
        l = math.dist(a, b)
        nx, ny = -(b[1] - a[1]) / l, (b[0] - a[0]) / l
        dr.append((a[0] + nx * d, a[1] + ny * d, b[0] - a[0], b[1] - a[1]))
    res = []
    for (x1, y1, u1, v1), (x2, y2, u2, v2) in zip(dr[-1:] + dr[:-1], dr):
        k = ((x2 - x1) * v2 - (y2 - y1) * u2) / (u1 * v2 - v1 * u2)
        res.append((x1 + k * u1, y1 + k * v1))
    return res


def _prisme(o, q, z0, z1, m, dessus, q2=None):
    q2 = q2 or q
    for a, b, c, d in zip(q, q[1:] + q[:1], q2[1:] + q2[:1], q2):
        l = math.dist(a, b)
        o.face([(*a, z0), (*b, z0), (*c, z1), (*d, z1)], [(0, z0), (l, z0), (l, z1), (0, z1)], m)
    o.face([(*p, z1) for p in q2], None, dessus)


def labyrinthe(B, n=19, pas=10.5, h=2.7):
    """Galeries vues du dessus : le plafond est tranché, donc rouge. Carrefour au centre (.5, .5)."""
    M = matieres(B)
    g, r = _grille(n, pas, 2.9, 300), random.Random(301)
    o = B.mailles("labyrinthe")
    libre = lambda i, j: abs(i) > 1 or abs(j) > 1
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            q = [g[i, j], g[i + 1, j], g[i + 1, j + 1], g[i, j + 1]]
            _prisme(o, _retrait(q, 1.15), 0, h, M["calcaire"], B.ROUGE)
            if libre(i, j):               # culs-de-sac
                for k in (1, 2):
                    if r.random() < .17:
                        a, b = q[k], q[(k + 1) % 4]
                        t = r.uniform(.25, .7)
                        l = math.dist(a, b)
                        ux, uy = (b[0] - a[0]) / l, (b[1] - a[1]) / l
                        cx, cy = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                        f = [(cx + u * ux * 1.1 - v * uy * 1.3, cy + u * uy * 1.1 + v * ux * 1.3) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                        _prisme(o, f, 0, h - .02, M["calcaire"], B.ROUGE)
    R = (n + 1) * pas
    o.boite(-R, R, -R, R, -1, 0, M["terre"])
    return [o.fin()], g


def double(B, n=2, pas=17.0):
    """Le même plan deux fois : les galeries en bas, la ville au-dessus (objet à soulever)."""
    M = matieres(B)
    g, r = _grille(n, pas, 3.0, 1777), random.Random(1777)
    bas, haut = B.mailles("double_bas"), B.mailles("double_haut")
    mur = B.matiere("double_mur", (.56, .48, .37), .88)
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            q = [g[i, j], g[i + 1, j], g[i + 1, j + 1], g[i, j + 1]]
            _prisme(bas, _retrait(q, 1.5), 0, 3.2, M["calcaire"], B.ROUGE)
            e, h = _retrait(q, 2.5), r.uniform(8, 10.5)
            _prisme(haut, e, 0, h, mur, B.TOIT)
            _prisme(haut, _retrait(e, .15), h, h + 2.0, B.TOIT, B.TOIT, _retrait(e, 1.5))
            for a, b in zip(e, e[1:] + e[:1]):
                l = math.dist(a, b)
                ux, uy = (b[0] - a[0]) / l, (b[1] - a[1]) / l
                k = int(l / 1.5)
                for s in range(k):
                    for z in (.5, 3.0, 5.4):
                        if r.random() < (.5 if z < 1 else .3):
                            t = (s + .5) * l / k
                            x, y = a[0] + ux * t + uy * .04, a[1] + uy * t - ux * .04
                            w = .38
                            haut.face([(x - ux * w, y - uy * w, z), (x + ux * w, y + uy * w, z), (x + ux * w, y + uy * w, z + 1.3), (x - ux * w, y - uy * w, z + 1.3)], None, M["fen"])
    R = (n + .5) * pas + 1.5
    rue = B.matiere("rue_cat", (.17, .165, .165), .9)
    haut.boite(-R, R, -R, R, -2.0, 0, B.ROUGE, rue)
    bas.boite(-R, R, -R, R, -2.0, 0, B.ROUGE, M["terre"])
    return bas.fin(), haut.fin(), g


# --------------------------------------------------------------------------- la coupe : rue, 20 m de terre, galerie, escalier
def coupe(B):
    M = matieres(B)
    X0, X1, D, BAS = -13, 13, 13, GZ - 3.2
    o = B.mailles("coupe")
    c = M["calcaire"]
    def bloc(x0, x1, z0, z1):
        o.boite(x0, x1, 0, D, z0, z1, M["masse"])
        o.boite(x0, x1, -.04, 0, z0, z1, B.ROUGE)
    a, b = SX - SR, SX + SR
    bloc(X0, X1, BAS, GZ)
    bloc(X0, a, GZ + GH, 0)
    bloc(b, X1, GZ, 0)
    o.boite(X0, a, 2.2, D, GZ, GZ + GH, c)          # fond de la galerie
    o.boite(a, b, SR, D, GZ, 0, M["masse"])
    o.boite(X0, b, 0, 2.2, GZ - .02, GZ + .01, M["terre"])
    o.anneau(SX, 0, SR - .03, SR, GZ, 0, 0, pi, c, seg=48)
    for z, e in ((-2.2, .10), (-6.5, .07), (-12.3, .07)):         # limites des couches du sous-sol
        for x0, x1 in ((X0, a), (b, X1)):
            o.boite(x0, x1, -.07, -.04, z - e, z + e, B.NOIR)
    o.boite(X0, X1, -.2, 0, BAS - .25, BAS, B.LAITON)
    o.boite(X0, X1, -.2, D, BAS - 9, BAS - .25, B.SOCLE)
    o.anneau(SX, 0, 0, .17, GZ, .0, 0, 2 * pi, c, seg=14)        # noyau
    for i in range(NM):
        t = ANG(i)
        o.anneau(SX, 0, .15, SR - .02, GZ + 20 * i / NM - .06, GZ + 20 * (i + 1) / NM, t, t + .44, M["os"], seg=48)
    # la rue
    o.boite(X0, X1, .0, 5.4, 0, .02, B.matiere("rue_cat", (.17, .165, .165), .9))
    for x0, x1 in ((X0, a - .2), (b + .2, X1)):
        o.boite(x0, x1, -.02, 2.0, .02, .16, B.PIERRE)
    o.boite(X0, X1, 5.4, D, 0, .16, B.PIERRE)
    res = [o.fin()]
    im = P.immeuble(B, 26, 14)
    im.location = (0, 8.2, .1)
    res.append(im)
    ar = P.arbre(B, 8)
    ar.location = (-9.2, 6.6, .1)
    res += [ar, P.copie(B, ar, (9.4, 6.6, .1), 1, .9)]
    rb = reverbere(B)
    rb.location = (-4.3, 1.5, .15)
    res += [rb, P.copie(B, rb, (8.6, 1.5, .15))]
    return res


def ANG(i):
    """Angle de la marche i : on part face à la galerie et on tourne."""
    return pi + .40 * i


def reverbere(B):
    M = matieres(B)
    o = B.mailles("reverbere")
    o.anneau(0, 0, 0, .16, 0, .5, 0, 2 * pi, B.NOIR, ro1=.09, seg=12)
    o.anneau(0, 0, 0, .05, .5, 3.1, 0, 2 * pi, B.NOIR, seg=10)
    o.boite(-.35, .35, -.02, .02, 2.75, 2.8, B.NOIR)
    o.anneau(0, 0, 0, .12, 3.1, 3.55, 0, 2 * pi, M["lampe_lum"], ro1=.19, seg=6)
    o.anneau(0, 0, 0, .25, 3.55, 3.75, 0, 2 * pi, B.NOIR, ro1=.05, seg=6)
    return o.fin()


def lanterne(B):
    """Lanterne tenue à la main, anse à l'origine."""
    M = matieres(B)
    o = B.mailles("lanterne")
    o.anneau(0, 0, 0, .085, -.34, -.31, 0, 2 * pi, B.LAITON, seg=12)
    o.anneau(0, 0, 0, .05, -.31, -.12, 0, 2 * pi, M["lampe_lum"], seg=12)
    for i in range(4):
        a = pi / 4 + pi * i / 2
        x, y = .075 * math.cos(a), .075 * math.sin(a)
        o.boite(x - .008, x + .008, y - .008, y + .008, -.32, -.11, B.LAITON)
    o.anneau(0, 0, 0, .09, -.12, -.03, 0, 2 * pi, B.LAITON, ro1=.02, seg=12)
    ob = o.fin()
    ob.visible_shadow = False
    return ob


# --------------------------------------------------------------------------- la place d'Enfer
def place(B):
    """Pavillon d'octroi à arcades (façade vers -y, à y = 0), place pavée, immeubles, réverbères."""
    M = matieres(B)
    o = B.mailles("pavillon")
    cl, pv = B.matiere("pavillon", (.60, .53, .41), .85), B.matiere("pave_cat", (.25, .235, .22), .9, (.5, .3))
    bo = B.matiere("bossage", (.50, .44, .34), .88)
    L, H = 6.6, 9.4
    o.boite(-60, 60, -40, 60, -1, 0, pv)
    mur_perce(o, -L, L, 0, .8, H - 3.4, [(-4.1, 1.15, 3.0), (0, 1.15, 3.0), (4.1, 1.15, 3.0)], cl)
    o.boite(-L, L, 2.6, 12, 0, H - 3.4, cl)
    for s in (-1, 1):
        a, b = sorted((s * L, s * (L - .6)))
        o.boite(a, b, .8, 2.6, 0, H - 3.4, cl)
    o.boite(-L, L, 0, 12, H - 3.4, H, cl)
    o.boite(-L - .35, L + .35, -.35, 12.3, H - 3.5, H - 3.1, cl)
    o.boite(-L - .7, L + .7, -.7, 12.7, H, H + .5, cl)
    for i in range(23):                   # modillons et frise
        x = -L + .3 + .6 * i
        o.boite(x - .1, x + .1, -.55, 0, H - .35, H, bo)
    for i in range(7):
        x = -5.1 + 1.7 * i
        o.boite(x - .5, x + .5, -.03, 0, H - 2.5, H - 1.0, M["fen"] if i in (1, 4) else B.NOIR)
    _prisme(o, [(-L - .6, -.6), (L + .6, -.6), (L + .6, 12.6), (-L - .6, 12.6)], H + .5, H + 2.0, B.TOIT, B.TOIT, [(-3, 4), (3, 4), (3, 8), (-3, 8)])
    for x in (-5.9, -2.05, 2.05, 5.9):    # colonnes à bossages
        for k in range(9):
            z = .2 + k * .62
            if k % 2:
                o.boite(x - .48, x + .48, -.55, .05, z, z + .6, bo)
            else:
                o.anneau(x, -.25, 0, .36, z, z + .6, 0, 2 * pi, cl, seg=18)
        o.boite(x - .55, x + .55, -.62, .05, 0, .2, cl)
    o.boite(-.9, .9, 2.55, 2.62, 0, 3.4, B.NOIR)
    o.boite(-.75, .75, 2.5, 2.56, .0, 3.2, M["fen"])
    res = [o.fin()]
    im = P.immeuble(B, 24, 14)
    im.hide_render = True
    for x, y, t in ((-24, 20, 0), (24, 20, 0), (0, 30, 0), (-48, 14, .2), (48, 14, -.2), (-26, -2, pi / 2), (26, -2, -pi / 2)):
        res.append(P.copie(B, im, (x, y, 0), t))
    ar = P.arbre(B, 8)
    ar.hide_render = True
    for x, y in ((-11, 4), (11, 4), (-13, -5), (13, -5), (-15, 11), (15, 11)):
        res.append(P.copie(B, ar, (x, y, 0), x))
    rb = reverbere(B)
    rb.location = (-4.2, -3.4, 0)
    res += [rb, P.copie(B, rb, (4.6, -3.4, 0))]
    return res
