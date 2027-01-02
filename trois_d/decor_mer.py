"""Mer calme à n'importe quelle hauteur (Paris englouti), avec paroi de coupe transparente, et mouettes. Voir scenes/glace.py."""
import math
import random

from .base import pi


def alpha(m, a):
    next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Alpha"].default_value = a


def _matiere(B):
    m = B.matiere("mer_calme", (.008, .060, .085), .10)
    n, li = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    g, n1, n2, add, bp = (n.new("ShaderNode" + k) for k in ("NewGeometry", "TexNoise", "TexNoise", "Math", "Bump"))
    for t, s, d in ((n1, .55, 4), (n2, .09, 3)):
        li.new(g.outputs["Position"], t.inputs["Vector"])
        t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = s, d
    li.new(n1.outputs[0], add.inputs[0])
    li.new(n2.outputs[0], add.inputs[1])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .55, .45
    li.new(add.outputs[0], bp.inputs["Height"])
    li.new(bp.outputs[0], b.inputs["Normal"])
    return m


class Nappe:
    """Surface animée, plus fine près du centre : etat(t, niveau, centre, force, coupe). coupe = y où l'eau est tranchée (paroi bleutée)."""

    def __init__(self, B, n=190, R=1500, fond=0.0):
        import bpy
        import numpy as np
        self.np, self.n, self.fond = np, n, fond
        t = np.linspace(-1, 1, n)
        c = np.sign(t) * np.abs(t) ** 2.6 * R + t * 50
        self.dx, self.dy = [q.ravel() for q in np.meshgrid(c, c)]
        self.c = c
        f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]
        self.ob = self._objet(bpy, B, "nappe", n * n, f, _matiere(B))
        paroi = B.matiere("mer_coupe", (.015, .16, .24), .3, lueur=.10)
        alpha(paroi, .55)
        self.paroi = self._objet(bpy, B, "paroi", 2 * n, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], paroi)
        self.ob.visible_shadow = self.paroi.visible_shadow = False      # on voit la ville sous l'eau

    @staticmethod
    def _objet(bpy, B, nom, k, f, m):
        me = bpy.data.meshes.new(nom)
        me.from_pydata([(0, 0, 0)] * k, [], f)
        for p in me.polygons:
            p.use_smooth = True
        me.materials.append(m)
        ob = bpy.data.objects.new(nom, me)
        B.S.collection.objects.link(ob)
        return ob

    def hauteur(self, x, y, t, force=1.0):
        np, z = self.np, 0
        for lam, a, am, ph in ((46, .3, .34, 0), (29, -.5, .22, 1.7), (17, 1.1, .13, .6), (9, 2.0, .06, 2.2)):
            k = 2 * pi / lam
            z = z + am * np.sin(k * (x * math.cos(a) + y * math.sin(a)) - math.sqrt(9.81 * k) * t + ph)
        return z * force

    def etat(self, t, niveau, centre=(0, 0), force=1.0, coupe=None):
        np = self.np
        x, y = self.dx + centre[0], self.dy + centre[1]
        if coupe is not None:
            y = np.maximum(y, coupe)
        z = niveau + self.hauteur(x, y, t, force) * np.clip(1.3 - np.hypot(self.dx, self.dy) / 500, .25, 1)
        self._maj(self.ob, np.stack([x, y, z], 1))
        self.ob.hide_render = False
        self.paroi.hide_render = coupe is None
        if coupe is not None:
            x = self.c + centre[0]
            z = niveau + self.hauteur(x, np.full_like(x, coupe), t, force)
            bas = np.stack([x, np.full_like(x, coupe), np.full_like(x, self.fond)], 1)
            self._maj(self.paroi, np.concatenate([bas, np.stack([x, np.full_like(x, coupe), z], 1)]))

    @staticmethod
    def _maj(ob, v):
        ob.data.vertices.foreach_set("co", v.ravel())
        ob.data.update()

    def cacher(self):
        self.ob.hide_render = self.paroi.hide_render = True


class Mouettes:
    """Oiseaux qui tournent autour d'un point : etat(t, centre)."""

    def __init__(self, B, n=7, graine=5):
        blanc, gris = B.matiere("mouette", (.80, .80, .78), .7), B.matiere("mouette_aile", (.45, .48, .52), .7)
        r = random.Random(graine)
        self.l = []
        for _ in range(n):
            o = B.mailles("mouette")
            o.tube([(-.34, .1), (-.2, .7), (.05, 1), (.25, .7), (.36, .1)], .09, m=blanc, seg=10)
            o.face([(-.32, 0, .0), (-.50, -.10, .02), (-.50, .10, .02)], None, blanc)
            corps, ailes = o.fin(lisser=True), []
            for s in (-1, 1):
                o = B.mailles("aile")
                o.face([(.14, 0, 0), (.10, s * .42, .0), (-.12, s * .42, 0), (-.14, 0, 0)], None, blanc)
                o.face([(.10, s * .42, 0), (-.10, s * .95, -.06), (-.18, s * .90, -.06), (-.12, s * .42, 0)], None, gris)
                ailes.append(o.fin())
            self.l.append((corps, ailes, r.uniform(0, 6), r.uniform(.5, 1), r.uniform(-1, 1), r.uniform(5, 8)))

    def etat(self, t, centre, rayon=9.0, k=1.0):
        for c, ailes, p, q, h, w in self.l:
            a = p + .55 * t / q
            b = .45 * math.sin(w * t + p)
            for ob, rx in ((c, 0), (ailes[0], -b), (ailes[1], b)):
                ob.location = (centre[0] + rayon * q * math.cos(a), centre[1] + rayon * q * math.sin(a), centre[2] + 2.2 * h * k + .3 * math.sin(t + p))
                ob.rotation_euler = (rx, 0, a + pi / 2)
                ob.scale = (k, k, k)
                ob.hide_render = False

    def cacher(self):
        for c, ailes, *_ in self.l:
            for ob in (c, *ailes):
                ob.hide_render = True
