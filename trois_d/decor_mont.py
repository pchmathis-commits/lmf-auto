"""Le Mont-Saint-Michel vers 1835, réutilisable (vidéos 3D) : rocher, bourg, remparts, abbaye, grève et mer.
Grandes dimensions réelles (église à 78 m, îlot de 960 m de tour), détails schématiques. La flèche actuelle date de 1897 :
elle est ajoutée avec fleche=True. Prend la base B (voir base.py). Centre de l'îlot à l'origine, sable à z = 0, sud vers -y."""
import math
import random

from .base import lisse, pi
from .decor_eiffel import poutre
from .decor_paris import copie

CEL = (-27.0, -21.0, -24.0, -19.6, 58.0, 61.2)      # le cachot ouvert dans le mur sud : x0, x1, y0, y1, z0, z1


def hauteur(r, a):
    """Altitude du rocher à la distance r du centre, dans la direction a (radians)."""
    bord = 138 + 9 * math.sin(2 * a + .6) + 6 * math.sin(5 * a)
    nord = max(0, math.sin(a))
    if r <= 34:
        return 52.0
    t = min(1, (r - 34) / (bord - 34))
    pente = (1 - t) ** (1.05 + .75 * nord)
    creux = 1 + .07 * math.sin(7 * a + r * .05) + .05 * math.sin(13 * a - r * .11)
    return max(-1.0, 53 * pente * (creux if t > .08 else 1) - 1.0)


def _toit(o, x0, x1, y0, y1, z, h, m, axe="x"):
    if axe == "x":
        ym = (y0 + y1) / 2
        o.face([(x0, y0, z), (x1, y0, z), (x1, ym, z + h), (x0, ym, z + h)], None, m)
        o.face([(x1, y1, z), (x0, y1, z), (x0, ym, z + h), (x1, ym, z + h)], None, m)
        return [((x0, y0), (x0, y1), (x0, ym)), ((x1, y0), (x1, y1), (x1, ym))]
    xm = (x0 + x1) / 2
    o.face([(x0, y1, z), (x0, y0, z), (xm, y0, z + h), (xm, y1, z + h)], None, m)
    o.face([(x1, y0, z), (x1, y1, z), (xm, y1, z + h), (xm, y0, z + h)], None, m)
    return [((x0, y0), (x1, y0), (xm, y0)), ((x0, y1), (x1, y1), (xm, y1))]


def _bati(o, x0, x1, y0, y1, z0, z1, h, mur, toit, axe="x"):
    """Corps de bâtiment à toit à deux pentes, pignons compris."""
    o.boite(x0, x1, y0, y1, z0, z1, mur)
    e = .5
    for (a, b, c) in _toit(o, x0 - (e if axe == "y" else 0), x1 + (e if axe == "y" else 0), y0 - (e if axe == "x" else 0), y1 + (e if axe == "x" else 0), z1, h, toit, axe):
        o.face([(*a, z1), (*b, z1), (*c, z1 + h)], None, mur)


def _baie(o, x, y, z, w, h, sens, vitre, mur, axe="y"):
    """Fenêtre haute à arc brisé simplifié, en légère saillie. sens = -1 ou 1 selon la face."""
    a, b = sorted((0, sens * .12))
    pts = [(-w, 0), (w, 0), (w, h * .72), (0, h), (-w, h * .72)]
    if axe == "y":
        f = [(x + u, y + sens * .12, z + v) for u, v in pts]
        o.face(f if sens < 0 else f[::-1], None, vitre)
        for u in (-w - .18, w + .02):
            o.boite(x + u, x + u + .16, y + min(a, b * 1.6), y + max(b, a * 1.6), z, z + h * .74, mur)
    else:
        f = [(x + sens * .12, y + u, z + v) for u, v in pts]
        o.face(f if sens > 0 else f[::-1], None, vitre)


def _pinacle(o, x, y, z0, z1, r, m):
    o.boite(x - r, x + r, y - r, y + r, z0, z1, m)
    o.anneau(x, y, 0, r * 1.25, z1, z1 + 3.4 * r, 0, 2 * pi, m, ro1=.02, seg=4)


def abbaye(B, fleche=False):
    """Église, Merveille, logis : renvoie un seul objet. Le mur sud est percé du cachot CEL."""
    mur = B.matiere("granit_mont", (.50, .43, .33), .9, (1.9, .75))
    clair = B.matiere("granit_clair", (.60, .52, .40), .85)
    vitre = B.matiere("vitrail", (.03, .035, .06), .2)
    lum = B.matiere("fenetre_mont", (1, .50, .17), lueur=3.2)
    toit = B.TOIT
    rnd = random.Random(966)
    o = B.mailles("abbaye")
    z0, S = 34, 76.0
    # soubassements : le mur sud est monté autour du cachot
    cx0, cx1, cy0, cy1, cz0, cz1 = CEL
    o.boite(-44, 42, cy1, 24, z0, S, mur, B.DALLE)
    for a, b, c, d in ((-44, cx0, z0, S), (cx1, 42, z0, S), (cx0, cx1, z0, cz0), (cx0, cx1, cz1, S)):
        o.boite(a, b, cy0, cy1, c, d, mur, B.DALLE)
    for x in (-43, -36, -13, -6, 1):
        o.boite(x - 1, x + 1, cy0 - 1.8, cy0, z0, S - 4, clair)
        o.boite(x - 1, x + 1, cy0 - .9, cy0, S - 4, S + .6, clair)
    for x, z in ((-39.5, 64), (-32, 64), (-9.5, 64), (-2.5, 64), (-39.5, 54), (-9.5, 54), (-32, 70), (-16, 70), (-2.5, 70)):
        _baie(o, x, cy0, z, .55, 2.0, -1, lum if rnd.random() < .5 else vitre, clair)
    for x in range(-44, 42, 2):
        o.boite(x, x + 1.1, cy0 - .3, cy0 + .4, S, S + 1.1, clair)
    # logis abbatiaux au sud-est, en gradins
    for x0, x1, y0, h, t in ((6, 17, -36, 70, 6), (17, 30, -39, 66, 7), (30, 42, -35, 72, 6)):
        _bati(o, x0, x1, y0, -23, 26, h, t, mur, toit, "y")
        for x in (x0 + 2.2, (x0 + x1) / 2, x1 - 2.2):
            for z in range(44, int(h) - 3, 6):
                _baie(o, x, y0, z, .6, 2.6, -1, lum if rnd.random() < .45 else vitre, clair)
        for x in (x0, x1):
            o.boite(x - .8, x + .8, y0 - 1.2, y0, 26, h - 5, clair)
    # la Merveille, au nord
    _bati(o, -6, 44, 22, 38, 26, 92, 8, mur, toit)
    for i in range(9):
        x = -5 + 6 * i
        o.boite(x - .9, x + .9, 38, 40.6, 26, 80, clair)
        if i < 8:
            for z, h in ((52, 5), (64, 7), (80, 6)):
                _baie(o, x + 3, 38, z, .9, h, 1, lum if rnd.random() < .4 else vitre, clair)
    # église : nef, bas-côtés, transept, choeur gothique
    _bati(o, -40, 12, -6.5, 6.5, S, 97, 7, clair, toit)
    for s in (-1, 1):
        a, b = sorted((s * 6.5, s * 11.5))
        o.boite(-40, 12, a, b, S, 86, clair)
        f = [(-40, s * 12, 86), (12, s * 12, 86), (12, s * 6.5, 89.5), (-40, s * 6.5, 89.5)]
        o.face(f if s < 0 else f[::-1], None, toit)
        for i in range(7):
            x = -36.5 + 7 * i
            _baie(o, x, s * 6.5, 90.5, 1.0, 4.6, s, lum if rnd.random() < .5 else vitre, clair)
            _baie(o, x, s * 11.5, 78.5, 1.0, 5.0, s, lum if rnd.random() < .5 else vitre, clair)
            o.boite(x + 3, x + 4, min(s * 11.5, s * 12.7), max(s * 11.5, s * 12.7), S, 85, clair)
    _bati(o, 10, 20, -17, 17, S, 97, 7, clair, toit, "y")
    for s in (-1, 1):
        _baie(o, 15, s * 17, 83, 2.0, 10, s, lum, clair)
    _baie(o, -40, 0, 84, 1.8, 9, -1, lum, clair, "x")
    o.boite(20, 36, -6, 6, S, 101, clair)
    _toit(o, 20, 36, -6.4, 6.4, 101, 7, toit)
    o.anneau(36, 0, 0, 6, S, 101, -pi / 2, pi / 2, clair, seg=20)
    o.anneau(36, 0, 0, 6.4, 101, 108, -pi / 2, pi / 2, toit, ro1=.05, seg=20)
    o.anneau(33, 0, 0, 12, S, 86, -pi / 2, pi / 2, clair, dessus=toit, seg=24)
    o.boite(20, 33, -12, 12, S, 86, clair, toit)
    arcs = [(22 + 5 * i, s * 1.0, 0, s) for i in range(3) for s in (-1, 1)]
    for x, _, _, s in arcs:              # arcs-boutants et pinacles
        _pinacle(o, x, s * 13.4, S - 6, 96, .8, clair)
        poutre(o, (x, s * 13.2, 92), (x, s * 6, 98), .45, clair)
        poutre(o, (x, s * 13.2, 86), (x, s * 6, 92), .4, clair)
        _baie(o, x + 2.5, s * 6, 88.5, 1.1, 10, s, lum if rnd.random() < .6 else vitre, clair)
    for i in range(7):
        a = -pi / 2 + pi * (i + .5) / 7
        c, d = math.cos(a), math.sin(a)
        _pinacle(o, 34 + 14 * c, 14 * d, S - 8, 95, .8, clair)
        poutre(o, (34 + 13.8 * c, 13.8 * d, 91), (36 + 6 * c, 6 * d, 98), .42, clair)
        f = [(36 + 6.1 * math.cos(a + q), 6.1 * math.sin(a + q), z) for q, z in ((-.13, 88), (.13, 88), (.13, 96), (0, 99), (-.13, 96))]
        o.face(f, None, lum if i % 2 else vitre)
    # clocher de la croisée : tour trapue (avant 1897)
    o.boite(9.5, 20.5, -5.5, 5.5, 97, 112, clair)
    for s in (-1, 1):
        for x in (12.3, 15, 17.7):
            _baie(o, x, s * 5.5, 105, .8, 5, s, vitre, clair)
        for y in (-2.7, 0, 2.7):
            _baie(o, 15 + s * 5.5, y, 105, .8, 5, s, vitre, clair, "x")
    o.boite(9, 21, -6, 6, 112, 112.8, clair)
    q = [(9.3, -5.7), (20.7, -5.7), (20.7, 5.7), (9.3, 5.7)]
    for i in range(4):
        a, b = q[i], q[(i + 1) % 4]
        o.face([(*a, 112.8), (*b, 112.8), (15, 0, 157 if fleche else 122)], None, toit)
    o.boite(14.92, 15.08, -.08, .08, 122, 126, B.LAITON)
    # cachot : dalle, voûte, tranches rouges, porte au fond, banc
    o.boite(cx0, cx1, cy1 - .05, cy1, cz0, cz1, B.PIERRE)
    e = .32
    for a, b, c, d in ((cx0 - e, cx1 + e, cz0 - e, cz0), (cx0 - e, cx1 + e, cz1, cz1 + e), (cx0 - e, cx0, cz0, cz1), (cx1, cx1 + e, cz0, cz1)):
        o.boite(a, b, cy0 - .06, cy0, c, d, B.ROUGE)
    o.boite(cx0 + .35, cx0 + 2.4, cy1 - 1.1, cy1 - .1, cz0, cz0 + .42, B.BOIS)
    o.boite(cx0 + .4, cx0 + 2.35, cy1 - 1.05, cy1 - .15, cz0 + .42, cz0 + .58, B.IVOIRE)
    o.boite(cx1 - 1.7, cx1 - .6, cy1 - .14, cy1 - .02, cz0, cz0 + 2.1, B.BOIS)
    for k in range(3):
        o.boite(cx1 - 1.75, cx1 - .55, cy1 - .19, cy1 - .13, cz0 + .3 + .7 * k, cz0 + .42 + .7 * k, B.NOIR)
    o.boite(cx0 + 2.75, cx0 + 3.65, cy1 - .12, cy1 - .03, cz0 + 1.5, cz0 + 2.5, B.MARINE)
    for k in range(4):
        x = cx0 + 2.85 + .23 * k
        o.boite(x, x + .06, cy1 - .22, cy1 - .16, cz0 + 1.45, cz0 + 2.55, B.ACIER)
    return o.fin()


def rocher(B):
    roc = [B.matiere(f"roc{i}", c, .95) for i, c in enumerate(((.24, .21, .18), (.30, .265, .22), (.19, .17, .155)))]
    vert = [B.matiere(f"lande{i}", c, .95) for i, c in enumerate(((.07, .12, .045), (.10, .15, .05)))]
    rnd = random.Random(708)
    o = B.mailles("rocher")
    na, rs = 96, [30, 40, 48, 56, 64, 72, 80, 88, 96, 104, 112, 120, 128, 136, 144, 152, 160]
    dec = [[rnd.uniform(-1.6, 1.6) for _ in range(na)] for _ in rs]

    def P(j, i):
        i %= na
        a, r = 2 * pi * i / na, rs[j]
        h = hauteur(r, a)
        return (r * math.cos(a), r * math.sin(a), h + (dec[j][i] if h > 3 and j else 0))
    for j in range(len(rs) - 1):
        for i in range(na):
            f = [P(j, i), P(j + 1, i), P(j + 1, i + 1), P(j, i + 1)]
            raide = max(p[2] for p in f) - min(p[2] for p in f)
            m = rnd.choice(vert) if raide < 7.5 and rnd.random() < .7 and f[0][2] > 4 else rnd.choice(roc)
            o.face(f[:3], None, m)
            o.face([f[0], f[2], f[3]], None, m)
    o.anneau(0, 0, 0, 32, 40, 52, 0, 2 * pi, roc[0], seg=40)
    return o.fin()


def bourg(B):
    """Maisons en gradins au sud et à l'est, remparts et tours."""
    rnd = random.Random(1256)
    lum = B.mats["fenetre_mont"]
    modeles = []
    for g in range(4):
        r = random.Random(g + 40)
        w, d, h = r.uniform(7, 10), r.uniform(6, 8), r.uniform(6, 9)
        o = B.mailles("maison_mont")
        _bati(o, -w / 2, w / 2, -d / 2, d / 2, -9, h, r.uniform(4, 5.5), B.BLANC if g % 2 else B.matiere("moellon", (.44, .38, .30), .9), B.TOIT, "x" if g % 3 else "y")
        o.boite(w * .28, w * .28 + 1, -.5, .5, h, h + 6.2, B.QUAI)
        for x in (-w * .28, w * .08):
            for z in (1.2, 4.0):
                o.boite(x - .5, x + .5, -d / 2 - .06, -d / 2, z, z + 1.5, lum if r.random() < .6 else B.MARINE)
        m = o.fin()
        m.hide_render = True
        modeles.append(m)
    res = []
    for r, n, a0, a1 in ((124, 30, -172, 18), (111, 25, -165, 12), (96, 20, -150, 5), (82, 13, -130, -8), (69, 7, -112, -40)):
        for i in range(n):
            a = math.radians(a0 + (a1 - a0) * (i + rnd.uniform(.25, .75)) / n)
            rr = r + rnd.uniform(-2.5, 2.5)
            res.append(copie(B, rnd.choice(modeles), (rr * math.cos(a), rr * math.sin(a), hauteur(rr, a) + 1.2), a + pi / 2 + rnd.uniform(-.25, .25), rnd.uniform(.9, 1.15)))
    mur = B.mats["granit_mont"]
    o = B.mailles("remparts")
    a0, a1 = math.radians(-178), math.radians(24)
    o.anneau(0, 0, 137, 140.5, -2, 11, a0, a1, mur, dessus=B.DALLE, seg=150)
    o.anneau(0, 0, 139.7, 140.7, 11, 12, a0, a1, mur, seg=150)
    for i in range(170):
        a = a0 + (a1 - a0) * i / 170
        o.anneau(0, 0, 139.7, 140.7, 12, 13, a, a + .012, mur, seg=300)
    for i, d in enumerate((-172, -146, -118, -92, -64, -36, -8, 18)):
        a = math.radians(d)
        x, y = 141 * math.cos(a), 141 * math.sin(a)
        o.anneau(x, y, 0, 6.4, -2, 14, 0, 2 * pi, mur, ro1=5.8, dessus=B.DALLE, seg=24)
        if i % 3 == 1:
            o.anneau(x, y, 0, 6.6, 14, 22, 0, 2 * pi, B.TOIT, ro1=.05, seg=24)
        else:
            for k in range(12):
                o.anneau(x, y, 5.0, 5.9, 14, 15.3, 2 * pi * k / 12, 2 * pi * k / 12 + .3, mur, seg=60)
    # porte du bourg, au sud
    o.boite(-6, 6, -143.5, -134, -1, 17, mur)
    _bati(o, -6.5, 6.5, -143, -135, 17, 18, 5, mur, B.TOIT)
    o.boite(-2.2, 2.2, -143.8, -143.4, 0, 5.5, B.NOIR)
    o.anneau(0, -143.6, 0, 2.2, 5.4, 5.5, 0, 2 * pi, B.NOIR, seg=16)
    res.append(o.fin())
    return res


def greve(B, cote=True):
    """Sable mouillé, filets d'eau, et la rive au sud (herbe) à y = -430. Renvoie (sol, mer) : la mer monte avec location.z."""
    sable = B.matiere("greve", (.30, .25, .185), .42)
    n, li = sable.node_tree.nodes, sable.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    g, w, bp = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeBump")
    w.inputs["Scale"].default_value, w.inputs["Detail"].default_value = .55, 5
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .5, .35
    li.new(g.outputs["Position"], w.inputs["Vector"])
    li.new(w.outputs[0], bp.inputs["Height"])
    li.new(bp.outputs[0], b.inputs["Normal"])
    herbe = B.matiere("herbu", (.10, .15, .05), .95)
    rnd = random.Random(12)
    o = B.mailles("greve")
    o.anneau(0, 0, 0, 1500, -8, 0, 0, 2 * pi, sable, seg=120)
    for i in range(26):                  # filets d'eau qui serpentent
        a, r = rnd.uniform(0, 2 * pi), rnd.uniform(170, 420)
        x, y, c, w = r * math.cos(a), r * math.sin(a), rnd.uniform(0, 2 * pi), rnd.uniform(1.5, 5)
        pts = []
        for _ in range(16):
            pts.append((x, y, c, w))
            c += rnd.uniform(-.35, .35)
            x, y = x + 13 * math.cos(c), y + 13 * math.sin(c)
        for (xa, ya, ca, wa), (xb, yb, cb, wb) in zip(pts, pts[1:]):
            if math.hypot(xa, ya) < 165:
                break
            p, q = (-math.sin(ca) * wa, math.cos(ca) * wa), (-math.sin(cb) * wb, math.cos(cb) * wb)
            o.face([(xa - p[0], ya - p[1], .03), (xb - q[0], yb - q[1], .03), (xb + q[0], yb + q[1], .03), (xa + p[0], ya + p[1], .03)], None, B.EAU)
    sol = [o.fin()]
    if cote:
        o = B.mailles("rive")
        o.boite(-900, 900, -1400, -430, -4, 2.2, B.QUAI, herbe)
        for i in range(500):             # touffes
            x, y = rnd.uniform(-60, 60), -430 - rnd.uniform(.3, 45)
            t = rnd.uniform(.3, .8)
            for k in range(3):
                dx, dy = rnd.uniform(-.25, .25), rnd.uniform(-.25, .25)
                o.face([(x + dx - .06, y + dy, 2.2), (x + dx + .06, y + dy, 2.2), (x + 2 * dx, y + 2 * dy, 2.2 + t)], None, herbe)
        sol.append(o.fin())
    o = B.mailles("mer")
    o.anneau(0, 0, 0, 1490, -1.2, 0, 0, 2 * pi, B.EAU, seg=120)
    return sol, o.fin()


def mont(B, fleche=False):
    """Tout l'îlot. Renvoie la liste des objets."""
    a = abbaye(B, fleche)
    return [rocher(B), a] + bourg(B)
