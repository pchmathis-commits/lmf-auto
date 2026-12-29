"""Phare en pleine mer dans la tempête, réutilisable (vidéos 3D) : tour d'Ar-Men en deux moitiés, mer qui bouge, gerbes d'écume, feu, pluie.
Plate-forme à z = 0, balcon à z = GZ, mer moyenne à z = MER. La coupe est à y = 0 : la moitié avant (y < 0) s'enlève.
Tour : 7,20 m de diamètre en bas, pièces de 3,10 m environ ; étages, mobilier et balcon schématiques."""
import math
import random

from .base import pi
from .decor_eiffel import poutre

MER, GZ = -4.6, 25.4
NIV = [0, 4.4, 8.6, 12.8, 17.0, 21.2]         # entrée, cuisine, chambre, chambre, machines, veille
RI, RB = 1.62, 3.72                           # rayon des pièces, rayon du balcon


def re(z):
    return 3.45 - .85 * max(0, min(1, z / GZ))


def lueur(B, nom, col, force):
    """Matière qui n'a que sa propre lumière : les flammes restent orange, quel que soit l'éclairage."""
    m = B.mats.get(nom)
    if not m:
        m = B.matiere(nom, col, 1, lueur=force)
        next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0, 0, 0, 1)
    return m


def bloc(o, a, r0, r1, larg, z0, z1, m):
    """Pavé tourné vers l'axe de la tour, à l'angle a."""
    c, s, w = math.cos(a), math.sin(a), larg / 2
    P = [(r * c - k * s, r * s + k * c) for r, k in ((r0, -w), (r1, -w), (r1, w), (r0, w))]
    for i in range(4):
        p, q = P[i], P[(i + 1) % 4]
        lo = math.dist(p, q)
        o.face([(*p, z0), (*q, z0), (*q, z1), (*p, z1)], [(0, z0), (lo, z0), (lo, z1), (0, z1)], m)
    o.face([(*p, z1) for p in P], None, m)
    o.face([(*p, z0) for p in P[::-1]], None, m)


def tour(B):
    """Renvoie (arrière, avant, dedans, porte, optique). Fenêtres en feu : matière B.mats['fenetre_feu']."""
    gr = B.matiere("granit_phare", (.40, .385, .36), .85, (1.1, .46))
    enduit = B.matiere("enduit", (.50, .43, .33), .85)
    clair = B.matiere("bois_clair", (.50, .27, .11), .7)
    lueur(B, "fenetre_feu", (1, .34, .008), 1.15)
    verre = B.matiere("verre_phare", (1, .74, .36), .2, lueur=1.9)
    moities = []
    for nom, a0, a1 in (("phare_ar", 0, pi), ("phare_av", pi, 2 * pi)):
        o = B.mailles(nom)

        def an(ri, ro, z0, z1, m, **k):
            o.anneau(0, 0, ri, ro, z0, z1, a0, a1, m, coupe=B.ROUGE, seg=96, **k)
        # soubassement irrégulier et cave
        an(0, 7.4, -14, -4.3, gr, ro1=6.6)
        an(2.35, 6.6, -4.3, -.6, gr, ro1=6.1)
        an(0, 6.1, -.6, 0, gr, dessus=B.DALLE)
        # fût
        for i in range(12):
            z0, z1 = GZ * i / 12, GZ * (i + 1) / 12
            an(RI, re(z0), z0, z1, gr, ro1=re(z1), dessus=B.DALLE)
        an(re(GZ) + .05, re(GZ) + .25, GZ - 1.5, GZ - 1.1, gr)
        an(re(GZ) + .04, re(GZ) + .35, GZ - 1.1, GZ - .3, gr, ro1=RB - .1)
        an(re(GZ) + .01, RB, GZ - .3, GZ, gr, dessus=B.DALLE)
        for z in NIV[1:]:                # planchers, percés devant l'escalier
            an(.01, RI + .02, z - .24, z, enduit, dessus=B.BOIS)
        # rambarde
        for k in range(15):
            a = a0 + (a1 - a0) * (k + .5) / 15
            bloc(o, a, RB - .14, RB - .08, .06, GZ, GZ + 1.05, B.NOIR)
        for z in (.52, 1.02):
            an(RB - .15, RB - .07, GZ + z, GZ + z + .06, B.NOIR)
        # lanterne
        an(1.45, 1.75, GZ, GZ + 1.5, gr)
        an(1.45, 1.85, GZ + 1.5, GZ + 1.65, B.NOIR)
        an(1.45, 1.85, GZ + 4.2, GZ + 4.4, B.NOIR)
        for k in range(6):
            bloc(o, a0 + (k + .5) * pi / 6, 1.55, 1.67, .09, GZ + 1.65, GZ + 4.2, B.NOIR)
        for k in range(6):
            t, t1 = pi / 2 * k / 6, pi / 2 * (k + 1) / 6
            r, r1 = 1.9 * math.cos(t), max(.02, 1.9 * math.cos(t1))
            o.anneau(0, 0, max(0, r - .15), r, GZ + 4.4 + 1.2 * math.sin(t), GZ + 4.4 + 1.2 * math.sin(t1), a0, a1, B.TOIT, coupe=B.ROUGE, ro1=r1, ri1=max(0, r1 - .15), seg=64)
        if a0:                           # fenêtres de façade, encadrement de la porte
            for i, z in enumerate(NIV[1:]):
                a = 1.5 * pi
                bloc(o, a, re(z) - .3, re(z) + .10, 1.15, z + .75, z + 2.55, gr)
                bloc(o, a, re(z) - .2, re(z) + .13, .75, z + .95, z + 2.35, B.mats["fenetre_feu"] if i < 2 else verre if i == 4 else B.NOIR)
            bloc(o, 1.5 * pi, 3.1, 3.75, 2.3, 0, 2.95, gr)
            bloc(o, 1.5 * pi, 3.6, 3.78, 1.5, .02, 2.45, B.mats["fenetre_feu"])
        else:
            for k, z in enumerate(NIV[2:]):
                bloc(o, .72 * pi if k % 2 else .28 * pi, RI - .08, RI + .02, .6, z + 1.1, z + 2.2, B.MARINE)
            o.anneau(0, 0, 0, .10, GZ + 5.5, GZ + 7.4, 0, 2 * pi, B.LAITON, ro1=.02, seg=8)     # paratonnerre
        moities.append(o.fin())
    # escalier, mobilier, cave
    o = B.mailles("dedans")
    for i, z in enumerate(NIV):
        h = (NIV[i + 1] if i < 5 else GZ) - z
        for k in range(15):
            a = pi * (.98 - .93 * k / 14)
            zz = z + h * (k + 1) / 15
            o.anneau(0, 0, .78, RI, zz - .10, zz, a - .115, a + .115, B.DALLE, seg=80)

    def meuble(x0, x1, y0, y1, z0, z1, m, t=None):
        o.boite(x0, x1, y0, y1, z0, z1, m, t)
    z = NIV[1]                            # cuisine : fourneau et table
    meuble(-1.35, -.75, .25, .8, z, z + .85, B.NOIR)
    o.anneau(-1.15, .6, 0, .08, z + .85, z + 3.2, 0, 2 * pi, B.NOIR, seg=10)
    meuble(.55, 1.35, .25, .7, z + .72, z + .8, clair)
    for x in (.6, 1.25):
        meuble(x, x + .06, .28, .34, z, z + .72, clair)
    for z in NIV[2:4]:                    # couchettes
        meuble(-1.45, -.1, .25, .85, z + .3, z + .42, B.BOIS)
        meuble(-1.42, -.13, .28, .82, z + .42, z + .56, B.IVOIRE)
        meuble(-1.45, -1.38, .25, .85, z, z + .8, B.BOIS)
        meuble(-.17, -.1, .25, .85, z, z + .8, B.BOIS)
    z = NIV[4]                            # machine
    o.anneau(-.75, .75, 0, .42, z, z + 1.5, 0, 2 * pi, B.LAITON, seg=20)
    o.anneau(-.75, .75, 0, .42, z + 1.5, z + 1.8, 0, 2 * pi, B.LAITON, ro1=.1, seg=20)
    meuble(.6, 1.3, .3, .7, NIV[5], NIV[5] + .8, clair)
    pet = B.matiere("bidon", (.05, .08, .14), .4, metal=.5)
    for x, y, zz in ((-1.6, .7, 0), (-.8, .7, 0), (0, .7, 0), (.8, .7, 0), (1.6, .7, 0), (-1.2, .8, 1.08), (-.4, .8, 1.08), (.4, .8, 1.08), (1.2, .8, 1.08),
                     (-.8, 1.3, 2.16), (0, 1.3, 2.16), (.8, 1.3, 2.16)):
        z0 = -4.28 + zz
        o.anneau(x, y, 0, .37, z0, z0 + 1.04, 0, 2 * pi, pet, seg=20)
        for q in (.05, .5, .95):
            o.anneau(x, y, 0, .39, z0 + q, z0 + q + .05, 0, 2 * pi, B.LAITON, seg=20)
        o.boite(x - .13, x + .13, y - .385, y - .36, z0 + .62, z0 + .86, B.ROUGE)
    dedans = o.fin()
    o = B.mailles("porte", (-.72, -3.80, 0))
    o.boite(-.72, .72, -3.86, -3.74, .04, 2.42, clair)
    for z in (.5, 1.9):
        o.boite(-.74, .60, -3.90, -3.86, z, z + .12, B.NOIR)
    for x in (-.36, 0, .36):
        o.boite(x - .012, x + .012, -3.875, -3.86, .04, 2.42, B.NOIR)
    porte = o.fin()
    o = B.mailles("optique")
    for k in range(9):
        h = abs(k - 4) / 4
        o.anneau(0, 0, 0, .8 - .36 * h * h, GZ + 1.75 + .25 * k, GZ + 1.96 + .25 * k, 0, 2 * pi, verre, seg=30)
    return moities[0], moities[1], dedans, porte, o.fin()


def recifs(B):
    roc = [B.matiere(f"recif{i}", c, .7) for i, c in enumerate(((.045, .045, .05), (.075, .07, .065)))]
    r = random.Random(26)
    o = B.mailles("recifs")
    for _ in range(34):
        a, d, t = r.uniform(0, 2 * pi), r.uniform(6.5, 13), r.uniform(1.2, 3.4)
        x, y = d * math.cos(a), d * math.sin(a)
        n = 8
        P = [(x + t * math.cos(b) * r.uniform(.7, 1.2), y + t * math.sin(b) * r.uniform(.7, 1.2)) for b in [2 * pi * i / n for i in range(n)]]
        h = MER + r.uniform(-1.2, 1.4)
        for i in range(n):
            p, q = P[i], P[(i + 1) % n]
            o.face([(*p, -14), (*q, -14), (x + (q[0] - x) * .45, y + (q[1] - y) * .45, h), (x + (p[0] - x) * .45, y + (p[1] - y) * .45, h)], None, roc[i % 2])
        o.face([(x + (p[0] - x) * .45, y + (p[1] - y) * .45, h) for p in P], None, roc[0])
    return o.fin()


class Mer:
    """Grande houle animée : etat(t, force). Écume sur les crêtes et autour du phare."""

    def __init__(self, B, n=230, R=1100):
        import bpy
        import numpy as np
        self.np = np
        t = np.linspace(-1, 1, n)
        c = np.sign(t) * (np.abs(t) ** 2.1) * R + t * 60
        X, Y = np.meshgrid(c, c)
        self.X, self.Y = X.ravel(), Y.ravel()
        me = bpy.data.meshes.new("mer")
        f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]
        me.from_pydata(list(zip(self.X.tolist(), self.Y.tolist(), [0.0] * n * n)), [], f)
        for p in me.polygons:
            p.use_smooth = True
        me.materials.append(self._matiere(B))
        self.ob = bpy.data.objects.new("mer", me)
        B.S.collection.objects.link(self.ob)

    def _matiere(self, B):
        m = B.matiere("houle", (.010, .040, .055), .14)
        n, li = m.node_tree.nodes, m.node_tree.links
        b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
        g, sx, ns, a1, ra, mx, bp, n2 = (n.new("ShaderNode" + k) for k in ("NewGeometry", "SeparateXYZ", "TexNoise", "Math", "ValToRGB", "Mix", "Bump", "TexNoise"))
        li.new(g.outputs["Position"], sx.inputs[0])
        li.new(g.outputs["Position"], ns.inputs["Vector"])
        li.new(g.outputs["Position"], n2.inputs["Vector"])
        for k, v in {"Scale": .22, "Detail": 10, "Roughness": .72, "Distortion": 1.2}.items():
            ns.inputs[k].default_value = v
        n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = .9, 6
        a1.operation = "MULTIPLY_ADD"                 # bruit + hauteur x .055
        li.new(sx.outputs["Z"], a1.inputs[0])
        a1.inputs[1].default_value = .055
        li.new(ns.outputs[0], a1.inputs[2])
        ra.color_ramp.elements[0].position, ra.color_ramp.elements[1].position = .36, .56
        li.new(a1.outputs[0], ra.inputs[0])
        mx.data_type = "RGBA"
        li.new(ra.outputs[0], mx.inputs[0])
        mx.inputs[6].default_value, mx.inputs[7].default_value = (.010, .045, .060, 1), (.55, .64, .68, 1)
        li.new(mx.outputs[2], b.inputs["Base Color"])
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .5, .5
        li.new(n2.outputs[0], bp.inputs["Height"])
        li.new(bp.outputs[0], b.inputs["Normal"])
        return m

    def hauteur(self, x, y, t, force=1.0):
        np = self.np
        z = 0
        for lam, a, am, ph in ((62, .15, 2.5, 0), (41, .55, 1.4, 1.7), (27, -.30, .9, .6), (15, 1.0, .42, 2.2), (9, -.8, .22, 4.0)):
            k = 2 * pi / lam
            s = np.sin(k * (x * math.cos(a) + y * math.sin(a)) - math.sqrt(9.81 * k) * t + ph)
            z = z + am * (1.45 * np.exp(1.5 * (s - 1)) - .55)       # crêtes pointues, creux ronds
        return MER + z * force

    def etat(self, t, force=1.0, calme=False):
        """calme : aplanit l'eau près de la tour, pour les vues en coupe."""
        np = self.np
        r = np.hypot(self.X, self.Y)
        z = self.hauteur(self.X, self.Y, t, force)
        z = MER + (z - MER) * (np.clip((r - 8) / 16, .05, 1) if calme else np.clip((r - 4) / 8, .25, 1)) * np.clip(1.25 - r / 900, .15, 1)
        if calme:
            z = z - .9 * np.clip((30 - r) / 12, 0, 1)
        co = np.stack([self.X, self.Y, z], 1).ravel()
        self.ob.data.vertices.foreach_set("co", co)
        self.ob.data.update()


class Gerbe:
    """Paquet de mer qui explose : etat(t) en secondes depuis le choc (t < 0 : caché)."""

    def __init__(self, B, n=1500, graine=1, matiere=None, grain=1.0):
        import bpy
        import numpy as np
        self.np = np
        r = np.random.default_rng(graine)
        # les gouttes partent en jets serrés : on lit des panaches, pas un nuage de points
        nj = max(6, n // 420)
        j = r.integers(0, nj, n)
        a = r.uniform(0, 2 * pi, nj)[j] + r.normal(0, .16, n)
        self.dir = np.stack([np.cos(a), np.sin(a)], 1)
        long = r.uniform(.12, 1, n) ** .8                   # position le long du jet
        self.vz = long * r.uniform(.45, 1, nj)[j] * r.normal(1, .05, n)
        self.vh = long * r.uniform(.6, 4.6, nj)[j] * r.normal(1, .16, n)
        self.ret, self.t = r.uniform(0, .22, nj)[j] + r.uniform(0, .10, n), grain * r.uniform(.012, .05, n) * r.choice([1, 1, 1, 1, 1.8], n)
        self.p0 = r.normal(0, 1, (n, 3)) * (1.5, .7, .3)
        self.forme = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1.3), (0, 0, -1.3)]) * r.uniform(.6, 1.3, (n, 6, 1))
        f = [tuple(6 * i + k for k in q) for i in range(n) for q in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5))]
        me = bpy.data.meshes.new("gerbe")
        me.from_pydata([(0, 0, 0)] * (6 * n), [], f)
        me.materials.append(matiere or B.mats.get("embrun") or B.matiere("embrun", (.70, .78, .84), .6, lueur=.10))
        self.ob = bpy.data.objects.new("gerbe", me)
        B.S.collection.objects.link(self.ob)

    def cacher(self):
        self.ob.hide_render = True

    def etat(self, t, pos=(0, 0, 0), haut=14.0, vent=(0, 0), large=1.0):
        """haut : vitesse verticale maximale (m/s) ; vent : dérive horizontale (m/s) ; large : ouverture du panache."""
        self.cacher()
        if t <= 0:
            return
        self.ob.hide_render = False
        np = self.np
        tt = np.clip(t - self.ret, 0, None)[:, None]
        p = np.empty((len(self.t), 3))
        p[:, :2] = np.array(pos[:2]) + self.p0[:, :2] * min(1, large) + (self.dir * self.vh[:, None] * large + np.array(vent)) * tt
        p[:, 2] = pos[2] + self.p0[:, 2] * min(1, large) + self.vz * haut * tt[:, 0] - 4.9 * tt[:, 0] ** 2
        k = self.t * np.clip(tt[:, 0] * 6, 0, 1)
        v = p[:, None, :] + self.forme * k[:, None, None]
        self.ob.data.vertices.foreach_set("co", v.ravel())
        self.ob.data.update()


class Feu:
    """Rangée de flammes qui dansent : etat(t, force)."""

    def __init__(self, B, places, graine=1):
        """places = [(x, y, z, hauteur), …]"""
        m = lueur(B, "flamme1", (1, .19, .002), 1.0)
        c = lueur(B, "flamme2", (1, .50, .02), 1.7)
        r = random.Random(graine)
        self.l = []
        for x, y, z, h in places:
            o = B.mailles("flamme")
            for mm, k, dy in ((m, 1, 0), (c, .55, -.12)):
                prof = [(0, .55), (.12, .9), (.3, 1), (.5, .72), (.72, .38), (.9, .14), (1, .01)]
                for (za, ra), (zb, rb) in zip(prof, prof[1:]):
                    ox = .10 * math.sin(za * 5)
                    o.anneau(ox, dy, 0, .26 * ra * k, za * (.5 + .5 * k), zb * (.5 + .5 * k), 0, 2 * pi, mm, ro1=.26 * rb * k, seg=10)
            self.l.append((o.fin(lisser=True), x, y, z, h, r.uniform(0, 6), r.uniform(9, 15)))

    def etat(self, t, force=1.0):
        for ob, x, y, z, h, p, w in self.l:
            f = force * (.78 + .22 * math.sin(w * t + p) + .12 * math.sin(2.3 * w * t + 2 * p))
            ob.hide_render = f < .06
            ob.location = (x, y, z)
            ob.scale = (max(.05, h * .75 * min(1, .4 + f)), max(.05, h * .75 * min(1, .4 + f)), max(.05, h * f))
            ob.rotation_euler = (.10 * math.sin(w * .7 * t + p), .22 * math.sin(w * .5 * t + 2 * p), p)

    def cacher(self):
        for x in self.l:
            x[0].hide_render = True


class Fumee:
    """Panache : etat(t, pos, …), bouffées qui montent en boucle."""

    def __init__(self, B, n=16, graine=2, col=(.05, .045, .045)):
        m = B.matiere("fumee_noire", col, 1)
        r = random.Random(graine)
        self.l = []
        for _ in range(n):
            o = B.mailles("bouffee")
            for k in range(7):
                a, b = -pi / 2 + pi * k / 7, -pi / 2 + pi * (k + 1) / 7
                o.anneau(0, 0, 0, math.cos(a) + 1e-3, math.sin(a), math.sin(b), 0, 2 * pi, m, ro1=math.cos(b) + 1e-3, seg=14)
            self.l.append((o.fin(lisser=True), r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(.7, 1.3)))

    def etat(self, t, pos, monte=7.0, vent=(3.0, 0), taille=1.3, force=1.0):
        n = len(self.l)
        for i, (ob, a, b, g) in enumerate(self.l):
            q = (t * .42 + i / n) % 1
            k = taille * g * (.25 + q) * min(1, 6 * q) * min(1, 5 * (1 - q)) * force
            ob.hide_render = k < .03
            ob.location = (pos[0] + vent[0] * q * (1 + q) + .5 * a * q, pos[1] + vent[1] * q * (1 + q) + .5 * b * q, pos[2] + monte * q)
            ob.scale = (k, k, k)

    def cacher(self):
        for x in self.l:
            x[0].hide_render = True


def pluie(B, n=700, graine=17):
    r = random.Random(graine)
    m = B.matiere("goutte", (.55, .66, .85), .3, lueur=.30)
    o = B.mailles("pluie")
    for _ in range(n):
        x, y, z, l = r.uniform(-16, 16), r.uniform(-16, 16), r.uniform(0, 40), r.uniform(.5, 1.1)
        o.face([(x - .008, y, z), (x + .008, y, z), (x + .008 + .35, y + .05, z + l), (x - .008 + .35, y + .05, z + l)], None, m)
    return o.fin()
