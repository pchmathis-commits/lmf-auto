"""Gorges du Niagara vers 1859, réutilisables (vidéos 3D) : falaises, chutes au fond, rivière, foule, vapeur, corde et haubans.
La corde va de x = -168 (rive américaine) à x = 168 (rive canadienne), à y = 0 ; rivière à z = 0, bord des falaises à z = RIM,
chutes vers +y. Grandes proportions plausibles, relief et position des chutes schématiques."""
import math
import random

from .base import pi
from .decor_eiffel import poutre
from .decor_paris import arbre, cable, copie, foule, tendre

DEMI, RIM, CREUX = 168.0, 64.0, 50.0      # demi-portée, haut des falaises, point le plus bas de la corde


def hc(x):
    """Hauteur de la corde."""
    return CREUX + (RIM + 1.2 - CREUX) * (x / DEMI) ** 2


def eau_vive(B):
    """Rideau d'eau strié ; faire défiler avec couler(B, t)."""
    m = B.matiere("chute", (.70, .82, .88), .45)
    n, li = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    uv, mp, ns, ra = (n.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeValToRGB"))
    li.new(uv.outputs["UV"], mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = (.35, .035, 1)
    ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value = 1, 6
    li.new(mp.outputs[0], ns.inputs["Vector"])
    ra.color_ramp.elements[0].position, ra.color_ramp.elements[1].position = .36, .62
    ra.color_ramp.elements[0].color, ra.color_ramp.elements[1].color = (.10, .27, .33, 1), (.88, .94, .97, 1)
    li.new(ns.outputs[0], ra.inputs[0])
    li.new(ra.outputs[0], b.inputs["Base Color"])
    li.new(ra.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = .22
    B.obj["_coule"] = mp
    return m


def _ecume(m, b):
    """Veines d'écume étirées dans le sens du courant (y)."""
    n, li = m.node_tree.nodes, m.node_tree.links
    g, mp, ns, ra, mx = (n.new(k) for k in ("ShaderNodeNewGeometry", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeValToRGB", "ShaderNodeMix"))
    li.new(g.outputs["Position"], mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = (.16, .035, 1)
    for k, v in {"Scale": 1, "Detail": 9, "Roughness": .68, "Distortion": 1.6}.items():
        ns.inputs[k].default_value = v
    li.new(mp.outputs[0], ns.inputs["Vector"])
    ra.color_ramp.elements[0].position, ra.color_ramp.elements[1].position = .52, .72
    li.new(ns.outputs[0], ra.inputs[0])
    mx.data_type = "RGBA"
    li.new(ra.outputs[0], mx.inputs[0])
    mx.inputs[6].default_value, mx.inputs[7].default_value = tuple(b.inputs["Base Color"].default_value), (.62, .78, .78, 1)
    li.new(mx.outputs[2], b.inputs["Base Color"])


def couler(B, t):
    B.obj["_coule"].inputs["Location"].default_value = (0, .035 * 30 * t, 0)


def _bouffees(o, r, m, places):
    for x, y, z, t in places:
        for _ in range(7):
            k = t * r.uniform(.3, .6)
            cx, cy, cz = x + r.uniform(-1, 1) * t, y + r.uniform(-.5, .5) * t, z + r.uniform(-.1, .5) * t
            for i in range(7):
                a, b = -pi / 2 + pi * i / 7, -pi / 2 + pi * (i + 1) / 7
                o.anneau(cx, cy, 0, k * math.cos(a) + 1e-3, cz + k * math.sin(a), cz + k * math.sin(b), 0, 2 * pi, m, ro1=k * math.cos(b) + 1e-3, seg=18)


def gorge(B):
    """Falaises, plateaux, chutes, rivière, arbres. Renvoie la liste des objets fixes."""
    r = random.Random(1859)
    tons = [B.matiere(f"strate{i}", c, .95) for i, c in enumerate(((.30, .235, .17), (.23, .185, .145), (.36, .29, .21), (.17, .145, .12)))]
    herbe = B.matiere("herbe_niagara", (.10, .16, .05), .95)
    eboulis = B.matiere("eboulis", (.13, .15, .08), .95)
    chute = eau_vive(B)
    eau = B._eau()
    b = next(x for x in eau.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (.012, .10, .105, 1), .16
    _ecume(eau, b)
    o = B.mailles("gorge")
    niveaux = [(64, 0, 0), (59, 1.2, 0), (52, .4, 2), (47, 2.2, 1), (39, 1.2, 3), (33, 3.4, 1), (25, 5, 3), (12, 17, None), (-2, 32, None)]     # z, retrait vers la rivière, strate

    def mur(s, y0, y1, pas=6.5):
        n = round((y1 - y0) / pas)
        P = []
        for i in range(n + 1):
            y = y0 + (y1 - y0) * i / n
            onde = 3.0 * math.sin(y * .045 + s) + 1.6 * math.sin(y * .13 + 2 * s)
            lig = []
            for j, (z, d, _) in enumerate(niveaux):
                rr = 0 if abs(y) < 14 and j < 2 else r.uniform(-1.3, 1.3) * (1 if j < 7 else 2.6)
                w = 0 if abs(y) < 14 and j < 2 else onde * min(1, max(0, abs(y) - 14) / 30)
                lig.append((s * (DEMI - d) + s * w + rr, y, z + (r.uniform(-.8, .8) if 0 < j < 8 else 0)))
            P.append(lig)
        for i in range(n):
            for j in range(len(niveaux) - 1):
                k = niveaux[j][2]
                m = eboulis if k is None or j >= 6 else tons[k] if r.random() < .8 else tons[r.randrange(4)]
                f = [P[i][j], P[i][j + 1], P[i + 1][j + 1], P[i + 1][j]]
                o.face(f if s > 0 else f[::-1], None, m)
            f = [P[i][0], P[i + 1][0], (s * 900, P[i + 1][0][1], 64), (s * 900, P[i][0][1], 64)]
            o.face(f if s > 0 else f[::-1], None, herbe)
    mur(1, -340, 590)
    mur(-1, -340, 168)
    mur(-1, 400, 450)
    o.boite(-300, -178, 160, 480, -2, 62.5, tons[0], herbe)      # roche derrière le rideau d'eau
    o.boite(-180, -165, 398, 456, -2, 63.6, tons[1], herbe)
    # chute américaine (rive gauche), rochers au pied
    pts = [(-DEMI + 2 + 5 * math.sin(i * .9) - 7 * math.sin(pi * i / 26), 166 + 9.1 * i) for i in range(27)]
    lg = 0
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        d = math.hypot(xb - xa, yb - ya)
        o.face([(xb, yb, 63), (xa, ya, 63), (xa + 5, ya, 6), (xb + 5, yb, 6)], [(lg + d, 63), (lg, 63), (lg, 6), (lg + d, 6)], chute)
        o.face([(xa, ya, 63), (xb, yb, 63), (-900, yb, 63.2), (-900, ya, 63.2)], None, eau)
        lg += d
    for _ in range(150):
        x, y, t = -DEMI + r.uniform(4, 30), r.uniform(170, 400), r.uniform(3, 8)
        q = [(x + t * math.cos(a) * r.uniform(.7, 1.2), y + t * math.sin(a) * r.uniform(.7, 1.2), -1) for a in [2 * pi * i / 7 for i in range(7)]]
        for i in range(7):
            o.face([q[i], q[(i + 1) % 7], (x, y, t * 1.7)], None, tons[i % 4])
    # fer à cheval, au fond
    fer = [(-163 + 326 * i / 40, 450 + 190 * math.sin(pi * i / 40) ** .7) for i in range(41)]
    lg = 0
    for (xa, ya), (xb, yb) in zip(fer, fer[1:]):
        d = math.hypot(xb - xa, yb - ya)
        o.face([(xb, yb, 62), (xa, ya, 62), (xa, ya - 6, 0), (xb, yb - 6, 0)], [(lg + d, 62), (lg, 62), (lg, 0), (lg + d, 0)], chute)
        o.face([(xa, ya, 62), (xb, yb, 62), (xb * 1.6, 1700, 64), (xa * 1.6, 1700, 64)], None, eau)
        lg += d
    o.face([(-900, 450, 64), (-163, 450, 64), (-240, 1700, 66), (-900, 1700, 66)], None, herbe)
    o.face([(163, 450, 64), (900, 450, 64), (900, 1700, 66), (240, 1700, 66)], None, herbe)
    sol = [o.fin()]
    o = B.mailles("riviere")
    o.face([(-200, -900, 0), (200, -900, 0), (200, 660, 0), (-200, 660, 0)], None, eau)
    B.matiere("ecume", (.55, .68, .68), .7)
    sol.append(o.fin())
    brume = B.matiere("brume", (.78, .84, .90), 1)
    n = brume.node_tree.nodes
    next(x for x in n if x.type == "BSDF_PRINCIPLED").inputs["Alpha"].default_value = .55
    o = B.mailles("brume")
    _bouffees(o, r, brume, [(-120 + 24 * i, 465 + 100 * math.sin(pi * i / 10), 2, 17) for i in range(11)] + [(-132, 185 + 24 * i, 1, 9) for i in range(10)]
              + [(-30 + 30 * i, 540, 22 + 9 * i, 20) for i in range(3)])
    b = o.fin(lisser=True)
    b.visible_shadow = False
    sol.append(b)
    ar = arbre(B, 12)
    ar.hide_render = True
    for s in (-1, 1):
        for _ in range(230):
            y, d = r.uniform(-320, 440), r.uniform(4, 150)
            if s < 0 and 150 < y < 408 or abs(y) < 62 and d < 40:
                continue
            sol.append(copie(B, ar, (s * (DEMI + d + 6), y, 63.8), r.uniform(0, 6), r.uniform(.7, 1.6)))
        for _ in range(90):              # buissons des éboulis
            y = r.uniform(-280, 420 if s > 0 else 150)
            sol.append(copie(B, ar, (s * (DEMI - r.uniform(13, 24)), y, r.uniform(8, 14) - 4), r.uniform(0, 6), r.uniform(.35, .7)))
    return sol


def rives(B):
    """Foule des deux côtés, estrades, mâts et poteaux d'ancrage."""
    fo = foule(B, 81, 11)
    fo.hide_render = True
    r = random.Random(25)
    res = []
    for s in (-1, 1):
        for i in range(-6, 7):
            for k in range(3):
                if i == 0 and k < 2:
                    continue
                res.append(copie(B, fo, (s * (DEMI + 8.5 + 11.5 * k + (3 if abs(i) > 1 else 0)), 11.8 * i, 64), r.choice((0, pi / 2, pi, -pi / 2))))
    o = B.mailles("estrades")
    planches = B.matiere("planches", (.36, .22, .11), .8, (.4, 40))
    drap = [B.ROUGE, B.IVOIRE, B.MARINE]
    for s in (-1, 1):
        o.boite(s * (DEMI + 2.6) - 3.2, s * (DEMI + 2.6) + 3.2, -1.7, 1.7, 64.62, 64.9, planches)
        for a in (-3, 0, 3):
            for y in (-1.5, 1.5):
                poutre(o, (s * (DEMI + 2.6) + a, y, 62), (s * (DEMI + 2.6) + a, y, 64.65), .12, B.BOIS)
        poutre(o, (s * (DEMI + 5), -2, 64), (s * (DEMI + 5), -2, 67.5), .2, B.BOIS)
        poutre(o, (s * (DEMI + 5), 2, 64), (s * (DEMI + 5), 2, 67.5), .2, B.BOIS)
        for i in range(-5, 6):
            if i:
                x, y = s * (DEMI + 5), 13 * i
                poutre(o, (x, y, 64), (x, y, 73), .09, B.BOIS)
                m = drap[i % 3]
                o.face([(x, y, 72.9), (x, y + 3.4, 72.6), (x, y + 3.4, 70.9), (x, y, 71.1)], None, m)
    res.append(o.fin())
    return res


def cordages(B):
    """Corde (segments) et haubans : à tendre avec tendre_corde()."""
    chanvre = B.matiere("chanvre", (.62, .47, .27), .8)
    corde = [cable(B, chanvre, .07) for _ in range(84)]
    haubans = []
    for i in range(3, 27):
        for s in (-1, 1):
            for c in (-1, 1):
                haubans.append((cable(B, B.IVOIRE, .022), s * 6.1 * i, s, c, i))
    return {"corde": corde, "haubans": haubans}


def tendre_corde(cd, dy=lambda x: 0.0, dz=lambda x: 0.0, casse=None):
    """dy, dz : écart latéral et vertical de la corde ; casse = (i, s, c) hauban rompu, caché."""
    n = len(cd["corde"])

    def P(x):
        return (x, dy(x), hc(x) + dz(x))
    for k, c in enumerate(cd["corde"]):
        a, b = -DEMI + 2 * DEMI * k / n, -DEMI + 2 * DEMI * (k + 1) / n
        tendre(c, P(a), P(b))
    for ob, x, s, c, i in cd["haubans"]:
        tendre(ob, P(x), (s * (DEMI - 1), c * (16 + 3.1 * (27 - i)), 62.5))
        if casse and casse == (i, s, c):
            ob.hide_render = True


def vapeur(B):
    """Petit vapeur à aubes, 26 m, avant vers +y, flottaison à z = 0."""
    o = B.mailles("vapeur")
    for (ya, wa), (yb, wb) in zip([(-13, 2.2), (-10, 3.2), (4, 3.3), (10, 2.0), (13.5, .1)], [(-10, 3.2), (4, 3.3), (10, 2.0), (13.5, .1)]):
        for s in (-1, 1):
            f = [(s * wa * .8, ya, -1), (s * wb * .8, yb, -1), (s * wb, yb, 1.9), (s * wa, ya, 1.9)]
            o.face(f if s > 0 else f[::-1], None, B.IVOIRE)
            f = [(s * wa * 1.01, ya, 1.3), (s * wb * 1.01, yb, 1.3), (s * wb * 1.02, yb, 1.65), (s * wa * 1.02, ya, 1.65)]
            o.face(f if s > 0 else f[::-1], None, B.ROUGE)
        o.face([(-wa, ya, 1.9), (wa, ya, 1.9), (wb, yb, 1.9), (-wb, yb, 1.9)], None, B.BOIS)
    o.boite(-2.2, 2.2, -9, 3, 1.9, 4.2, B.IVOIRE, B.BOIS)
    o.boite(-1.2, 1.2, .5, 3, 4.2, 6.2, B.IVOIRE, B.NOIR)
    for y in range(-8, 3, 2):
        for s in (-1, 1):
            o.boite(s * 2.21 - .03, s * 2.21 + .03, y, y + 1, 2.7, 3.6, B.NOIR)
    o.anneau(0, -4, 0, .7, 4.2, 9.6, 0, 2 * pi, B.NOIR, seg=20)
    o.anneau(0, -4, 0, .74, 7.6, 8.5, 0, 2 * pi, B.ROUGE, seg=20)
    for s in (-1, 1):
        for i in range(12):
            a, b = 2 * pi * i / 12, 2 * pi * (i + 1) / 12
            for x in (s * 3.4, s * 4.5):
                o.face([(x, -3, 1.3), (x, -3 + 2.6 * math.cos(a), 1.3 + 2.6 * math.sin(a)), (x, -3 + 2.6 * math.cos(b), 1.3 + 2.6 * math.sin(b))], None, B.BOIS)
            f = [(s * 3.4, -3 + 2.6 * math.cos(a), 1.3 + 2.6 * math.sin(a)), (s * 4.5, -3 + 2.6 * math.cos(a), 1.3 + 2.6 * math.sin(a)),
                 (s * 4.5, -3 + 2.6 * math.cos(b), 1.3 + 2.6 * math.sin(b)), (s * 3.4, -3 + 2.6 * math.cos(b), 1.3 + 2.6 * math.sin(b))]
            o.face(f, None, B.IVOIRE)
    r = random.Random(4)
    from .decor_paris import petit_pion
    for i in range(16):
        petit_pion(o, r.uniform(-1.6, 1.6), 4 + r.uniform(0, 5.5), 1.9, r.choice((B.NOIR, B.MARINE, B.IVOIRE)))
        petit_pion(o, r.uniform(-1.8, 1.8), -8.5 + r.uniform(0, 8), 4.2, r.choice((B.NOIR, B.MARINE, B.IVOIRE)))
    b = o.fin()
    o = B.mailles("sillage")
    w = B.mats["ecume"]
    for i in range(70):
        y, s = -12 - r.uniform(0, 60), r.choice((-1, 1))
        x, t = s * (3 + .22 * (-12 - y)) * r.uniform(.75, 1.05), r.uniform(.3, 1.1)
        z = r.uniform(.32, .5)
        o.face([(x - t, y, z), (x + t, y, z), (x + t, y + 3 * t, z), (x - t, y + 3 * t, z)], None, w)
    s = o.fin()
    s.parent = b
    return b, s
