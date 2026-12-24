"""Boîte à outils Blender des vidéos « La France en maquette » : matières, géométrie, coupe rouge, caméra.
Une scène (trois_d/scenes/<id>.py) décrit EPISODE, construire(B) et etat(B, plan, u). Voir trois_d/LISEZMOI.md."""
import math

import bpy
from mathutils import Vector

pi = math.pi


def lisse(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def entre(a, b, u):
    """Interpolation d'un nombre ou d'un tuple."""
    if isinstance(a, (tuple, list)):
        return tuple(x + (y - x) * u for x, y in zip(a, b))
    return a + (b - a) * u


def part(u, a, b):
    """Avancement (0 à 1, adouci) à l'intérieur de la portion [a, b] du plan."""
    return lisse((u - a) / (b - a))


class Mailles:
    """Accumulateur de faces (UV en mètres, donc des pierres à la bonne taille)."""

    def __init__(self, base, nom, origine=(0, 0, 0)):
        self.B, self.nom, self.o = base, nom, origine
        self.v, self.f, self.uv, self.mi, self.mats = [], [], [], [], []

    def face(self, pts, uv, m):
        if m not in self.mats:
            self.mats.append(m)
        i = len(self.v)
        self.v += [tuple(p[k] - self.o[k] for k in range(3)) for p in pts]
        self.f.append(tuple(range(i, i + len(pts))))
        self.uv += uv or [(0, 0)] * len(pts)
        self.mi.append(self.mats.index(m))

    def boite(self, x0, x1, y0, y1, z0, z1, m, dessus=None):
        t = dessus or m
        for a, b in [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]:
            lo = math.dist(a, b)
            u0 = a[0] + a[1]
            self.face([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], [(u0, z0), (u0 + lo, z0), (u0 + lo, z1), (u0, z1)], m)
        self.face([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], t)
        self.face([(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], None, t)

    def anneau(self, cx, cy, ri, ro, z0, z1, a0, a1, m, coupe=None, dessus=None, ro1=None, seg=72, ri1=None):
        """Secteur d'anneau vertical : ri/ro à la base, ri1/ro1 au sommet. coupe = matière des deux faces tranchées."""
        ro1 = ro if ro1 is None else ro1
        ri1 = ri if ri1 is None else ri1
        k = max(1, round(seg * (a1 - a0) / (2 * pi)))

        def P(r, a, z):
            return (cx + r * math.cos(a), cy + r * math.sin(a), z)
        for i in range(k):
            a, b = a0 + (a1 - a0) * i / k, a0 + (a1 - a0) * (i + 1) / k
            self.face([P(ro, a, z0), P(ro, b, z0), P(ro1, b, z1), P(ro1, a, z1)],
                      [(ro * a, z0), (ro * b, z0), (ro * b, z1), (ro * a, z1)], m)
            if ri > 0 or ri1 > 0:
                self.face([P(ri, b, z0), P(ri, a, z0), P(ri1, a, z1), P(ri1, b, z1)],
                          [(ri * b, z0), (ri * a, z0), (ri * a, z1), (ri * b, z1)], m)
            self.face([P(ri1, a, z1), P(ro1, a, z1), P(ro1, b, z1), P(ri1, b, z1)], None, dessus or m)
            self.face([P(ri, b, z0), P(ro, b, z0), P(ro, a, z0), P(ri, a, z0)], None, dessus or m)
        if a1 - a0 < 2 * pi - 1e-3:
            c = coupe or m
            self.face([P(ri, a0, z0), P(ro, a0, z0), P(ro1, a0, z1), P(ri1, a0, z1)], None, c)
            self.face([P(ro, a1, z0), P(ri, a1, z0), P(ri1, a1, z1), P(ro1, a1, z1)], None, c)

    def tube(self, axe_x, rayon, coupe=None, m=None, a0=0, a1=2 * pi, epaisseur=0, seg=64, y=0, z=0, rouge=None):
        """Corps de révolution couché le long de X (sous-marin, fusée, avion) : axe_x = [(x, facteur_rayon), …]."""
        k = max(3, round(seg * (a1 - a0) / (2 * pi)))

        def P(x, r, a):
            return (x, y + r * math.cos(a), z + r * math.sin(a))
        for (xa, fa), (xb, fb) in zip(axe_x, axe_x[1:]):
            ra, rb = rayon * fa, rayon * fb
            ia, ib = max(0, ra - epaisseur), max(0, rb - epaisseur)
            for i in range(k):
                a, b = a0 + (a1 - a0) * i / k, a0 + (a1 - a0) * (i + 1) / k
                self.face([P(xa, ra, a), P(xa, ra, b), P(xb, rb, b), P(xb, rb, a)],
                          [(xa, ra * a), (xa, ra * b), (xb, ra * b), (xb, ra * a)], m)
                if epaisseur:
                    self.face([P(xb, ib, a), P(xb, ib, b), P(xa, ia, b), P(xa, ia, a)], None, coupe or m)
            if epaisseur and a1 - a0 < 2 * pi - 1e-3:
                for a in (a0, a1):
                    self.face([P(xa, ia, a), P(xa, ra, a), P(xb, rb, a), P(xb, ib, a)], None, rouge or m)

    def fin(self, lisser=False):
        if not self.f:
            return None
        me = bpy.data.meshes.new(self.nom)
        me.from_pydata(self.v, [], self.f)
        u = me.uv_layers.new()
        for i, c in enumerate(self.uv):
            u.data[i].uv = c
        for m in self.mats:
            me.materials.append(m)
        for p, i in zip(me.polygons, self.mi):
            p.material_index = i
            p.use_smooth = lisser
        ob = bpy.data.objects.new(self.nom, me)
        ob.location = self.o
        self.B.S.collection.objects.link(ob)
        return ob


class Base:
    def __init__(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.S = bpy.context.scene
        self.mats = {}
        self.obj = {}        # objets animés, rangés par la scène
        m = self.matiere
        self.PIERRE = m("pierre", (.60, .50, .37), .9, (1.5, .62))
        self.QUAI = m("quai", (.38, .33, .27), .9, (1.8, .7))
        self.ROUGE = m("coupe", (.62, .018, .03), .5)          # signature : tout ce qui est tranché est rouge
        self.DALLE = m("dalle", (.42, .35, .27))
        self.SOL = m("sol", (.30, .27, .235))
        self.BLANC = m("maquette", (.50, .47, .43))
        self.IVOIRE = m("ivoire", (.75, .70, .62), .5)
        self.TOIT = m("toit", (.10, .125, .17), .6)
        self.NOIR = m("noir", (.012, .012, .016))
        self.SOCLE = m("socle", (.02, .03, .06), .3)
        self.BOIS = m("bois", (.16, .08, .035), .7)
        self.LAITON = m("laiton", (.75, .5, .2), .3, metal=1)
        self.ACIER = m("acier", (.42, .45, .5), .35, metal=1)
        self.MARINE = m("marine", (.012, .03, .09), .45)
        self.EAU = self._eau()
        W = bpy.data.worlds.new("w")
        self.S.world = W
        W.use_nodes = True
        fond = next(x for x in W.node_tree.nodes if x.type == "BACKGROUND")
        fond.inputs[0].default_value = (.10, .17, .34, 1)
        fond.inputs[1].default_value = .35
        cam = bpy.data.cameras.new("cam")
        self.cam = bpy.data.objects.new("cam", cam)
        self.S.collection.objects.link(self.cam)
        self.S.camera = self.cam
        cam.sensor_fit, cam.sensor_height, cam.clip_end = "VERTICAL", 36, 5000
        cam.dof.use_dof = True
        self.soleil = self.lumiere_soleil((62, 0, -28), 4.2, (1, .77, .53), 2.5)
        self.contre = self.lumiere_soleil((55, 0, 95), .5, (.5, .68, 1), 20)

    # --- matières
    def matiere(self, nom, col, rug=.85, brique=None, metal=0, lueur=0):
        m = bpy.data.materials.new(nom)
        m.use_nodes = True
        n, li = m.node_tree.nodes, m.node_tree.links
        b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*col, 1)
        b.inputs["Roughness"].default_value = rug
        b.inputs["Metallic"].default_value = metal
        if lueur:
            b.inputs["Emission Color"].default_value = (*col, 1)
            b.inputs["Emission Strength"].default_value = lueur
        if brique:
            uv = n.new("ShaderNodeTexCoord")
            t = n.new("ShaderNodeTexBrick")
            li.new(uv.outputs["UV"], t.inputs["Vector"])
            for k, v in {"Scale": 1, "Brick Width": brique[0], "Row Height": brique[1], "Mortar Size": .035, "Mortar Smooth": .4,
                         "Color1": (*[x * 1.1 for x in col], 1), "Color2": (*[x * .8 for x in col], 1),
                         "Mortar": (*[x * .42 for x in col], 1)}.items():
                t.inputs[k].default_value = v
            g = n.new("ShaderNodeTexCoord")
            ns = n.new("ShaderNodeTexNoise")
            ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value = .16, 7
            li.new(g.outputs["Object"], ns.inputs["Vector"])
            r = n.new("ShaderNodeMapRange")
            li.new(ns.outputs[0], r.inputs["Value"])
            for k, v in {"From Min": .3, "From Max": .7, "To Min": .62, "To Max": 1.12}.items():
                r.inputs[k].default_value = v
            h = n.new("ShaderNodeHueSaturation")
            li.new(t.outputs["Color"], h.inputs["Color"])
            li.new(r.outputs[0], h.inputs["Value"])
            li.new(h.outputs[0], b.inputs["Base Color"])
            bp = n.new("ShaderNodeBump")
            bp.invert = True
            bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .55, .12
            li.new(t.outputs["Fac"], bp.inputs["Height"])
            li.new(bp.outputs[0], b.inputs["Normal"])
        self.mats[nom] = m
        return m

    def _eau(self):
        m = self.matiere("eau", (.012, .035, .04), .08)
        n, li = m.node_tree.nodes, m.node_tree.links
        b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
        g = n.new("ShaderNodeNewGeometry")
        w = n.new("ShaderNodeTexNoise")
        w.inputs["Scale"].default_value, w.inputs["Detail"].default_value = .7, 3
        bp = n.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .15, .3
        li.new(g.outputs["Position"], w.inputs["Vector"])
        li.new(w.outputs[0], bp.inputs["Height"])
        li.new(bp.outputs[0], b.inputs["Normal"])
        return m

    # --- objets prêts à l'emploi
    def mailles(self, nom, origine=(0, 0, 0)):
        return Mailles(self, nom, origine)

    def pion(self, x, y, z, m=None, taille=1.7):
        """Personnage-pion d'échecs (taille en mètres) : donne l'échelle. Renvoie un seul objet animable."""
        o = self.mailles("pion", (x, y, z))
        k = taille / 1.7
        for r0, r1, a, b in [(.34, .34, 0, .12), (.30, .17, .12, 1.18), (.26, .26, 1.18, 1.26)]:
            o.anneau(x, y, 0, r0 * k, z + a * k, z + b * k, 0, 2 * pi, m or self.ROUGE, ro1=r1 * k, seg=20)
        for i in range(8):
            t0, t1 = -pi / 2 + pi * i / 8, -pi / 2 + pi * (i + 1) / 8
            o.anneau(x, y, 0, .22 * k * math.cos(t0) + 1e-4, z + (1.48 + .22 * math.sin(t0)) * k,
                     z + (1.48 + .22 * math.sin(t1)) * k, 0, 2 * pi, m or self.ROUGE, ro1=.22 * k * math.cos(t1) + 1e-4, seg=20)
        return o.fin(lisser=True)

    def maison(self, o, x, y, w, d, h, toit=4, z=0):
        """Maison de quartier schématique (murs clairs, toit ardoise), ajoutée aux mailles o."""
        o.boite(x, x + w, y, y + d, z, z + h, self.BLANC)
        t, m_, e = z + h + toit, y + d / 2, .4
        o.face([(x, y - e, z + h), (x + w, y - e, z + h), (x + w, m_, t), (x, m_, t)], None, self.TOIT)
        o.face([(x + w, y + d + e, z + h), (x, y + d + e, z + h), (x, m_, t), (x + w, m_, t)], None, self.TOIT)
        for q in (x, x + w):
            o.face([(q, y, z + h), (q, y + d, z + h), (q, m_, t)], None, self.BLANC)
        o.boite(x + w * .7, x + w * .7 + 1, m_ - .5, m_ + .5, z + h, t + 1.2, self.QUAI)

    def socle(self, x0, x1, y0, y1, z):
        """Plateau de maquette sombre à filet laiton, sous le sol (z = dessous du terrain)."""
        o = self.mailles("socle")
        o.boite(x0 - 2, x1 + 2, y0 - 2, y1 + 2, z - 6, z, self.SOCLE)
        o.boite(x0 - 2.3, x1 + 2.3, y0 - 2.3, y1 + 2.3, z - .9, z, self.LAITON)
        return o.fin()

    # --- lumières
    def lumiere_soleil(self, rot, e, c, angle):
        d = bpy.data.lights.new("soleil", "SUN")
        ob = bpy.data.objects.new("soleil", d)
        self.S.collection.objects.link(ob)
        ob.rotation_euler = [math.radians(v) for v in rot]
        d.energy, d.color, d.angle = e, c, math.radians(angle)
        return ob

    def lampe(self, pos, e, c=(1, .55, .24), rayon=.25):
        d = bpy.data.lights.new("lampe", "POINT")
        ob = bpy.data.objects.new("lampe", d)
        self.S.collection.objects.link(ob)
        ob.location = pos
        d.energy, d.color, d.shadow_soft_size = e, c, rayon
        return ob

    def soleil_vers(self, rot, e):
        self.soleil.rotation_euler = [math.radians(v) for v in rot]
        self.soleil.data.energy = e

    # --- caméra
    def camera(self, pos, cible, focale=50, flou=1.0, avance=0):
        """flou : 0 = tout net, 1 = effet maquette marqué. avance : mètres de mise au point devant la cible."""
        p, c = Vector(pos), Vector(cible)
        self.cam.location = p
        self.cam.rotation_euler = (c - p).to_track_quat("-Z", "Y").to_euler()
        d = self.cam.data
        d.lens = focale
        dist = max(.1, (c - p).length - avance)
        d.dof.focus_distance = dist
        # ouverture proportionnelle à la distance : même douceur de flou à toutes les échelles
        d.dof.use_dof = flou > 0
        d.dof.aperture_fstop = (focale / 1000) / max(1e-6, flou * dist * .011)

    def orbite(self, cible, rayon, angle, hauteur, focale=50, flou=1.0, avance=0):
        a = math.radians(angle)
        self.camera((cible[0] + rayon * math.cos(a), cible[1] + rayon * math.sin(a), hauteur), cible, focale, flou, avance)

    @staticmethod
    def montrer(objets, oui=True):
        for ob in objets if isinstance(objets, (list, tuple)) else [objets]:
            if ob:
                ob.hide_render = not oui
