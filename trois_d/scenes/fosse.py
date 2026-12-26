"""Et si on empilait des tours Eiffel dans la fosse des Mariannes ? 33 tours à la vraie échelle, et il manque encore 45 mètres."""
import math
import os
import random

from ..base import entre, lisse, part, pi
from .. import decor_eiffel as T
from .. import decor_paris as P

EPISODE = {
    "titre": "Et si on plongeait la tour Eiffel dans l'océan ?",
    "accroche": [("LA TOUR EIFFEL", 1), ("AU FOND DE L'OCÉAN ?", 0)],
    "phrases": [
        {"voix": "Et si on plongeait la tour Eiffel dans la fosse des Mariannes ?", "plan": 0, "rouge": ["eiffel", "mariannes"]},
        {"voix": "Une seule ? Elle disparaît. Alors, on en empile !", "plan": 1, "rouge": ["disparaît", "empile"]},
        {"voix": "Au bout de trois tours, il fait nuit noire.", "plan": 2, "rouge": ["trois", "nuit", "noire"]},
        {"voix": "À la douzième, tu es aussi profond que le Titanic.", "plan": 3, "rouge": ["douzième", "titanic"]},
        {"voix": "À la vingt-sixième, il y a encore des poissons.", "plan": 4, "rouge": ["vingt-sixième", "poissons"]},
        {"voix": "Sauf que l'eau t'écrase : presque une tonne sur chaque ongle !", "plan": 5, "rouge": ["écrase", "tonne", "ongle"]},
        {"voix": "Pourtant, en 1962, deux Français plongent à 9 545 mètres.", "plan": 6, "rouge": ["1962", "9", "545"]},
        {"voix": "Enfin, le fond : 33 tours Eiffel, l'une sur l'autre.", "plan": 7, "rouge": ["fond", "33"]},
        {"voix": "Et la plus haute ? Encore sous l'eau !", "plan": 8, "rouge": ["sous", "l'eau"]},
        {"voix": "Toi, tu descendrais jusqu'où ?", "plan": 9, "rouge": ["où"]},
    ],
    "description": "Le point le plus profond de l'océan, dans la fosse des Mariannes, est à environ 10 935 mètres. La tour Eiffel mesure 330 mètres : "
                   "33 tours empilées font 10 890 mètres, il manque encore 45 mètres d'eau. En chemin : l'obscurité totale vers 1 000 mètres, "
                   "la profondeur de l'épave du Titanic (environ 3 800 mètres), le poisson le plus profond jamais filmé (8 336 mètres, record annoncé en 2023), et le record "
                   "du bathyscaphe français Archimède : 9 545 mètres le 25 juillet 1962, dans la fosse des Kouriles, avec Henri-Germain Delauze, "
                   "le lieutenant O'Byrne et le professeur Tadayoshi Sasaki. Et toi, tu descendrais jusqu'où ?\n\n"
                   "Animation 3D, situation imaginaire : les profondeurs et la hauteur des tours sont réelles. Le relief, la nacelle, l'épave et le bathyscaphe "
                   "sont schématiques, les poissons sont agrandis, et l'épave du Titanic se trouve en réalité dans l'Atlantique.",
    "hashtags": ["#TourEiffel", "#Océan", "#FosseDesMariannes", "#Abysses", "#3D"],
    "sources": ["Fosse des Mariannes, 10 935 m (à 6 m près), étude de 2021 : repository.library.noaa.gov/view/noaa/33477 ; Royal Museums Greenwich : rmg.co.uk",
                "Tour Eiffel, 330 m : Société d'exploitation de la tour Eiffel, dossier de presse 2024, sete.toureiffel.paris",
                "Lumière, pression (1 bar tous les 10 m) : Nausicaá, nausicaa.fr",
                "Poisson filmé à 8 336 m : Natural History Museum, nhm.ac.uk",
                "Bathyscaphe Archimède, 9 545 m : La Cité de la Mer, dossier de presse de la Grande Galerie des engins et des hommes, citedelamer.com",
                "Épave du Titanic : Woods Hole Oceanographic Institution, whoi.edu"],
    "musique": "nuit-blanche.mp3",
}

FOND, HT, N = -10935.0, 330.0, 33
JOUR, MER = (1, .80, .58), (.42, .68, 1)
GAUCHE = [(-420, FOND), (-760, -10250), (-1050, -9300), (-1600, -8300), (-1900, -7200), (-2500, -6300), (-3100, -5300), (-9000, -4900)]
DROITE = [(380, FOND), (820, -10100), (1300, -9400), (1700, -8100), (2350, -7100), (2800, -6200), (3600, -5700), (9000, -5500)]


def base_tour(n):
    """Altitude du pied de la n-ième tour, comptée depuis la surface (1 = la plus haute)."""
    return FOND + HT * (N - n)


def _brume(B, m):
    """L'eau avale les objets lointains : la matière devient transparente avec la distance (réglée par plan)."""
    n, li = m.node_tree.nodes, m.node_tree.links
    sortie = next(x for x in n if x.type == "OUTPUT_MATERIAL")
    bsdf = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    cam, div, e, inv = n.new("ShaderNodeCameraData"), n.new("ShaderNodeMath"), n.new("ShaderNodeMath"), n.new("ShaderNodeMath")
    div.operation, e.operation, inv.operation = "DIVIDE", "EXPONENT", "MULTIPLY"
    inv.inputs[1].default_value = -1
    li.new(cam.outputs["View Distance"], div.inputs[0])
    li.new(div.outputs[0], inv.inputs[0])
    li.new(inv.outputs[0], e.inputs[0])
    tr, mix = n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeMixShader")
    li.new(e.outputs[0], mix.inputs[0])
    li.new(tr.outputs[0], mix.inputs[1])
    li.new(bsdf.outputs[0], mix.inputs[2])
    li.new(mix.outputs[0], sortie.inputs["Surface"])
    div.inputs[1].default_value = 1e6
    B.obj.setdefault("brumes", []).append(div)
    return m


def _nacelle(B):
    """Cage de laiton : on y voit le pion rouge. Origine au plancher."""
    o = B.mailles("nacelle")
    o.anneau(0, 0, 0, 1.25, -.28, 0, 0, 2 * pi, B.LAITON, ro1=1.45, seg=32)
    for k in range(6):
        a = pi * k / 3 + pi / 6
        pts = [(1.42 * math.cos(t) ** .8 * math.cos(a), 1.42 * math.cos(t) ** .8 * math.sin(a), 2.75 * math.sin(t)) for t in [pi / 2 * i / 9 for i in range(9)]]
        for p, q in zip(pts, pts[1:]):
            T.poutre(o, p, q, .05, B.LAITON)
    for z, r in ((.03, 1.45), (1.05, 1.40)):
        o.anneau(0, 0, r - .06, r + .06, z, z + .11, 0, 2 * pi, B.LAITON, seg=36)
    o.anneau(0, 0, 0, .55, 2.6, 2.85, 0, 2 * pi, B.LAITON, ro1=.4, seg=20)
    o.anneau(0, 0, 0, .2, 2.85, 3.2, 0, 2 * pi, B.LAITON, seg=12)
    o.anneau(0, 0, 0, .26, 2.42, 2.6, 0, 2 * pi, B.obj["phare"], seg=12)
    o.anneau(0, 0, 0, .045, 3.2, 90, 0, 2 * pi, B.ACIER, seg=6)
    return o.fin()


def _poisson(B):
    rose = B.matiere("poisson", (.85, .50, .48), .35)
    o = B.mailles("poisson")
    o.tube([(-1, .04), (-.55, .22), (0, .62), (.45, 1), (.72, .95), (.9, .55), (.96, .02)], .26, m=rose, seg=18)
    for s in (-1, 1):
        o.face([(.45, s * .22, -.05), (.1, s * .62, -.12), (-.05, s * .5, -.12), (.2, s * .2, -.08)], None, rose)
        o.anneau(.72, s * .2, 0, .05, .06, .13, 0, 2 * pi, B.NOIR, seg=10)
    o.face([(.3, 0, .2), (-.3, 0, .34), (-1.05, 0, .16), (-1.0, 0, 0)], None, rose)
    o.face([(.2, 0, -.2), (-1.0, 0, 0), (-1.05, 0, -.16), (-.3, 0, -.3)], None, rose)
    ob = o.fin(lisser=True)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002)      # sommets soudés : corps lisse
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def _epave(B):
    """Avant d'un paquebot, posé sur le sable, cassure rouge (schématique)."""
    noir = _brume(B, B.matiere("tole", (.10, .075, .065), .8))
    blanc = _brume(B, B.matiere("roof", (.42, .40, .36), .8))
    rouille = _brume(B, B.matiere("rouille", (.30, .11, .045), .9))
    o = B.mailles("epave")
    st = [(-60, 1), (-20, 1), (20, .96), (45, .72), (62, .36), (72, .03)]
    for (xa, fa), (xb, fb) in zip(st, st[1:]):
        for s in (-1, 1):
            a = [(xa, s * 9 * fa, 0), (xb - 2 * (xb > 60), s * 9 * fb, 0), (xb, s * 14 * fb, 17), (xa, s * 14 * fa, 17)]
            o.face(a if s < 0 else a[::-1], None, noir)
            a = [(xa, s * 14.05 * fa, 15), (xb, s * 14.05 * fb, 15), (xb, s * 14.05 * fb, 17.6), (xa, s * 14.05 * fa, 17.6)]
            o.face(a if s < 0 else a[::-1], None, rouille)
            for k in range(5):
                x = xa + (xb - xa) * (k + .5) / 5
                y = s * 13.2 * entre(fa, fb, (k + .5) / 5)
                if xb < 60:
                    o.boite(x - .5, x + .5, min(y, y + s * .5), max(y, y + s * .5), 11.5, 12.5, B.NOIR)
        o.face([(xa, -14 * fa, 17), (xb, -14 * fb, 17), (xb, 14 * fb, 17), (xa, 14 * fa, 17)], None, rouille)
    o.face([(-60, -9, 0), (-60, -14, 17), (-60, 14, 17), (-60, 9, 0)], None, B.ROUGE)
    for x0, x1, y, a, b in ((-60, 18, 12, 17, 20.5), (-60, 14, 11, 20.5, 24), (-56, 10, 10, 24, 27)):
        o.boite(x0, x1, -y, y, a, b, blanc)
        o.boite(x0 - .05, x0, -y, y, a, b, B.ROUGE)
        for k in range(int((x1 - x0) / 3.2)):
            o.boite(x0 + 1 + 3.2 * k, x0 + 2.6 + 3.2 * k, -y - .06, -y, a + .9, b - .8, B.NOIR)
    for x in (-42, -12):
        o.anneau(x, 0, 2.6, 3.6, 27, 41, 0, 2 * pi, rouille, seg=20)
    T.poutre(o, (38, 0, 17), (14, 0, 38), .5, rouille)
    return o.fin()


def _bathyscaphe(B):
    """22,10 m de long, 5 m de large ; sphère d'équipage de 2,10 m, ouverte en rouge (schématique)."""
    coque = B.matiere("coque_blanche", (.74, .72, .66), .4)
    jaune = B.matiere("bande", (.80, .46, .05), .5)
    o = B.mailles("bathyscaphe")
    o.tube([(-11, .25), (-10, .62), (-7.5, .95), (-4, 1), (7, 1), (9.5, .82), (10.7, .5), (11.05, .05)], 2.5, m=coque, z=5.2, seg=40)
    o.tube([(-4.4, 1.012), (-3.4, 1.012)], 2.5, m=jaune, z=5.2, seg=40)
    o.tube([(5.6, 1.012), (6.6, 1.012)], 2.5, m=jaune, z=5.2, seg=40)
    o.boite(-2.2, 2.6, -1.0, 1.0, 7.4, 9.1, coque)
    o.boite(-10.8, -8.2, -.12, .12, 6.4, 9.0, jaune)
    for s in (-1, 1):
        y0, y1 = sorted((s * 1.7, s * 3.4))
        o.boite(-9.8, -8.0, y0, y1, 5.1, 5.25, jaune)
        o.tube([(-6.8, .4), (-6.6, 1), (-6.1, 1), (-6.0, .4)], .75, m=B.LAITON, y=s * 2.9, z=5.2, seg=18)
    # sphère : moitié arrière, bord tranché rouge
    r, c, n = 1.45, 1.35, 12
    for i in range(n):
        t0, t1 = -pi / 2 + pi * i / n, -pi / 2 + pi * (i + 1) / n
        o.anneau(0, 0, (r - .16) * math.cos(t0) + 1e-3, r * math.cos(t0) + 2e-3, c + r * math.sin(t0), c + r * math.sin(t1), 0, pi, coque, coupe=B.ROUGE,
                 ro1=r * math.cos(t1) + 2e-3, ri1=(r - .16) * math.cos(t1) + 1e-3, seg=40)
    o.anneau(0, 0, 0, 1.12, .52, .6, 0, 2 * pi, B.BOIS, seg=30)
    for x in (-3.2, 3.2):
        o.anneau(x, -.6, 0, .26, 2.1, 2.7, 0, 2 * pi, B.obj["phare"], seg=14)
    return o.fin()


def _relief(B):
    """La fosse, tranchée en rouge au premier plan (y = 0), versants derrière."""
    roche = _brume(B, B.matiere("roche", (.105, .115, .15), .95))
    o = B.mailles("fosse")
    rnd = random.Random(33)
    ys = [0, 90, 220, 420, 700, 1100, 1700, 2600]
    for prof, s in ((GAUCHE, -1), (DROITE, 1)):
        fin = [prof[0]]
        for (xa, za), (xb, zb) in zip(prof, prof[1:]):
            for k in range(1, 6):
                t = k / 5
                fin.append((entre(xa, xb, t) + (rnd.uniform(-70, 70) if k < 5 else 0), entre(za, zb, t) + (rnd.uniform(-45, 45) if k < 5 else 0)))
        gr = [[(x + rnd.uniform(-60, 60) * (j > 0) - s * y * .02, y, z + (rnd.uniform(-80, 80) + y * .05) * (j > 0) * (i > 0)) for j, y in enumerate(ys)] for i, (x, z) in enumerate(fin)]
        for a, b in zip(gr, gr[1:]):
            for j in range(len(ys) - 1):
                f = [a[j], b[j], b[j + 1], a[j + 1]]
                o.face(f if s > 0 else f[::-1], None, roche)
            f = [(a[0][0], 0, -12500), (b[0][0], 0, -12500), b[0], a[0]]
            o.face(f if s > 0 else f[::-1], None, B.ROUGE)
    o.face([(-420, 0, -12500), (380, 0, -12500), (380, 0, FOND), (-420, 0, FOND)], None, B.ROUGE)
    o.face([(-900, 0, FOND), (900, 0, FOND), (900, 2600, FOND), (-900, 2600, FOND)], None, B.obj["vase"])
    return o.fin()


YS = 300                               # la pile est derrière le plan de coupe


def construire(B):
    random.seed(10935)
    B.cam.data.clip_end = 60000
    B.S.cycles.transparent_max_bounces = 32
    B.obj["phare"] = B.matiere("phare", (1, .80, .5), lueur=14)
    B.obj["vase"] = _brume(B, B.matiere("vase", (.30, .25, .19), .95))
    ferm = _brume(B, B.matiere("fer_mer", (.40, .23, .13), .55))
    for nom in ("dalle_fer", "vitre_tour"):
        m = B.matiere(nom, (.20, .12, .075) if nom == "dalle_fer" else (.50, .19, .05), .7, lueur=0 if nom == "dalle_fer" else 1.0)
        _brume(B, m)
    morceaux = T.tour(B, ferm) + [T.sommet(B, moderne=True, m=ferm), T.cabine(B, ferm)]
    # une seule tour = un seul maillage, recopié 33 fois
    import bpy
    for m in morceaux:
        m.select_set(True)
    bpy.context.view_layer.objects.active = morceaux[0]
    bpy.ops.object.join()
    modele = bpy.context.view_layer.objects.active
    modele.hide_render = True
    B.obj["tours"] = [P.copie(B, modele, (0, YS, base_tour(n))) for n in range(1, N + 1)]
    B.obj["seule"] = P.copie(B, modele, (0, 0, 0))
    B.obj["relief"] = _relief(B)
    # mer vue du dessus, écume, puis surface en tranche vue de dessous
    o = B.mailles("mer")
    o.face([(-20000, -20000, 0), (20000, -20000, 0), (20000, 20000, 0), (-20000, 20000, 0)], None, B.EAU)
    B.obj["mer"] = o.fin()
    ecume = B.matiere("ecume", (.75, .80, .82), .9)
    o = B.mailles("ecume")
    rnd = random.Random(5)
    for i in range(1500):
        a, r = rnd.uniform(0, 2 * pi), 1 + abs(rnd.gauss(0, .16)) - .05
        x, y, d = r * math.cos(a), r * math.sin(a), rnd.uniform(.006, .026) / r ** 3
        n = rnd.randint(5, 8)
        o.face([(x + d * rnd.uniform(.6, 1.3) * math.cos(2 * pi * j / n), y + d * rnd.uniform(.6, 1.3) * math.sin(2 * pi * j / n), 0) for j in range(n)], None, ecume)
    for i in range(170):                # gouttes projetées
        a, r = rnd.uniform(0, 2 * pi), 1 + abs(rnd.gauss(0, .1))
        zz, d = rnd.uniform(.01, .16), rnd.uniform(.002, .005)
        o.anneau(r * math.cos(a), r * math.sin(a), 0, d, zz, zz + d, 0, 2 * pi, ecume, ro1=d * .4, seg=6)
    B.obj["ecume"] = o.fin()
    surf = _brume(B, B.matiere("surface", (.035, .16, .34), .3, lueur=.6))
    o = B.mailles("surface")
    o.boite(-9000, 9000, 0, 2600, -.5, .5, surf)
    B.obj["surface"] = o.fin()
    # la nacelle et ses compagnons de route
    B.obj["nacelle"] = _nacelle(B)
    B.obj["toi"] = B.pion(0, 0, 0, B.ROUGE)
    f = _poisson(B)
    f.hide_render = True
    B.obj["poissons"] = [P.copie(B, f, (0, 0, 0), k=random.uniform(.75, 1.25)) for _ in range(12)]
    B.obj["trajets"] = [(random.uniform(-3.4, 3.4), random.uniform(-3.8, 2.4), random.uniform(-2.2, 5.6), random.choice((-1, 1)), random.uniform(1.2, 2.6), random.uniform(0, 6)) for _ in range(12)]
    # corniche et épave
    o = B.mailles("corniche")
    rnd = random.Random(12)
    xs, ys = [-420 + 35 * i for i in range(25)], [34, 60, 95, 140, 200, 280]
    g = [[(x, y, (rnd.uniform(-1.6, 1.6) if 0 < j else 0) + max(0, y - 150) * .16) for j, y in enumerate(ys)] for x in xs]
    for a, b in zip(g, g[1:]):
        for j in range(len(ys) - 1):
            o.face([a[j], b[j], b[j + 1], a[j + 1]], None, B.obj["vase"])
        o.face([(a[0][0], 34, -160), (b[0][0], 34, -160), b[0], a[0]], None, B.ROUGE)
    B.obj["corniche"] = o.fin()
    B.obj["epave"] = _epave(B)
    B.obj["archimede"] = _bathyscaphe(B)
    B.obj["equipage"] = [B.pion(0, 0, 0, m, 1.25) for m in (B.MARINE, B.IVOIRE, B.MARINE)]
    # le poids d'une tonne
    fonte = B.matiere("fonte", (.035, .036, .04), .45, metal=.6)
    o = B.mailles("poids")
    b, t = [(-1.35, -1.35), (1.35, -1.35), (1.35, 1.35), (-1.35, 1.35)], [(-.85, -.85), (.85, -.85), (.85, .85), (-.85, .85)]
    for i in range(4):
        j = (i + 1) % 4
        o.face([(*b[i], 0), (*b[j], 0), (*t[j], 1.9), (*t[i], 1.9)], None, fonte)
    o.face([(*p, 1.9) for p in t], None, fonte)
    o.face([(*p, 0) for p in b[::-1]], None, fonte)
    for i in range(12):
        a0, a1 = pi * i / 12, pi * (i + 1) / 12
        T.poutre(o, (.5 * math.cos(a0), 0, 1.85 + .55 * math.sin(a0)), (.5 * math.cos(a1), 0, 1.85 + .55 * math.sin(a1)), .1, fonte)
    B.obj["poids"] = o.fin()
    cu = bpy.data.curves.new("tonne", "FONT")
    cu.body, cu.size, cu.extrude, cu.align_x = "1 T", 1.2, .03, "CENTER"
    cu.font = bpy.data.fonts.load(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "fonts", "Inter-900.ttf"))
    cu.materials.append(B.IVOIRE)
    tx = bpy.data.objects.new("tonne", cu)
    B.S.collection.objects.link(tx)
    tx.parent, tx.location, tx.rotation_euler = B.obj["poids"], (0, -1.24, .52), (pi / 2 - .257, 0, 0)
    B.obj["tonne"] = tx
    # neige marine : donne la vitesse de la descente
    neige = B.matiere("neige_marine", (.55, .65, .75), .9, lueur=.35)
    o = B.mailles("neige")
    for i in range(1500):
        x, y, z, d = random.uniform(-45, 45), random.uniform(-60, 50), random.uniform(-90, 90), random.uniform(.015, .05)
        o.face([(x - d, y, z), (x, y, z - d), (x + d, y, z), (x, y, z + d)], None, neige)
    B.obj["neige"] = o.fin()
    # petit bateau, au-dessus de la dernière tour
    o = B.mailles("barque")
    o.tube([(-7, .8), (3, 1), (6, .6), (8, .03)], 2.1, m=B.IVOIRE, a0=pi, a1=2 * pi, z=1.2, seg=24)
    o.boite(-7, 5.5, -1.7, 1.7, 1.0, 1.2, B.BOIS)
    o.boite(-4, 0, -1.3, 1.3, 1.2, 3.6, B.MARINE)
    o.boite(-4.3, .4, -1.5, 1.5, 3.6, 3.8, B.IVOIRE)
    B.obj["barque"] = [o.fin(), B.pion(0, 0, 0, B.NOIR), B.pion(0, 0, 0, B.IVOIRE)]
    for k in ("lampe_a", "lampe_b", "lampe_c"):
        B.obj[k] = B.lampe((0, 0, 0), 0, (1, .78, .5), .5)


def _pose(ob, x, y, z, rot=(0, 0, 0), k=(1, 1, 1)):
    ob.location, ob.rotation_euler, ob.scale, ob.hide_render = (x, y, z), rot, k, False


def _lampe(B, nom, pos, e, c=(1, .78, .5)):
    ob = B.obj[nom]
    ob.location, ob.data.energy, ob.data.color = pos, e, c


def _cage(B, x, y, z, ecrase=0):
    """La nacelle et toi dedans ; ecrase = 0 à 1."""
    k = (1 + .22 * ecrase, 1 + .22 * ecrase, 1 - .38 * ecrase)
    _pose(B.obj["nacelle"], x, y, z, k=k)
    _pose(B.obj["toi"], x, y, z + .01, k=(1 + .30 * ecrase, 1 + .30 * ecrase, 1 - .42 * ecrase))


def _neige(B, x, y, z):
    _pose(B.obj["neige"], x, y, z)


def etat(B, plan, u):
    ob = B.obj
    k = lisse(u)
    B.montrer(ob["tours"], False)
    B.montrer([ob[c] for c in ("seule", "relief", "mer", "ecume", "surface", "nacelle", "toi", "corniche", "epave", "archimede", "poids", "tonne", "neige")], False)
    B.montrer(ob["poissons"] + ob["equipage"] + ob["barque"], False)
    for c in ("lampe_a", "lampe_b", "lampe_c"):
        ob[c].data.energy = 0
    B.soleil.data.color = MER
    B.contre.data.energy = .5
    brume = 1e6
    dy, ky = 0, 1                       # position et profondeur de la surface vue de dessous
    e = []

    def tours(*n):
        for i in n:
            _pose(ob["tours"][i - 1], 0, YS, base_tour(i))
    if plan in (0, 9):                  # l'eau monte vers le balcon ; à la fin la même image, à l'envers
        q = u if plan == 0 else 1 - u
        h = entre(150, 1.7, 1 - (1 - q) ** 1.7)        # hauteur du balcon au-dessus de l'eau
        z = h - T.PLATEAU
        pen = .018 * math.sin(q * 7)
        _pose(ob["seule"], 0, 0, z, (0, 0, 0))
        _pose(ob["toi"], -3.2 + .5 * math.sin(q * 6), -7.1, h, (pen, 0, 0))
        B.montrer(ob["mer"], True)
        r = max(9.5, T.demi(T.PLATEAU - h)[0] + 3)
        _pose(ob["ecume"], 0, 0, .02, (0, 0, q * .5), (r, r, 9 + 5 * abs(math.sin(q * 11))))
        B.soleil.data.color = JOUR
        B.soleil_vers((56, 0, -38), 2.7)
        kk = lisse(q)
        _lampe(B, "lampe_a", (-6.5, -10.5, h + 3), 420)
        B.camera((entre(-8.0, -11.5, kk), entre(-16.5, -21, kk), h + entre(9.5, 6.5, kk)), (entre(-3.2, -1.2, kk), entre(-6.4, -5, kk), h + entre(-1.6, .4, kk)), entre(30, 34, kk), flou=.2)
    elif plan == 1:                     # une tour sombre, puis la pile monte vers nous
        brume = 2100
        B.montrer(ob["surface"], True)
        dy, ky = -4000, 5
        if u < .60:
            v = u / .60
            _pose(ob["seule"], 0, YS, entre(-340, -1950, v ** 1.5), (.0, .10 * math.sin(v * 5), 0))
        else:
            for i, n in enumerate((6, 5, 4, 3, 2, 1)):
                v = (u - .56 - .06 * i) / .12
                if v > 0:
                    v = min(1, v)
                    _pose(ob["tours"][n - 1], 0, YS, base_tour(n) + 1500 * (1 - v) ** 2)
            tours(7, 8)
        B.soleil_vers((42, 0, -30), 9)
        B.contre.data.energy = 2.5
        z = entre(-420, -900, part(u, .1, .6))
        B.camera((entre(-260, 160, u), YS - entre(1250, 1750, k), z + 60), (0, YS, z), 34, flou=0)
        if .06 < u < .46:
            e.append(("330 M", (0, YS, entre(-340, -1950, (u / .60) ** 1.5) + 330), "h"))
    elif plan == 2:                     # la lumière s'éteint
        brume = 260
        tours(2, 3, 4)
        z = base_tour(3) + entre(150, 60, u)
        x, y = -10, YS - 47
        _cage(B, x, y, z)
        _neige(B, 0, y, base_tour(3) + 100)
        nuit = part(u, .35, .85)
        B.soleil_vers((30, 0, -30), entre(5.5, .12, nuit))
        B.contre.data.energy = entre(.8, .05, nuit)
        _lampe(B, "lampe_a", (x + 1, y - 2.6, z + 2.6), entre(60, 260, nuit))
        _lampe(B, "lampe_b", (x + 3, y + 9, z + 3), entre(0, 2200, nuit))
        B.camera((x - entre(5, 3, k), y - entre(13, 10, k), z + entre(6.5, 3.2, k)), (x + 1.6, y + 1, z + entre(.2, 1.1, k)), 30, flou=.25)
        if u > .5:
            e.append(("1 000 MÈTRES", (x, y, z + 3), "h"))
    elif plan == 3:                     # la corniche et l'épave
        brume = 420
        tours(11, 12, 13)
        sol = -3835
        _pose(ob["corniche"], 0, YS, sol)
        _pose(ob["epave"], -44, YS + 120, sol - 1.5, (.05, .035, -.62))
        z = entre(sol + 62, sol + 24, k)
        x, y = -15, YS - 14
        _cage(B, x, y, z)
        _neige(B, 0, y, sol + 40)
        B.soleil_vers((40, 0, -35), .55)
        B.contre.data.energy = .15
        _lampe(B, "lampe_a", (x + 1.5, y - 3, z + 2.8), 300)
        _lampe(B, "lampe_b", (-62, YS + 55, sol + 52), 120000, (.75, .88, 1))
        _lampe(B, "lampe_c", (-6, YS + 66, sol + 40), 50000)
        B.camera((x + entre(1.5, 3, k), y - entre(13, 16, k), z + entre(6.5, 5.2, k)), (x - entre(1.2, 1.8, k), y + 6, z - entre(1.8, .6, k)), entre(30, 26, k), flou=.1)
        if u > .4:
            e.append(("3 800 MÈTRES", (-36, YS + 115, sol + 38), "h"))
    elif plan in (4, 5):                # les poissons, puis la pression
        brume = 90
        tours(25, 26)
        x, y = -2.5, YS - 14.5
        z = -8336 + (entre(5.5, 1, u) if plan == 4 else entre(1, -1.5, u))
        coup = 0
        if plan == 5:
            v = part(u, .22, .36)
            coup = part(u, .34, .40) * (1 + .22 * math.exp(-9 * max(0, u - .4)) * math.sin((u - .4) * 70))
            _pose(ob["poids"], x, y, z + entre(16, 3.05 * (1 - .38 * coup), v ** 2))
            ob["tonne"].hide_render = False
        _cage(B, x, y, z, coup)
        _neige(B, 0, y, -8336)
        for f, (fx, fy, fz, s, vit, ph) in zip(ob["poissons"], ob["trajets"]):
            t = u * 1.0 + (1.0 if plan == 5 else 0)
            px = fx + s * vit * (t - .5) * 1.7
            if plan == 5:
                fy, fz = fy + 5 + 0 * fz, fz + 1
            elif abs(fy) < 1.9:         # jamais à travers la nacelle
                fy = 2.6 if fy > 0 else -2.4
            if plan == 4 and fy < 0 and -.8 < fz < 3.6:      # ni devant le pion
                fz += 4.4
            _pose(f, x + px, y + fy, -8335 + fz + .15 * math.sin(t * 5 + ph), (0, .08 * math.sin(t * 5 + ph), (0 if s > 0 else pi) + .22 * math.sin(t * 13 + ph)), f.scale[:])
        B.soleil_vers((45, 0, -25), .35)
        B.contre.data.energy = .12
        _lampe(B, "lampe_a", (x + 3.4, y - 6, z + 4), 900)
        _lampe(B, "lampe_b", (x - 5, y + 4, z + 3), 1100, (.6, .8, 1))
        if plan == 4:
            B.camera((x + entre(5.5, 2.5, k), y - entre(12, 10.5, k), z + entre(.6, 2.4, k)), (x + .2, y + 1, z + entre(1.0, .9, k)), 28, flou=.25)
            if u > .35:
                e.append(("8 336 MÈTRES", (x, y, z + 3), "h"))
        else:
            B.camera((x - entre(1.5, 3.5, k), y - entre(10.5, 9.2, k), z + entre(3.0, 2.2, k)), (x, y, z + entre(.9, 1.7, part(u, .16, .4))), 29, flou=.25)
    elif plan == 6:                     # l'Archimède passe devant nous
        brume = 170
        tours(28, 29, 30)
        z = -9545 + entre(16, 0, part(u, 0, .9))
        x, y = 0, YS - 62
        _pose(ob["archimede"], x, y, z)
        for i, p in enumerate(ob["equipage"]):
            _pose(p, x - .72 + .72 * i, y + (.35 if i == 1 else .1), z + .6)
        nx, ny, nz = x - entre(4.4, 3.9, u), y - 5, -9545 + entre(6, -.4, k)
        _cage(B, nx, ny, nz)
        _neige(B, 0, y, -9545)
        B.soleil_vers((45, 0, -25), .5)
        B.contre.data.energy = .15
        _lampe(B, "lampe_a", (x + 1.5, y - 5, z + 1.9), 420)
        _lampe(B, "lampe_b", (x + 6, y - 14, z + 9), 7000, (.8, .9, 1))
        _lampe(B, "lampe_c", (nx + 1.5, ny - 2.5, nz + 2.5), 160)
        B.camera((x + entre(6, 1.5, k), y - entre(27, 19.5, k), z + entre(8, 3.0, k)), (x - entre(1.2, 1.5, k), y, z + entre(2.8, 2.0, k)), entre(28, 27, k), flou=.2)
        if .32 < u:
            e.append(("ARCHIMÈDE, 25 JUILLET 1962", (x + 1, y - 2.4, z + 6.2), "h"))
    elif plan == 7:                     # le fond, puis toute la pile
        q = part(u, .24, .92)
        brume = 10 ** entre(2.9, 5.6, q)
        tours(*range(1, N + 1))
        B.montrer([ob["relief"], ob["surface"]], True)
        x, y = -30, 215
        z = FOND + entre(9, .3, part(u, 0, .2))
        _cage(B, x, y, z)
        if q < .15:
            _neige(B, x, y, FOND + 20)
        d = 15 * (12600 / 15) ** q
        B.soleil_vers((48, 0, -32), entre(1.1, 5.6, q))
        _lampe(B, "lampe_a", (x + 2, y - 3.5, z + 3), 420)
        _lampe(B, "lampe_b", (x + 10, y + 22, FOND + 14), 60000)
        cz = min(-5500, FOND + .8 + d * .44)
        B.camera((x * (1 - q) - 8 * (1 - q) + d * .10 * q, y - d, entre(z + 3.4, cz + d * .02, min(1, q * 3))), (x * (1 - q), y, entre(z + .8, cz, min(1, q * 3))), entre(30, 35, q), flou=.12 * (1 - q))
        if u > .74:
            e.append(("33 TOURS", (0, YS, -4600), "d"))
            e.append(("10 935 MÈTRES", (0, YS, FOND), "g"))
    elif plan == 8:                     # la plus haute reste noyée
        brume = 700
        tours(1, 2)
        B.montrer(ob["surface"], True)
        bx = entre(-16, -4, u)
        for o, dx, dz in zip(ob["barque"], (0, 2.6, -5.4), (0, 1.2, 1.2)):
            _pose(o, bx + dx, YS - 34, .3 + dz + .15 * math.sin(u * 9), (0, 0, 0))
        z = entre(-96, -26, k)
        _cage(B, -17.5, YS - 128, z)
        dy, ky = YS - 31, 3
        B.soleil_vers((40, 0, -30), 5)
        B.contre.data.energy = 1
        _lampe(B, "lampe_a", (-15.5, YS - 132, z + 3), 700)
        _lampe(B, "lampe_b", (bx, YS - 45, 12), 5000)
        B.camera((entre(-50, -12, k), YS - entre(330, 165, k), entre(-150, -16, k)), (-3, YS, entre(-120, -47, k)), entre(32, 36, k), flou=0)
        if u > .5:
            e.append(("45 M D'EAU", (0, YS, -45), "d"))
    ob["surface"].location.y, ob["surface"].scale = dy, (1, ky, 1)
    for b in ob["brumes"]:
        b.inputs[1].default_value = brume
    return e
