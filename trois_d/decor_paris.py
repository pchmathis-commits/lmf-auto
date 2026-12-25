"""Décor de Paris réutilisable (vidéos 3D) : immeubles, Arc de triomphe, obélisque, arbres, foule, câbles, avions.
Chaque fonction prend la base B (voir base.py). Volumes à la bonne taille, détails schématiques."""
import math
import random

from .base import entre, pi

OB_H, OB_BAS, OB_HAUT, OB_PYR = 22.84, 1.21, .85, 1.94      # obélisque de la Concorde : hauteur totale, demi-côtés, pointe


def copie(B, ob, pos, rot=0, k=1):
    """Même maillage posé ailleurs : ne coûte presque rien au calcul."""
    import bpy
    n = bpy.data.objects.new(ob.name, ob.data)
    n.location, n.rotation_euler, n.scale = pos, (0, 0, rot), (k, k, k)
    B.S.collection.objects.link(n)
    return n


def oriente(o, cx, cy, cz, demi, axe, m):
    """Boîte tournée dans le plan XZ. demi = (demi-longueur, demi-largeur y, demi-épaisseur), axe = angle en radians."""
    c, s = math.cos(axe), math.sin(axe)
    a, b, e = demi

    def P(u, v, w):
        return (cx + u * a * c - w * e * s, cy + v * b, cz + u * a * s + w * e * c)
    for f in (((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)), ((1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1)),
              ((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)), ((-1, 1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1)),
              ((1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)), ((-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1))):
        o.face([P(*p) for p in f], None, m)


def cable(B, m, r=.06):
    """Câble d'un mètre, à tendre entre deux points avec tendre()."""
    o = B.mailles("cable")
    o.anneau(0, 0, 0, r, 0, 1, 0, 2 * pi, m, seg=8)
    return o.fin()


def tendre(ob, a, b):
    from mathutils import Vector
    a, b = Vector(a), Vector(b)
    ob.location = a
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = (b - a).to_track_quat("Z", "Y")
    ob.scale = (1, 1, max(.01, (b - a).length))
    ob.hide_render = False


def immeuble(B, larg=24, prof=14, clair=None):
    """Immeuble parisien : façade tournée vers -y, à y = 0, centré en x. Terrasse du toit à z = 26."""
    mur = clair or B.matiere("facade", (.56, .48, .37), .85)
    vitre = B.matiere("vitre", (.03, .035, .05), .15)
    lampe = B.matiere("fenetre", (1, .52, .18), lueur=2.6)
    o = B.mailles("immeuble")
    x0, x1 = -larg / 2, larg / 2
    o.boite(x0, x1, 0, prof, 0, 21, mur)
    n = int(larg // 3)
    pas = larg / n
    rnd = random.Random(1860)
    for e, (z, h) in enumerate(((.4, 3.6), (5.0, 2.5), (8.4, 2.5), (11.8, 2.4), (15.0, 2.3), (18.0, 2.0))):
        for i in range(n):
            x = x0 + pas * (i + .5)
            w = 1.15 if e == 0 else .62
            o.boite(x - w, x + w, -.06, .02, z, z + h, lampe if rnd.random() < (.75 if e == 0 else .22) else vitre)
            if e:
                o.boite(x - w - .16, x + w + .16, -.14, .02, z + h, z + h + .22, mur)
        if e in (1, 4):
            o.boite(x0, x1, -.9, 0, z - .3, z - .05, mur)
            o.boite(x0, x1, -.9, -.82, z + .75, z + .85, B.NOIR)
            for i in range(int(larg / .6)):
                o.boite(x0 + .6 * i, x0 + .6 * i + .07, -.88, -.84, z - .05, z + .75, B.NOIR)
        elif e:
            o.boite(x0, x1, -.18, 0, z - .45, z - .2, mur)
    o.boite(x0, x1, -.55, prof + .3, 20.6, 21.1, mur)
    # combles en zinc et terrasse
    a, b, c = .2, 1.3, prof - .2
    for p, q in (((a, 21.1), (b, 25.8)), ((c, 21.1), (prof - 2.4, 25.8))):
        f = [(x0, p[0], p[1]), (x1, p[0], p[1]), (x1, q[0], q[1]), (x0, q[0], q[1])]
        o.face(f if p[0] < q[0] else f[::-1], None, B.TOIT)
    for x in (x0, x1):
        o.face([(x, a, 21.1), (x, c, 21.1), (x, prof - 2.4, 25.8), (x, b, 25.8)], None, mur)
    o.boite(x0, x1, b, prof - 2.4, 25.6, 26, B.TOIT)
    for i in range(0, n, 2):
        x = x0 + pas * (i + .5)
        o.boite(x - .75, x + .75, .55, 1.9, 21.8, 24.2, mur)
        o.boite(x - .5, x + .5, .48, .56, 22.0, 23.9, lampe if rnd.random() < .5 else vitre)
    for x in (x0 + 1.2, x1 - 1.6):
        o.boite(x - .5, x + .5, prof - 5.5, prof - 2.6, 25.8, 28.4, mur)
        for k in range(3):
            o.anneau(x, prof - 5 + .9 * k, 0, .2, 28.4, 29.2, 0, 2 * pi, B.QUAI, seg=10)
    return o.fin()


def arbre(B, h=11):
    vert = B.matiere("feuillage", (.05, .13, .05), .95)
    o = B.mailles("arbre")
    o.anneau(0, 0, 0, .22, 0, h * .45, 0, 2 * pi, B.BOIS, seg=8)
    z0, r, rnd = h * .66, h * .27, random.Random(3)
    pts = [[(r * math.cos(t) * math.cos(p) * k, r * math.cos(t) * math.sin(p) * k, z0 + 1.25 * r * math.sin(t) * k)
            for p in [2 * pi * j / 12 for j in range(12)] for k in [rnd.uniform(.88, 1.1)]] for t in [-pi / 2 + pi * i / 7 for i in range(8)]]
    for i in range(7):
        for j in range(12):
            o.face([pts[i][j], pts[i][(j + 1) % 12], pts[i + 1][(j + 1) % 12], pts[i + 1][j]], None, vert)
    return o.fin()


def arche(o, y0, y1, h, demi, naissance, x0, x1, m, coupe=None, n=20):
    """Mur (épaisseur x0..x1, largeur y0..y1, hauteur h) percé d'une arche en plein cintre centrée en y = 0."""
    pts = [(-demi, 0), (-demi, naissance)] + [(-demi * math.cos(pi * i / n), naissance + demi * math.sin(pi * i / n)) for i in range(1, n)] \
        + [(demi, naissance), (demi, 0)]
    for x, sens in ((x0, -1), (x1, 1)):
        c = coupe or m
        for a, b in ((y0, -demi), (demi, y1)):
            f = [(x, a, 0), (x, b, 0), (x, b, h), (x, a, h)]
            o.face(f if sens > 0 else f[::-1], [(a, 0), (b, 0), (b, h), (a, h)] if sens > 0 else [(a, h), (b, h), (b, 0), (a, 0)], c)
        for (ya, za), (yb, zb) in zip(pts[1:-1], pts[2:-1]):
            f = [(x, ya, za), (x, yb, zb), (x, yb, h), (x, ya, h)]
            o.face(f if sens > 0 else f[::-1], None, c)
    for (ya, za), (yb, zb) in zip(pts, pts[1:]):
        o.face([(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], None, m)
    for y in (y0, y1):
        f = [(x0, y, 0), (x1, y, 0), (x1, y, h), (x0, y, h)]
        o.face(f if y == y0 else f[::-1], [(x0, 0), (x1, 0), (x1, h), (x0, h)], m)
    o.face([(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)], None, m)


def arc_de_triomphe(B, x, m=None):
    """49,54 m de haut, 44,82 m de large, 22,21 m d'épaisseur ; grande arche 29,42 x 14,62 m, dans l'axe X."""
    m = m or B.matiere("arc", (.60, .52, .41), .85)
    o = B.mailles("arc", (x, 0, 0))
    e, l = 11.1, 22.41
    arche(o, -l, l, 38.5, 7.31, 29.42 - 7.31, x - e, x + e, m)
    for z0, z1, d in ((38.5, 39.6, 1.3), (39.6, 41.2, .6), (41.2, 46.4, 0), (46.4, 47.3, .9), (47.3, 49.54, .3), (21.4, 22.1, .35), (0, 1.2, .6)):
        if z0 > 30:
            o.boite(x - e - d, x + e + d, -l - d, l + d, z0, z1, m)
        else:                       # moulures : seulement sur les piles
            for s in (-1, 1):
                a, b = sorted((s * 7.6, s * (l + d)))
                o.boite(x - e - d, x + e + d, a, b, z0, z1, m)
    ombre = B.matiere("relief", (.42, .35, .27), .9)
    for f in (-1, 1):
        xx = x + f * e
        a, b = sorted((xx, xx + f * .9))
        for s in (-1, 1):
            y0, y1 = sorted((s * 10.2, s * 19.6))
            o.boite(a, b, y0, y1, 5.2, 6.4, m)
            for k in range(9):       # groupes sculptés, schématiques
                yy, zz = y0 + .6 + k * .95, 6.4 + 7 * math.sin(pi * (k + .8) / 10)
                o.boite(a, b, yy, yy + .75, 6.4, zz, ombre)
            o.boite(a, b if f > 0 else b, y0 + .3, y1 - .3, 24.5, 29.8, ombre)
        for k in range(-7, 8):       # boucliers de l'attique
            a2, b2 = sorted((xx, xx + f * .35))
            o.boite(a2, b2, k * 2.8 - .8, k * 2.8 + .8, 42.6, 45.2, ombre)
    for s in (-1, 1):                # petites arches des côtés (18,68 m) : en creux
        ys = s * (l + .02)
        a, b = sorted((ys, ys + s * .05))
        o.boite(x - 4.2, x + 4.2, a, b, 0, 18.6, B.NOIR)
    return o.fin()


def obelisque(B, origine=(0, 0, 0), m=None):
    """Debout, base centrée sur l'origine. Hiéroglyphes = simples traits gravés."""
    m = m or B.matiere("granit", (.50, .23, .15), .55)
    fonce = B.matiere("granit_grave", (.24, .10, .07), .7)
    X, Y, Z = origine
    o = B.mailles("obelisque", origine)
    zf = OB_H - OB_PYR
    r = lambda z: entre(OB_BAS, OB_HAUT, z / zf)
    c = lambda q, z: [(X - q, Y - q, z + Z), (X + q, Y - q, z + Z), (X + q, Y + q, z + Z), (X - q, Y + q, z + Z)]
    b, h, p = c(OB_BAS, 0), c(OB_HAUT, zf), c(.03, OB_H)
    for i in range(4):
        j = (i + 1) % 4
        o.face([b[i], b[j], h[j], h[i]], None, m)
        o.face([h[i], h[j], p[j], p[i]], None, m)
    o.face(b[::-1], None, m)
    rnd = random.Random(1250)
    z = 1.2
    while z < zf - 1:
        q, dz = r(z) + .012, rnd.uniform(.25, .7)
        for col in (-.62, 0, .62):
            u, w = col * r(z), rnd.uniform(.10, .24)
            zz = z + rnd.uniform(0, .15)
            q2 = r(zz + dz * .8) + .012
            for s in (-1, 1):
                o.face([(X + u - w, Y + s * q, Z + zz), (X + u + w, Y + s * q, Z + zz), (X + u + w, Y + s * q2, Z + zz + dz * .8), (X + u - w, Y + s * q2, Z + zz + dz * .8)], None, fonce)
                o.face([(X + s * q, Y + u - w, Z + zz), (X + s * q, Y + u + w, Z + zz), (X + s * q2, Y + u + w, Z + zz + dz * .8), (X + s * q2, Y + u - w, Z + zz + dz * .8)], None, fonce)
        z += dz + .22
    return o.fin()


def foule(B, n=90, cote=11, graine=5, couleurs=None):
    """Carré de petits pions légers, à copier avec copie()."""
    rnd = random.Random(graine)
    mats = couleurs or [B.NOIR, B.MARINE, B.IVOIRE, B.BOIS, B.NOIR]
    o = B.mailles("foule")
    k = math.ceil(math.sqrt(n))
    for i in range(n):
        x = -cote / 2 + cote * ((i % k) + rnd.uniform(.2, .8)) / k
        y = -cote / 2 + cote * ((i // k) + rnd.uniform(.2, .8)) / k
        t, m = rnd.uniform(.92, 1.06), rnd.choice(mats)
        petit_pion(o, x, y, 0, m, t)
    return o.fin(lisser=False)


def petit_pion(o, x, y, z, m, t=1, seg=8):
    for r0, r1, a, b in ((.33, .32, 0, .12), (.29, .16, .12, 1.2), (.25, .25, 1.18, 1.26), (.12, .23, 1.26, 1.45), (.23, .10, 1.45, 1.7)):
        o.anneau(x, y, 0, r0 * t, z + a * t, z + b * t, 0, 2 * pi, m, ro1=r1 * t, seg=seg)


def avion_de_chasse(B, m=None):
    """Avion à aile delta : 15,3 m de long, 10,9 m d'envergure, nez vers +x, train au sol, centré en x."""
    m = m or B.matiere("avion", (.52, .55, .60), .4)
    fonce = B.matiere("verriere", (.02, .02, .03), .08)
    feu = B.matiere("tuyere", (.05, .05, .06), .4)
    o = B.mailles("avion")
    z = 1.75
    o.tube([(-6.6, .62), (-5.6, .92), (-2, 1), (1.5, .95), (4, .78), (6, .42), (7.65, .03)], .95, m=m, z=z, seg=20)
    for s in (-1, 1):
        o.tube([(-7.2, .75), (-6.5, 1), (-6.4, .3)], .46, m=feu, y=s * .5, z=z, seg=14)
        for zz, sens in ((z - .05, -1), (z + .10, 1)):        # aile delta
            f = [(2.6, s * .6, zz), (-5.4, s * .6, zz), (-5.3, s * 5.1, z + .02), (-3.9, s * 5.1, z + .02)]
            o.face(f if s * sens < 0 else f[::-1], None, m)
        for zz, sens in ((z + .42, -1), (z + .50, 1)):        # plans avant
            f = [(4.3, s * .6, zz), (2.5, s * .6, zz), (2.3, s * 2.3, z + .47), (2.9, s * 2.3, z + .47)]
            o.face(f if s * sens < 0 else f[::-1], None, m)
        y0, y1 = sorted((s * .75, s * 1.35))
        o.boite(-1.8, 2.6, y0, y1, z - .75, z + .25, m)       # entrées d'air
        y0, y1 = sorted((s * 5.1, s * 5.45))
        o.boite(-5.2, -2.6, y0, y1, z - .08, z + .12, m)
        o.boite(-2.4, -2.1, s * 1.3 - .08, s * 1.3 + .08, .5, z - .5, feu)
        o.boite(-2.65, -1.85, s * 1.3 - .16, s * 1.3 + .16, 0, .75, B.NOIR)
    for y, sens in ((-.08, -1), (.08, 1)):
        f = [(-1.9, y, z + .85), (-6.2, y, z + .75), (-6.9, y, z + 3.5), (-5.6, y, z + 3.5)]
        o.face(f if sens > 0 else f[::-1], None, m)
    o.face([(-1.9, -.08, z + .85), (-1.9, .08, z + .85), (-5.6, .08, z + 3.5), (-5.6, -.08, z + 3.5)], None, m)
    o.boite(3.6, 3.85, -.08, .08, .5, z - .4, feu)
    o.boite(3.4, 4.05, -.13, .13, 0, .65, B.NOIR)
    o.tube([(1.4, .1), (2, .8), (3.2, 1), (4.4, .75), (5.2, .1)], .56, m=fonce, z=z + .72, seg=16)
    return o.fin()


def biplan(B):
    """Petit biplan de 1919 : 9 m d'envergure (fichier de la Défense), 6 m de long, nez vers +x, moyeu à l'origine."""
    toile = B.matiere("toile", (.70, .62, .46), .8)
    o = B.mailles("biplan")
    o.tube([(-4.6, .15), (-1, .75), (.6, 1), (1.1, 1), (1.25, .6)], .55, m=toile, seg=18)
    o.tube([(1.0, 1), (1.3, 1), (1.36, .3)], .6, m=B.LAITON, seg=20)
    for x0, x1, z, d in ((-.5, .8, 1.15, 4.5), (-.4, .4, -.5, 4.0)):
        o.boite(x0, x1, -d, d, z, z + .1, toile)
        for s, m in ((1, B.MARINE), (-1, B.MARINE)):
            o.anneau((x0 + x1) / 2, s * (d - 1), 0, .5, z + .1, z + .13, 0, 2 * pi, B.ROUGE, seg=20)
            o.anneau((x0 + x1) / 2, s * (d - 1), 0, .33, z + .13, z + .15, 0, 2 * pi, B.IVOIRE, seg=20)
            o.anneau((x0 + x1) / 2, s * (d - 1), 0, .17, z + .15, z + .17, 0, 2 * pi, m, seg=20)
            y0, y1 = sorted((s * (d - .02), s * (d + .02)))
    for y in (-3, 3, -.5, .5):
        o.boite(.0, .1, y - .05, y + .05, -.45 if abs(y) > 1 else .3, 1.16, B.BOIS)
    o.boite(-4.6, -3.7, -1.3, 1.3, .05, .12, toile)
    for y, m in ((-.04, toile),):
        o.boite(-4.9, -4.6, y, y + .08, .1, 1.2, B.MARINE)
        o.boite(-4.6, -4.3, y, y + .08, .1, 1.2, B.IVOIRE)
        o.boite(-4.3, -4.0, y, y + .08, .1, 1.15, B.ROUGE)
    for s in (-1, 1):
        o.boite(.5, .6, s * .7 - .05, s * .7 + .05, -1.2, -.4, B.BOIS)
        o.boite(.2, .9, s * .8 - .06, s * .8 + .06, -1.55, -.85, B.NOIR)
    corps = o.fin()
    o = B.mailles("helice")
    o.boite(0, .06, -.12, .12, -1.2, 1.2, B.BOIS)
    return corps, o.fin()
