"""Et si on faisait fondre la tour Eiffel ? 7 300 tonnes de fer : une flaque de 6 cm, un cube de 9,8 m, 105 g par Français."""
import math
import os
import random

from ..base import entre, lisse, part, pi
from .. import decor_eiffel as T
from .. import decor_opera as O
from .. import decor_paris as P
from . import appartement as A

EPISODE = {
    "titre": "Et si on faisait fondre la tour Eiffel ?",
    "accroche": [("ET SI ON FAISAIT FONDRE", 0), ("LA TOUR EIFFEL ?", 1)],
    "phrases": [
        {"voix": "Et si on faisait fondre la tour Eiffel ?", "plan": 0, "rouge": ["fondre", "eiffel"]},
        {"voix": "7 300 tonnes de fer qui coulent…", "plan": 1, "rouge": ["7", "300", "tonnes"]},
        {"voix": "Tu imagines un lac ?", "plan": 2, "rouge": ["lac"]},
        {"voix": "Raté : une flaque de 6 centimètres !", "plan": 3, "rouge": ["raté", "6", "centimètres"]},
        {"voix": "En un seul bloc ? Un cube de moins de 10 mètres.", "plan": 4, "rouge": ["cube", "10", "mètres"]},
        {"voix": "Car la tour, c'est surtout du vide.", "plan": 5, "rouge": ["vide"]},
        {"voix": "L'air autour pèse plus que son fer !", "plan": 6, "rouge": ["air", "plus"]},
        {"voix": "La vendre à la ferraille ? En 1925, un escroc l'a fait !", "plan": 7, "rouge": ["ferraille", "1925", "escroc"]},
        {"voix": "Il joue au fonctionnaire, encaisse… et file en Autriche.", "plan": 8, "rouge": ["encaisse", "autriche"]},
        {"voix": "Et si on partageait ? 105 grammes par Français : une mini tour chacun !", "plan": 9, "rouge": ["105", "grammes", "mini", "tour"]},
        {"voix": "Toi, tu en ferais quoi ?", "plan": 10, "rouge": ["quoi"]},
    ],
    "description": "La charpente de la tour Eiffel pèse 7 300 tonnes. Fondu, ce fer occuperait environ 935 m³ : étalé sur le carré de 125 mètres que forment ses pieds, "
                   "cela donne une couche de 6 centimètres, et en un seul bloc, un cube d'environ 9,8 mètres de côté. L'air contenu dans le cylindre qui entoure la tour (330 m de haut, "
                   "environ 177 m de diamètre) pèserait près de 9 700 tonnes, plus que ce fer. Partagé entre 69,1 millions d'habitants, il en resterait environ 105 grammes chacun. "
                   "Et en 1925, l'escroc Victor Lustig a vendu la tour à un ferrailleur en se faisant passer pour un haut fonctionnaire, avant de filer en Autriche. "
                   "Et toi, tu en ferais quoi ?\n\n"
                   "Animation 3D, situation imaginaire et calculs arrondis : la tour suit ses grandes dimensions réelles, le quartier, la fonte, la balance, la vente et les mini tours (agrandies) sont schématiques.",
    "hashtags": ["#EtSi", "#TourEiffel", "#Paris", "#Science", "#3D"],
    "sources": ["Société d'exploitation de la tour Eiffel, chiffres clés (7 300 t de charpente, 330 m, carré de 125 m) : toureiffel.paris/en/the-monument/key-figures",
                "Société d'exploitation de la tour Eiffel, « Who sold the Eiffel Tower? » : toureiffel.paris/en/news/history-and-culture/who-sold-eiffel-tower",
                "Smithsonian Magazine, « The Smoothest Con Man That Ever Lived » (1925, retour en Autriche) : smithsonianmag.com",
                "Insee, Bilan démographique 2025 : 69,1 millions d'habitants au 1er janvier 2026, insee.fr/fr/statistiques/8719824",
                "Calculs : fer 7,8 t/m³ ; air 1,2 kg/m³"],
    "musique": "explication.mp3",
}

JOUR, NUIT, SOIR = (1, .77, .53), (.55, .68, 1), (1, .58, .34)
SOL = .15                                  # allée du Champ-de-Mars
VOL = 7300 / 7.8                           # m³ de fer
COTE = 125.0
BX, BY, BZ = 0.0, -324.0, 4.05             # balance : pied, hauteur du fléau
KM = 1 / 200                               # maquette sur la balance
VX, VY = 6.0, -325.0                       # la vente


def _braise(B):
    """Fer dont la base chauffe : la lueur s'arrête à l'altitude de B.obj['chaleur']."""
    m = B.matiere("fer_chaud", (.30, .165, .085), .55)
    n, li = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    g, sx, v, s, k, ra = (n.new("ShaderNode" + t) for t in ("NewGeometry", "SeparateXYZ", "Value", "Math", "Math", "ValToRGB"))
    li.new(g.outputs["Position"], sx.inputs[0])
    s.operation, k.operation = "SUBTRACT", "MULTIPLY"
    li.new(v.outputs[0], s.inputs[0])
    li.new(sx.outputs["Z"], s.inputs[1])
    li.new(s.outputs[0], k.inputs[0])
    k.inputs[1].default_value, k.use_clamp = 1 / 80, True
    cr = ra.color_ramp
    cr.elements[0].position, cr.elements[0].color = 0, (0, 0, 0, 1)
    cr.elements[1].position, cr.elements[1].color = 1, (1, .30, .012, 1)
    for p, c in ((.30, (.35, .012, 0, 1)), (.65, (.80, .07, .001, 1))):
        cr.elements.new(p).color = c
    li.new(k.outputs[0], ra.inputs[0])
    li.new(ra.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = .85
    B.obj["chaleur"] = v.outputs[0]
    return m


def _lave(B):
    """Fer liquide : veines jaunes, croûte rouge sombre ; coule avec B.obj['coule']."""
    m = B.matiere("fer_liquide", (.08, .02, .01), .35)
    n, li = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    g, d, ns, ra, v = (n.new("ShaderNode" + t) for t in ("NewGeometry", "VectorMath", "TexNoise", "ValToRGB", "CombineXYZ"))
    li.new(g.outputs["Position"], d.inputs[0])
    li.new(v.outputs[0], d.inputs[1])
    li.new(d.outputs[0], ns.inputs["Vector"])
    for k, x in {"Scale": .11, "Detail": 7, "Roughness": .62, "Distortion": 1.4}.items():
        ns.inputs[k].default_value = x
    li.new(ns.outputs[0], ra.inputs[0])
    cr = ra.color_ramp
    cr.elements[0].position, cr.elements[0].color = .34, (.10, .004, 0, 1)
    cr.elements[1].position, cr.elements[1].color = .66, (1, .40, .03, 1)
    cr.elements.new(.48).color = (.95, .10, .004, 1)
    li.new(ra.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = .85
    B.obj["coule"] = v.inputs[2]
    return m


def _mini(B, m):
    """Mini tour Eiffel de 1 m (à l'échelle voulue avec scale), très légère."""
    o = B.mailles("mini")
    pr = [(0, .20, .085), (.17, .115, .058), (.35, .064, .040), (.62, .031, .031), (.87, .020, .020)]
    for (z0, e0, w0), (z1, e1, w1) in zip(pr, pr[1:]):
        for sx in (-1, 1):
            for sy in (-1, 1):
                def c(e, w, z):
                    i = max(0, e - w)
                    return [(sx * e, sy * e, z), (sx * i, sy * e, z), (sx * i, sy * i, z), (sx * e, sy * i, z)]
                a, b = c(e0, w0, z0), c(e1, w1, z1)
                for i in range(4):
                    j = (i + 1) % 4
                    o.face([a[i], a[j], b[j], b[i]], None, m)
    for z, e, h in ((.17, .115, .022), (.35, .066, .018), (.85, .026, .022)):
        o.boite(-e, e, -e, e, z, z + h, m)
    for k in range(4):                     # arches
        for i in range(8):
            t0, t1 = pi * i / 8, pi * (i + 1) / 8
            f = lambda t: ((.115 * math.cos(t), -.150 + .045 * math.sin(t), .03 + .115 * math.sin(t)))
            a, b = f(t0), f(t1)
            for _ in range(k):
                a, b = (-a[1], a[0], a[2]), (-b[1], b[0], b[2])
            T.poutre(o, a, b, .008, m)
    o.anneau(0, 0, 0, .014, .87, 1.0, 0, 2 * pi, m, ro1=.003, seg=8)
    return o.fin()


def _texte(B, corps, taille, m):
    import bpy
    cu = bpy.data.curves.new("texte", "FONT")
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = corps, taille, .012, "CENTER", "CENTER"
    cu.font = bpy.data.fonts.load(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "fonts", "Inter-900.ttf"))
    cu.materials.append(m)
    ob = bpy.data.objects.new("texte", cu)
    ob.rotation_euler = (pi / 2, 0, 0)
    B.S.collection.objects.link(ob)
    return ob


def _alpha(m, a):
    next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Alpha"].default_value = a


def construire(B):
    random.seed(7300)
    ob = B.obj
    B.cam.data.clip_end = 9000
    ob["ville"] = A._ville(B)
    chaud, lave = _braise(B), _lave(B)
    ob["tour"] = T.tour(B, chaud) + [T.sommet(B, moderne=True, m=chaud), T.cabine(B, chaud)]
    metal = B.matiere("fer_fige", (.40, .37, .36), .28, metal=1)
    # socles de pierre, qui restent quand la tour a fondu
    o = B.mailles("socles")
    for sx in (-1, 1):
        for sy in (-1, 1):
            o.boite(*sorted((sx * 35.5, sx * 64.5)), *sorted((sy * 35.5, sy * 64.5)), 0, 2.4, B.PIERRE)
    ob["socles"] = o.fin()
    # flaque liquide : disque irrégulier de rayon 1
    o = B.mailles("flaque")
    n, r = 120, random.Random(6)
    ph = [r.uniform(0, 6) for _ in range(5)]
    bord = [1 + .05 * math.sin(3 * t + ph[0]) + .04 * math.sin(7 * t + ph[1]) + .025 * math.sin(13 * t + ph[2]) for t in [2 * pi * i / n for i in range(n)]]
    for i in range(n):
        j = (i + 1) % n
        a, b = 2 * pi * i / n, 2 * pi * j / n
        p = lambda q, t, k, z: (q * k * math.cos(t), q * k * math.sin(t), z)
        for q0, q1, z0, z1 in ((0, .97, 1, 1), (.97, .99, 1, .7), (.99, 1, .7, 0)):
            o.face([p(q0, a, bord[i], z0), p(q1, a, bord[i], z1), p(q1, b, bord[j], z1), p(q0, b, bord[j], z0)], None, lave)
    ob["flaque"] = o.fin()
    # gouttes
    o = B.mailles("goutte")
    for i in range(6):
        t0, t1 = -pi / 2 + pi * i / 6, -pi / 2 + pi * (i + 1) / 6
        o.anneau(0, 0, 0, .7 * math.cos(t0) + 1e-3, 1.5 * math.sin(t0), 1.5 * math.sin(t1), 0, 2 * pi, lave, ro1=.7 * math.cos(t1) + 1e-3, seg=10)
    g = o.fin(lisser=True)
    ob["gouttes"] = []
    for i in range(110):
        q = g if i == 0 else P.copie(B, g, (0, 0, 0))
        s = random.choice((-1, 1)), random.choice((-1, 1))
        t = random.uniform(-60, 60)
        x, y = (t, s[1] * random.uniform(28, 58)) if i % 2 else (s[0] * random.uniform(28, 58), t)
        ob["gouttes"].append((q, x, y, random.uniform(25, 60), random.random(), random.uniform(.8, 1.3)))
    # plaque de 6 cm qui devient un cube (même volume), tranche rouge
    o = B.mailles("plaque")
    o.boite(-.5, .5, -.5, .5, 0, 1, metal)
    o.face([(-.5, -.5005, 0), (.5, -.5005, 0), (.5, -.5005, 1), (-.5, -.5005, 1)], None, B.ROUGE)
    ob["plaque"] = o.fin()
    # règle graduée
    o = B.mailles("regle")
    o.boite(-.022, .022, -.006, .006, 0, .30, B.IVOIRE)
    for i in range(31):
        w = .020 if i % 5 == 0 else .011
        o.boite(-.022, -.022 + w * 1.5, -.0075, -.006, .01 * i - .0008, .01 * i + .0008, B.NOIR)
    ob["regle"] = o.fin()
    ob["barque"], ob["rame"] = O.barque(B), O.rame(B)
    # balance : colonne fixe, fléau, deux plateaux
    o = B.mailles("colonne", (BX, BY, 0))
    o.anneau(BX, BY, 0, .85, SOL, SOL + .16, 0, 2 * pi, B.LAITON, ro1=.7, seg=36)
    o.anneau(BX, BY, 0, .5, SOL + .16, SOL + .32, 0, 2 * pi, B.LAITON, ro1=.2, seg=36)
    o.anneau(BX, BY, 0, .085, SOL + .3, BZ + .3, 0, 2 * pi, B.LAITON, ro1=.06, seg=20)
    o.anneau(BX, BY, 0, .13, BZ + .3, BZ + .5, 0, 2 * pi, B.LAITON, ro1=.02, seg=20)
    ob["colonne"] = o.fin()
    o = B.mailles("fleau", (BX, BY, BZ))
    T.poutre(o, (BX - 1.55, BY - .1, BZ), (BX + 1.55, BY - .1, BZ), .055, B.LAITON)
    T.poutre(o, (BX - 1.2, BY - .1, BZ), (BX, BY - .1, BZ + .24), .025, B.LAITON)
    T.poutre(o, (BX + 1.2, BY - .1, BZ), (BX, BY - .1, BZ + .24), .025, B.LAITON)
    ob["fleau"] = o.fin()
    ob["plateaux"] = []
    for s in (-1, 1):                      # origine = point d'accroche ; plateau 2,55 m plus bas
        o = B.mailles("plateau")
        for i in range(3):
            a = 2 * pi * i / 3 + pi / 6
            T.poutre(o, (0, 0, 0), (.60 * math.cos(a), .60 * math.sin(a), -2.55), .010, B.LAITON)
        o.anneau(0, 0, 0, .60, -2.60, -2.55, 0, 2 * pi, B.LAITON, ro1=.66, seg=40)
        ob["plateaux"].append(o.fin())
    ob["modele"] = [P.copie(B, x, (0, 0, 0), 0, KM) for x in ob["tour"]]
    verre = B.matiere("air", (.35, .68, 1), .05, lueur=.10)
    _alpha(verre, .22)
    cadre = B.matiere("air_bord", (.55, .82, 1), .2, lueur=.8)
    o = B.mailles("air")
    o.anneau(0, 0, 0, .442, 0, 1.65, 0, 2 * pi, verre, seg=56)
    for z in (0, 1.65):
        o.anneau(0, 0, .434, .450, z - .007, z + .007, 0, 2 * pi, cadre, seg=56)
    ob["air"] = o.fin()
    # ciel plein derrière la balance : le verre transparent grésille sur un fond vide
    ciel = B.matiere("ciel", (.0045, .0085, .026), 1, lueur=1)
    next(x for x in ciel.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0, 0, 0, 1)
    o = B.mailles("ciel")
    o.face([(-2500, 1050, -100), (2500, 1050, -100), (2500, 1050, 2600), (-2500, 1050, 2600)], None, ciel)
    ob["ciel"] = o.fin()
    # la vente : panneau, escroc, valise, poteau
    o = B.mailles("panneau")
    for x in (-1.5, 1.42):
        o.boite(x, x + .08, .02, .10, 0, 4.75, B.BOIS)
    o.boite(-1.75, 1.75, -.05, .02, 3.1, 4.8, B.IVOIRE)
    o.boite(-1.68, 1.68, -.06, -.05, 3.17, 4.73, B.ROUGE)
    ob["panneau"] = [o.fin(), _texte(B, "À VENDRE", .56, B.IVOIRE), _texte(B, "7 300 T DE FER", .30, B.IVOIRE)]
    ob["lustig"] = B.pion(0, 0, 0, B.NOIR)
    o = B.mailles("chapeau")
    o.anneau(0, 0, 0, .34, 0, .035, 0, 2 * pi, B.NOIR, seg=24)
    o.anneau(0, 0, 0, .2, .035, .42, 0, 2 * pi, B.NOIR, ro1=.22, seg=24)
    o.anneau(0, 0, 0, .208, .05, .12, 0, 2 * pi, B.LAITON, seg=24)
    ob["chapeau"] = o.fin()
    o = B.mailles("valise")
    o.boite(-.32, .32, -.11, .11, 0, .42, B.BOIS)
    for x in (-.22, .18):
        o.boite(x, x + .05, -.12, .12, -.005, .43, B.LAITON)
    o.boite(-.09, .09, -.02, .02, .42, .50, B.LAITON)
    ob["valise"] = o.fin()
    billet = B.matiere("billet", (.62, .72, .52), .8)
    o = B.mailles("billet")
    o.boite(-.10, .10, -.055, .055, 0, .004, billet)
    b0 = o.fin()
    ob["billets"] = [b0] + [P.copie(B, b0, (0, 0, 0)) for _ in range(25)]
    o = B.mailles("poteau")
    o.boite(-.05, .05, -.05, .05, 0, 3.0, B.BOIS)
    f = [(-.9, 2.3), (1.0, 2.3), (1.35, 2.6), (1.0, 2.9), (-.9, 2.9)]
    o.face([(x, -.10, z) for x, z in f], None, B.IVOIRE)
    o.face([(x, -.05, z) for x, z in f][::-1], None, B.IVOIRE)
    for (a, c), (b, d) in zip(f, f[1:] + f[:1]):
        o.face([(a, -.10, c), (a, -.05, c), (b, -.05, d), (b, -.10, d)], None, B.IVOIRE)
    ob["poteau"] = [o.fin(), _texte(B, "AUTRICHE", .33, B.MARINE)]
    # partage : pions et mini tours
    ob["mini"] = _mini(B, B.LAITON)
    ob["toi"] = B.pion(0, 0, 0, B.ROUGE)
    mod = [B.pion(0, 0, 0, c) for c in (B.IVOIRE, B.NOIR, B.MARINE, B.BOIS)]
    ob["gens"], ob["minis"] = [], []
    r = random.Random(69)
    for j in range(20):
        for i in range(-7, 8):
            if j == 0 and abs(i) < 2:
                continue
            x, y = i * 2.3 + (1.15 if j % 2 else 0) + r.uniform(-.15, .15), BY + 2.1 * j + r.uniform(-.12, .12)
            ob["gens"].append((P.copie(B, r.choice(mod), (x, y, SOL), 0, 1), x, y, r.uniform(0, 1)))
            ob["minis"].append((P.copie(B, ob["mini"], (x + .66, y - .5, SOL), r.uniform(-.3, .3), .9), x, y))
    B.montrer(mod, False)
    # lampes
    ob["feux"] = [B.lampe((x, y, 22), 0, (1, .34, .06), 9) for x, y in ((0, -72), (-72, 0), (72, 0), (0, 0))]
    ob["lampe"] = B.lampe((0, 0, 0), 0, (1, .72, .45), .3)
    ob["lampe2"] = B.lampe((0, 0, 0), 0, (.6, .78, 1), .4)


def _pose(o, x, y, z, rot=(0, 0, 0), k=1.0):
    o.location, o.rotation_euler = (x, y, z), rot
    o.scale = k if isinstance(k, tuple) else (k, k, k)
    o.hide_render = False


def _saut(u, n):
    return abs(math.sin(u * pi * n))


def _fonte(B, S, rayon, t, haut=1.6):
    """La tour s'enfonce de S mètres dans une flaque de fer liquide."""
    ob = B.obj
    for x in ob["tour"]:
        x.location.z = -S
        x.hide_render = S > 334
    ob["chaleur"].default_value = 74 + 6 * math.sin(t * 5)
    ob["coule"].default_value = t * 1.5
    if rayon > 1:
        _pose(ob["flaque"], 0, 0, 0, k=(rayon, rayon, haut))
    for g, x, y, h, p, v in ob["gouttes"]:
        e = T.demi(min(280, S + h))[0]
        q = (t * v * .55 + p) % 1
        z = h * (1 - q * q)
        sx, sy = max(-1, min(1, x / 60)) * e, max(-1, min(1, y / 60)) * e
        _pose(g, sx, sy, z, k=entre(.55, 1.15, q))
        g.hide_render = z < 1 or S > 285
    for i, l in enumerate(ob["feux"]):
        l.data.energy = 70000 * (1 + .15 * math.sin(t * 8 + i))


def etat(B, plan, u):
    ob, e = B.obj, []
    k = lisse(u)
    for x in ("flaque", "plaque", "regle", "barque", "rame", "colonne", "fleau", "air", "lustig", "chapeau", "valise", "toi", "mini"):
        ob[x].hide_render = True
    B.montrer([g[0] for g in ob["gouttes"]] + ob["plateaux"] + ob["modele"] + ob["panneau"] + ob["billets"] + ob["poteau"], False)
    B.montrer([g[0] for g in ob["gens"]] + [g[0] for g in ob["minis"]], plan == 9)
    for x in ob["tour"]:
        x.location.z = 0
        x.hide_render = plan in (3, 4, 9)
    B.montrer(ob["socles"], plan != 9)
    B.montrer(ob["ciel"], plan in (5, 6))
    ob["chaleur"].default_value = -500
    for l in ob["feux"] + [ob["lampe"], ob["lampe2"]]:
        l.data.energy = 0
    B.soleil.data.color = NUIT
    B.soleil_vers((55, 0, -35), 1.3)
    toi = ob["toi"]
    if plan in (0, 10):                 # la tour commence à fondre, tu es devant
        t = u * 2.4 if plan == 0 else -1.4 * (1 - u)
        S = entre(6, 62, u ** 1.5) if plan == 0 else 6 * part(u, .5, 1)
        _fonte(B, S, entre(66, 78, u) if plan == 0 else 66 * part(u, .3, 1), t)
        ob["chaleur"].default_value = 74 if plan == 0 else entre(-20, 74, part(u, .1, .95))
        if plan == 10:
            for l in ob["feux"]:
                l.data.energy *= part(u, .1, .95)
            for g in ob["gouttes"]:
                g[0].hide_render = g[0].hide_render or u < .55
        a = part(u, .25, .9) if plan == 0 else 0
        _pose(toi, 1.2 - .5 * a, BY - 1.5 * a, SOL + .22 * _saut(a, 3), k=1.25)
        ob["lampe"].location, ob["lampe"].data.energy = (3.5, BY - 6, 4.5), 330
        B.camera((entre(-1.0, -1.6, k), entre(-333.2, -335, k), 1.9) if plan == 0 else (-1.0, entre(-337, -333.2, k), 1.9), (.6, BY + 40, entre(21.0, 20.0, k) if plan == 0 else 21.0), 26, flou=.15)
    elif plan == 1:                     # le fer coule, tu recules
        _fonte(B, entre(95, 215, u), entre(74, 108, u), 3 + u * 2.6, 2.2)
        y = entre(-101, -127, lisse(u))
        _pose(toi, -20, y, SOL + .3 * _saut(u, 6), (.12, 0, 0), 1.35)
        ob["lampe"].location, ob["lampe"].data.energy = (-23, y - 7, 6), 500
        B.camera((entre(-25, -25.5, k), y - entre(9.5, 11, k), entre(3.6, 3.9, k)), (-3, -20, entre(28, 24, k)), 27, flou=.12)
        if u > .25:
            e.append(("7 300 TONNES", (0, -8, 40), "d"))
    elif plan == 2:                     # la barque est prête pour le lac
        _fonte(B, entre(232, 336, u), entre(104, 112, u), 6 + u * 2, 1.8)
        _pose(ob["barque"], 0, -128, SOL + .13, (0, .02 * math.sin(u * 14), .22))
        _pose(toi, -.45, -128.1, SOL + .10, (0, .06 * math.sin(u * 14), 0))
        _pose(ob["rame"], .35, -128.75, SOL + 1.35, (.25, .35 + .25 * math.sin(u * 14), 0))
        ob["lampe"].location, ob["lampe"].data.energy = (2.5, -133, 4), 260
        B.camera((entre(2.6, 1.7, k), entre(-136.6, -135.6, k), entre(2.2, 2.0, k)), (.1, -120, entre(3.4, 3.2, k)), 30, flou=.2)
    elif plan == 3:                     # 6 cm : à peine la base du pion
        B.soleil.data.color = JOUR
        B.soleil_vers((58, 0, -32), 3.0)
        s = COTE
        _pose(ob["plaque"], 0, 0, SOL, k=(s, s, VOL / s / s))
        y0 = -s / 2
        _pose(toi, 0, y0 + .42, SOL + .10 * _saut(u, 3) * (u < .35))
        _pose(ob["regle"], .55, y0 - .02, SOL)
        _pose(ob["barque"], -2.6, y0 + 1.9, SOL + .19, (0, .16, .5))
        ob["lampe"].location, ob["lampe"].data.energy = (1.6, y0 - 2.4, 2.4), 60
        q = part(u, .42, 1)
        B.camera((entre(1.15, 4.2, q), y0 - entre(2.35, 9.5, q), entre(.62, 4.6, q)), (entre(.22, -1.0, q), y0 + entre(.2, 9, q), entre(.62, .3, q)), entre(34, 30, q), flou=entre(.5, .2, q))
        if u < .62:
            e.append(("6 CM", (.55, y0 - .03, SOL + .06), "d"))
    elif plan == 4:                     # la plaque se ramasse en un cube
        B.soleil.data.color = JOUR
        B.soleil_vers((58, 0, -32), 3.2)
        c = VOL ** (1 / 3)
        q = part(u, .05, .62)
        s = COTE * (c / COTE) ** q
        _pose(ob["plaque"], 0, 0, SOL, k=(s, s, VOL / s / s))
        _pose(toi, 7.4, -8.4, SOL + (VOL / s / s if s / 2 > 8 else 0) + .25 * _saut(u, 5) * (u < .75))
        ob["lampe"].location, ob["lampe"].data.energy = (11, -15, 6), 420 * part(u, .55, .8)
        B.camera((entre(12, 9.5, k), entre(-27, -27, k), entre(6.5, 2.8, k)), (entre(2.6, 1.6, k), 0, entre(3.0, 4.6, k)), 34, flou=.2)
        if u > .66:
            e.append(("9,8 M DE CÔTÉ", (-c / 2 + 1, -c / 2, SOL + c), "h"))
    elif plan in (5, 6):                # la balance : le fer contre l'air
        ob["lampe"].location, ob["lampe"].data.energy = (3.2, BY - 4.2, 5.6), 520
        ob["lampe2"].location, ob["lampe2"].data.energy = (-3.0, BY - 3.0, 3.4), 520
        B.soleil_vers((55, 0, -35), 1.6)
        a = -.16 if plan == 5 else entre(-.16, .20, part(u, .22, .55)) + .05 * math.exp(-5 * max(0, u - .55)) * math.sin(26 * max(0, u - .55))
        _pose(ob["colonne"], BX, BY, 0)
        _pose(ob["fleau"], BX, BY, BZ, (0, a, 0))
        pts = [(BX + s * 1.5 * math.cos(a), BY - .1, BZ - s * 1.5 * math.sin(a)) for s in (-1, 1)]
        for p, o in zip(pts, ob["plateaux"]):
            _pose(o, *p)
        x, y, z = pts[0]
        for o in ob["modele"]:
            _pose(o, x, y, z - 2.55, k=KM)
        x2, y2, z2 = pts[1]
        if plan == 5:                   # le cylindre enferme la tour, puis repart
            q = part(u, .0, .55)
            _pose(ob["air"], x, y, z - 2.55 + 2.7 * (1 - q))
        else:
            q = part(u, 0, .24)
            _pose(ob["air"], entre(x, x2, q), y - .9 * math.sin(pi * q), entre(z, z2, q) - 2.55 + .5 * math.sin(pi * q))
        _pose(toi, .02, BY - 1.35, SOL + .16 * _saut(u, 3) * (plan == 6 and u > .4), (0, 0, 0))
        B.camera((entre(-1.5, -.7, k) if plan == 5 else entre(-.7, .8, k), BY - entre(8.6, 8.0, k) if plan == 5 else BY - 8.0, 2.7), (entre(-.12, 0, k) if plan == 5 else 0, BY, 2.35), 32.5, flou=.45)
        if plan == 5 and u > .5:
            e.append(("CYLINDRE D'AIR", (x + .40, y, z - 1.1), "h"))
        if plan == 6 and u > .5:
            e += [("7 300 T DE FER", (x, y, z - 2.62), "b"), ("9 700 T D'AIR", (x2, y2, z2 - .95), "h")]
    elif plan in (7, 8):                # Lustig vend la tour à un ferrailleur (toi)
        B.soleil.data.color = SOIR
        B.soleil_vers((62, 0, -38), 3.0)
        B.montrer(ob["panneau"], True)
        X, Y = VX - 6.4, VY + 1.8
        ob["panneau"][0].location = (X, Y, SOL)
        ob["panneau"][1].location, ob["panneau"][2].location = (X, Y - .07, SOL + 4.25), (X, Y - .07, SOL + 3.6)
        if plan == 7:
            lx, tx = -1.35, entre(2.6, .55, part(u, .15, .6))
            d = part(u, .66, .92)
            _pose(ob["lustig"], lx, VY, SOL + .06 * _saut(u, 3))
            _pose(toi, tx, VY - .1, SOL + .16 * _saut(part(u, .15, .6), 3))
            _pose(ob["valise"], entre(tx - .75, lx + .62, d), VY - .55, SOL + .35 + .25 * math.sin(pi * d))
            _pose(ob["chapeau"], lx, VY, SOL + 1.62 + .06 * _saut(u, 3))
            cam, cib = (entre(1.1, .4, k), VY - entre(10.2, 9.2, k), 1.5), (entre(-.2, -.35, k), VY + 14, entre(6.4, 6.0, k))
            B.camera(cam, cib, 27, flou=.15)
            if .3 < u < .97:
                e.append(("VICTOR LUSTIG", (lx - .1, VY - .2, SOL + 1.45), "g"))
        else:                           # il file avec la valise
            q = part(u, .22, .98)
            lx = entre(-1.35, 5.6, q)
            s = .30 * _saut(q, 9)
            _pose(ob["lustig"], lx, VY - .9 * min(1, 4 * q), SOL + s, (0, .22 * (0 < q < 1), 0))
            _pose(ob["chapeau"], lx + .36 * (0 < q < 1), VY - .9 * min(1, 4 * q), SOL + 1.60 + 1.35 * s, (0, .22, 0))
            _pose(ob["valise"], lx + .72, VY - 1.35 * min(1, 4 * q) - .1, SOL + .35 + s, (0, .3 * math.sin(30 * q), 0))
            _pose(toi, .55, VY - .1, SOL, (0, 0, 0))
            B.montrer(ob["poteau"], True)
            ob["poteau"][0].location, ob["poteau"][1].location = (4.7, VY + .9, SOL), (4.75, VY + .795, SOL + 2.6)
            r = random.Random(25)
            for i, b in enumerate(ob["billets"]):
                t0 = .30 + .025 * i
                if u > t0:
                    q0 = part(t0, .22, .98)
                    t = min(1, (u - t0) / .28)
                    _pose(b, entre(-1.35, 5.6, q0) + .3 + r.uniform(-.5, .1) * t, VY - 1.4 + r.uniform(-.5, .5) * t,
                          SOL + .02 + .75 * (1 - t) + .5 * math.sin(pi * t), (r.uniform(-2, 2) * (1 - t), r.uniform(-2, 2) * (1 - t), r.uniform(0, 3)))
                else:
                    r.uniform(0, 1)
            x = entre(.2, 3.0, part(u, .2, .9))
            B.camera((x + .4, VY - 10.6, 1.9), (x, VY, entre(3.3, 3.0, k)), 27, flou=.3)
    elif plan == 9:                     # 105 g chacun
        B.soleil.data.color = JOUR
        B.soleil_vers((56, 0, -36), 3.4)
        for g, x, y, p in ob["gens"]:
            g.location.z = SOL + .16 * _saut(u + p, 5)
        for i, (m, x, y) in enumerate(ob["minis"]):
            d = part(u, .16 + .010 * abs(x) + .008 * (y - BY), .30 + .010 * abs(x) + .008 * (y - BY))
            m.scale = (1.2 * d + 1e-3,) * 3
        d = part(u, .06, .2)
        _pose(toi, -.35, BY - .5, SOL + .12 * _saut(u, 4))
        _pose(ob["mini"], .62, BY - .95, SOL, (0, 0, .3 + u), 1.35 * d + 1e-3)
        ob["lampe"].location, ob["lampe"].data.energy = (2.2, BY - 4, 4), 170
        B.camera((entre(.9, 0, k), BY - entre(6.0, 9.5, k), entre(1.9, 6.6, k)), (entre(.2, 0, k), BY + entre(1.5, 3.4, k), entre(1.05, .2, k)), entre(33, 30, k), flou=.3)
        if u > .32:
            e.append(("105 GRAMMES", (.62, BY - .95, SOL + 1.2), "d"))
    return e
