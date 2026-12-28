"""Espace réutilisable (vidéos 3D) : Terre (contours Natural Earth, couleurs schématiques), Lune, station spatiale, étoiles, nuages, mont Blanc.
terre(B, R, lat, lon) place ce point tout en haut (+z), nord vers le fond (+y)."""
import math
import os
import random

from .base import entre, pi

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _alpha(m, a):
    next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Alpha"].default_value = a
    return m


def _sphere(o, R, m, n=96, relief=None):
    """Sphère centrée sur l'origine, UV = longitude / latitude."""
    def P(i, j):
        la, lo = -pi / 2 + pi * j / n, -pi + 2 * pi * i / (2 * n)
        d = (math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la))
        r = R * (1 + (relief(d) if relief else 0))
        return tuple(r * v for v in d)
    g = [[P(i, j) for i in range(2 * n + 1)] for j in range(n + 1)]
    for j in range(n):
        for i in range(2 * n):
            uv = [(i / 2 / n, j / n), ((i + 1) / 2 / n, j / n), ((i + 1) / 2 / n, (j + 1) / n), (i / 2 / n, (j + 1) / n)]
            f = [g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]]
            if j == 0:
                f, uv = f[1:], uv[1:]
            elif j == n - 1:
                f, uv = f[:3], uv[:3]
            o.face(f, uv, m)


def _souder(ob):
    """Sommets communs : la lumière glisse sur la sphère sans facettes."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5 * max(ob.dimensions) if max(ob.dimensions) else 1e-5)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def terre(B, R, lat=46.6, lon=2.4):
    """Renvoie [globe, atmosphère], origine au centre."""
    import bpy
    from mathutils import Matrix
    m = B.mats.get("terre")
    if not m:
        m = B.matiere("terre", (1, 1, 1), .75)
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(RACINE, "assets", "terre", "terre.jpg"))
        m.node_tree.links.new(t.outputs[0], next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"])
    o = B.mailles("globe")
    _sphere(o, R, m, 128)
    g = _souder(o.fin())
    c = math.radians(90 - lat)
    g.rotation_mode = "QUATERNION"
    g.rotation_quaternion = (Matrix.Rotation(-pi / 2, 3, "Z") @ Matrix.Rotation(-c, 3, "Y") @ Matrix.Rotation(-math.radians(lon), 3, "Z")).to_quaternion()
    air = B.mats.get("atmosphere")
    if not air:
        air = B.matiere("atmosphere", (.20, .50, 1), 1, lueur=1.1)
        n, li = air.node_tree.nodes, air.node_tree.links
        f = n.new("ShaderNodeLayerWeight")
        f.inputs[0].default_value = .12
        r = n.new("ShaderNodeMapRange")
        r.inputs["To Max"].default_value = .28
        li.new(f.outputs["Facing"], r.inputs["Value"])
        li.new(r.outputs[0], next(x for x in n if x.type == "BSDF_PRINCIPLED").inputs["Alpha"])
    o = B.mailles("atmosphere")
    _sphere(o, R * 1.004, air, 96)
    return [g, _souder(o.fin())]


def lune(B, R):
    gris = B.mats.get("lune") or B.matiere("lune", (.42, .41, .39), .95)
    rnd = random.Random(1969)
    cr = []
    for _ in range(150):
        z, a = rnd.uniform(-1, 1), rnd.uniform(0, 2 * pi)
        s = math.sqrt(1 - z * z)
        cr.append(((s * math.cos(a), s * math.sin(a), z), rnd.uniform(.03, .08) if rnd.random() < .85 else rnd.uniform(.12, .24)))

    def relief(d):
        h = 0
        for c, r in cr:
            q = math.dist(c, d) / r
            if q < 1.25:
                h += r * (.16 * (q * q - .8) if q < 1 else .13 * (1.25 - q))
        return h
    o = B.mailles("lune")
    _sphere(o, R, gris, 110, relief)
    return _souder(o.fin())


def etoiles(B, R=9000, n=420, graine=4):
    m = B.matiere("etoile", (.85, .90, 1), lueur=3)
    rnd = random.Random(graine)
    o = B.mailles("etoiles")
    for _ in range(n):
        z, a = rnd.uniform(-1, 1), rnd.uniform(0, 2 * pi)
        s = math.sqrt(1 - z * z)
        x, y, z = R * s * math.cos(a), R * s * math.sin(a), R * z
        k = R * rnd.choice((.0006, .0008, .0008, .0013))
        for f in (((1, 0, 0), (0, 1, 0), (0, 0, 1)), ((0, 1, 0), (-1, 0, 0), (0, 0, 1)), ((-1, 0, 0), (0, -1, 0), (0, 0, 1)), ((0, -1, 0), (1, 0, 0), (0, 0, 1)),
                  ((0, 1, 0), (1, 0, 0), (0, 0, -1)), ((-1, 0, 0), (0, 1, 0), (0, 0, -1)), ((0, -1, 0), (-1, 0, 0), (0, 0, -1)), ((1, 0, 0), (0, -1, 0), (0, 0, -1))):
            o.face([(x + k * p[0], y + k * p[1], z + k * p[2]) for p in f], None, m)
    return o.fin()


def station(B):
    """Station spatiale schématique, environ 30 m d'envergure ici (109 m en vrai), poutre le long de X, origine au centre."""
    blanc, dore = B.matiere("module", (.62, .62, .60), .35), B.matiere("panneau", (.30, .14, .03), .35, metal=.4, lueur=.05)
    o = B.mailles("station")
    o.boite(-11, 11, -.3, .3, -.3, .3, B.ACIER)
    for i in range(22):
        o.boite(-11 + i, -10.92 + i, -.36, .36, -.36, .36, blanc)
    for a, b, y, z, r in ((-3.6, 3.6, -1.4, -.6, .75), (-2.2, 2.0, 1.2, -.7, .65), (3.7, 6.4, -1.4, -.6, .55)):
        o.tube([(a, .5), (a + .3, 1), (b - .3, 1), (b, .5)], r, m=blanc, y=y, z=z, seg=26)
        for x in (a + .8, (a + b) / 2, b - .8):
            o.tube([(x, 1), (x + .12, 1)], r + .03, m=B.LAITON, y=y, z=z, seg=26)
    for s in (-1, 1):
        o.tube([(s * .8 - .6, 1), (s * .8 + .6, 1)], .5, m=blanc, y=-.1, z=-.7, seg=20)
        for x in (s * 7.2, s * 10.4):
            for q in (-1, 1):
                y0, y1 = sorted((q * .7, q * 8.6))
                for dx in (-.72, .72):
                    o.boite(x + dx - .62, x + dx + .62, y0, y1, -.03, .03, dore)
                    for k in range(12):
                        yy = y0 + (y1 - y0) * k / 12
                        o.boite(x + dx - .62, x + dx + .62, yy, yy + .06, -.045, .045, blanc)
                o.boite(x - .05, x + .05, y0, y1, -.07, .07, B.ACIER)
        o.boite(s * 3.9 - .7, s * 3.9 + .7, .5, 3.4, -.04, .04, blanc)
    return o.fin()


SOMMET = 4807


def mont_blanc(B):
    """Massif schématique vu du sud, sommet à (0, 0, 4807) ; à couper par des nuages vers 4 300 m."""
    from mathutils import Vector, noise
    neige = B.matiere("neige", (.80, .84, .92), .7)
    n, li = neige.node_tree.nodes, neige.node_tree.links      # la roche perce là où la pente est trop raide pour la neige
    geo, sep, bruit = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeTexNoise")
    bruit.inputs["Scale"].default_value, bruit.inputs["Detail"].default_value = .045, 8
    som, seuil, mel = n.new("ShaderNodeMath"), n.new("ShaderNodeMapRange"), n.new("ShaderNodeMixRGB")
    som.operation = "MULTIPLY_ADD"
    som.inputs[1].default_value = .75
    li.new(geo.outputs["Position"], bruit.inputs["Vector"])
    li.new(geo.outputs["Normal"], sep.inputs[0])
    li.new(bruit.outputs[0], som.inputs[0])
    li.new(sep.outputs["Z"], som.inputs[2])
    li.new(som.outputs[0], seuil.inputs["Value"])
    seuil.inputs["From Min"].default_value, seuil.inputs["From Max"].default_value = .83, .93
    mel.inputs[1].default_value, mel.inputs[2].default_value = (.13, .105, .10, 1), (.80, .84, .92, 1)
    li.new(seuil.outputs[0], mel.inputs[0])
    li.new(mel.outputs[0], next(x for x in n if x.type == "BSDF_PRINCIPLED").inputs["Base Color"])

    def h(x, y):
        r = math.hypot(x, y)
        a = math.atan2(y, x)
        crete = max(0, math.cos(3 * a + .35)) ** 2          # trois arêtes
        z = SOMMET - (.012 * r * r if r < 30 else 10.8 + (r - 30) * entre(1.0, .45, crete))
        k = min(1, max(0, (r - 12) / 160))
        z += k * 75 * (noise.ridged_multi_fractal(Vector((x / 170, y / 170, 3.7)), 1.0, 2.1, 5, 1.0, 2.0) - 1.6)
        z += k * 14 * noise.noise(Vector((x / 24, y / 24, 2)))
        if r > 900:                      # autres sommets du massif, plus bas
            z = max(z, 3650 + 560 * noise.ridged_multi_fractal(Vector((x / 1500, y / 1500, 8)), 1.0, 2.1, 5, 1.0, 2.0) * .55)
            z = min(z, 4500)
        return min(z, SOMMET - .012 * min(r, 26) ** 2)
    o = B.mailles("mont_blanc")
    for demi, pas, trou in ((160, 4, 0), (960, 16, 160), (6400, 160, 960)):
        n = int(demi / pas)
        g = {(i, j): (i * pas, j * pas, h(i * pas, j * pas)) for i in range(-n, n + 1) for j in range(-n, n + 1)}
        for i in range(-n, n):
            for j in range(-n, n):
                if max(abs(i + .5), abs(j + .5)) * pas < trou:
                    continue
                f = [g[i, j], g[i + 1, j], g[i + 1, j + 1], g[i, j + 1]]
                o.face(f, None, neige)
    return _souder(o.fin())
