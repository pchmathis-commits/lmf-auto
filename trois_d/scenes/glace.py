"""Et si toute la glace du monde fondait ? 70 m d'eau : la tour Eiffel, l'Arc de Triomphe, Notre-Dame et Montmartre en barque."""
import math
import os
import random

from ..base import entre, lisse, part, pi
from .. import decor_eiffel as T
from .. import decor_mer as M
from .. import decor_notredame as N
from .. import decor_opera as O
from .. import decor_paris as P
from . import appartement as A
from . import arche as E

EPISODE = {
    "titre": "Et si toute la glace fondait ? La tour Eiffel en barque",
    "accroche": [("ET SI TOUTE LA GLACE", 0), ("FONDAIT ?", 1)],
    "phrases": [
        {"voix": "Et si toute la glace du monde fondait ?", "plan": 0, "rouge": ["glace", "fondait"]},
        {"voix": "La mer monterait de 70 mètres : Paris, en barque !", "plan": 1, "rouge": ["70", "mètres", "barque"]},
        {"voix": "La tour Eiffel ? Les pieds dans l'eau, les étages au sec.", "plan": 2, "rouge": ["pieds", "sec"]},
        {"voix": "Sous l'Arc de Triomphe, tu passes à la rame.", "plan": 3, "rouge": ["arc", "triomphe"]},
        {"voix": "Notre-Dame ? Il reste le toit et deux tours.", "plan": 4, "rouge": ["toit", "tours"]},
        {"voix": "Et Montmartre devient une île !", "plan": 5, "rouge": ["montmartre", "île"]},
        {"voix": "La coupable ? Pas la banquise : un glaçon fondu ne fait rien déborder.", "plan": 6, "rouge": ["pas", "banquise"]},
        {"voix": "Mais la glace posée sur la terre… si !", "plan": 7, "rouge": ["terre", "si"]},
        {"voix": "Bordeaux, Lille : sous l'eau. Toulouse, Lyon : sauvées !", "plan": 8, "rouge": ["sous", "sauvées"]},
        {"voix": "Ça prendrait des milliers d'années.", "plan": 9, "rouge": ["milliers"]},
        {"voix": "Et ta ville : sauvée, ou noyée ?", "plan": 10, "rouge": ["sauvée", "noyée"]},
    ],
    "description": "Si tous les glaciers et toutes les calottes de glace fondaient, la mer monterait d'environ 70 mètres (estimation de l'USGS ; National Geographic donne 66 mètres). "
                   "Le pied de la tour Eiffel est à 33,5 mètres d'altitude : l'eau monterait à environ 36 mètres, sous le premier étage (57 mètres). "
                   "Montmartre culmine à 130 mètres : ce serait une île. La banquise, elle, flotte déjà : sa fonte ne change presque rien au niveau de la mer. "
                   "Ce qui compte, c'est la glace posée sur la terre, surtout en Antarctique. Certains scientifiques estiment qu'il faudrait plus de 5 000 ans pour que tout fonde. "
                   "Altitudes des centres-villes : Bordeaux 6 m, Lille 21 m, Toulouse 141 m, Lyon 173 m. Et ta ville : sauvée, ou noyée ?\n\n"
                   "Animation 3D : c'est une expérience de pensée, pas une prévision. Monuments à la bonne taille ; la ville, la butte Montmartre, l'altitude exacte de chaque place, les verres et les colonnes sont schématiques.",
    "hashtags": ["#EtSi", "#TourEiffel", "#Paris", "#Sciences", "#3D"],
    "sources": ["USGS, « How would sea level change if all glaciers melted? » (environ 70 mètres) : usgs.gov/faqs/how-would-sea-level-change-if-glaciers-melted",
                "National Geographic, « What the World Would Look Like if All the Ice Melted » (216 pieds ; plus de 5 000 ans selon certains scientifiques) : nationalgeographic.com",
                "Futura, « Différence entre eau de mer, banquise et glacier » (la banquise flotte : effet négligeable, principe d'Archimède) : futura-sciences.com/planete/questions-reponses/eau-banquise-glacier-difference-1132/",
                "Tour Eiffel, données techniques : base à 33,50 m d'altitude, premier étage à 57,63 m du sol",
                "Ville de Paris, « Paris sous toutes ses longueurs », et relief de Paris : Montmartre 130 m, colline de Chaillot 67 m, sol moyen vers 35 m",
                "Altitudes des villes (centre) : monaltitude.com ; Bordeaux, de 1 à 42 m : topographic-map.com"],
    "musique": "nuit-blanche.mp3",
}

JOUR, SOIR, NUIT = (1, .77, .53), (1, .60, .36), (.55, .68, 1)
W = 36.5                                  # 70 m moins les 33,5 m du pied de la tour
WA, WN, WM = 12.0, 35.0, 70.0             # hauteur d'eau place de l'Étoile, à Notre-Dame ; niveau de la mer à Montmartre
VR, VH = 2.1, 4.9                         # verres géants
VX = (-2.75, 2.75)
NIVV = 3.55                               # eau dans le verre du glaçon
EC = .05                                  # colonnes des villes : 1 m = 5 cm
VILLES = (("BORDEAUX", 6), ("LILLE", 21), ("TOULOUSE", 141), ("LYON", 173))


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


def _butte(x, y):
    """Relief de la butte (altitudes réelles : 130 m en haut), plateau au sommet."""
    d = math.hypot(x / 1.25, y)
    return 40 + 88 * lisse(1 - max(0, d - 62) / 235)


def _dome(o, x, y, r, z0, h, m, tambour):
    o.anneau(x, y, 0, r, z0, z0 + tambour, 0, 2 * pi, m, seg=28)
    for i in range(10):                   # fenêtres du tambour
        a = 2 * pi * i / 10
        o.anneau(x, y, r - .1, r + .12, z0 + tambour * .2, z0 + tambour * .8, a - .12, a + .12, o.B.NOIR, seg=60)
    o.anneau(x, y, 0, r * 1.1, z0 + tambour, z0 + tambour + r * .12, 0, 2 * pi, m, seg=28)
    z = z0 + tambour + r * .12
    pr = [(0, 1), (.2, .99), (.4, .91), (.58, .77), (.74, .58), (.87, .36), (.96, .17), (1, .10)]
    for (a, ra), (b, rb) in zip(pr, pr[1:]):
        o.anneau(x, y, 0, r * ra, z + a * h, z + b * h, 0, 2 * pi, m, ro1=r * rb, seg=28)
    o.anneau(x, y, 0, r * .13, z + h, z + h * 1.16, 0, 2 * pi, m, seg=12)
    o.anneau(x, y, 0, r * .16, z + h * 1.16, z + h * 1.28, 0, 2 * pi, m, ro1=.01, seg=12)


def _montmartre(B):
    """La butte, ses maisons et la basilique (84 m de haut environ), façade vers -y. Volumes simplifiés."""
    r = random.Random(18)
    blanc = B.matiere("basilique", (.74, .70, .62), .8)
    herbe = B.matiere("butte", (.055, .125, .045), .95)
    roc = B.matiere("butte_roc", (.34, .29, .22), .95)
    lum = B.matiere("fen_butte", (1, .56, .2), lueur=3.0)
    o = B.mailles("butte")
    n, R = 72, [0, 20, 40, 62, 90, 120, 150, 180, 197, 204, 210, 216, 240, 280, 330]
    for (ra, rb) in zip(R, R[1:]):
        for i in range(n):
            a, b = 2 * pi * i / n, 2 * pi * (i + 1) / n
            f = [(1.25 * q * math.cos(t), q * math.sin(t)) for q, t in ((ra, a), (rb, a), (rb, b), (ra, b))]
            f = [(x, y, _butte(x, y)) for x, y in f]
            o.face(f if ra else [f[0], f[1], f[2]], None, herbe if f[1][2] > 71 else roc)
    # grand escalier et terrasses devant la basilique
    for i in range(34):
        y = -62 - 3.2 * i
        z = _butte(0, y) + .6
        o.boite(-6.5, 6.5, y - 3.4, y, z - 4, z, blanc)
    for y in (-66, -100, -134):
        z = _butte(0, y)
        o.boite(-30, 30, y - 1.5, y, z - 6, z + 2.0, B.PIERRE)
    res = [o.fin()]
    o = B.mailles("basilique")
    z = 128
    b = lambda x0, x1, y0, y1, a, c, m=blanc: o.boite(x0, x1, y0, y1, z + a, z + c, m)
    b(-25, 25, -40, 40, -4, 2)
    b(-17, 17, -32, 32, 2, 24)
    b(-21, 21, -24, 24, 2, 20)
    b(-13, 13, -38, -30, 2, 16)
    for i in (-1, 0, 1):                  # porche à trois arches
        o.boite(i * 7.4 - 2.3, i * 7.4 + 2.3, -38.15, -38, z + 2, z + 9.5, B.NOIR)
        for k in range(10):
            t0, t1 = pi * k / 10, pi * (k + 1) / 10
            c = (i * 7.4, z + 9.5)
            o.face([(c[0], -38.15, c[1]), (c[0] + 2.3 * math.cos(t1), -38.15, c[1] + 2.3 * math.sin(t1)), (c[0] + 2.3 * math.cos(t0), -38.15, c[1] + 2.3 * math.sin(t0))][::-1], None, B.NOIR)
    for s in (-1, 1):                     # statues équestres, schématiques
        b(s * 9.5 - 1, s * 9.5 + 1, -38, -35, 16, 18.5)
        b(s * 9.5 - .6, s * 9.5 + .6, -37.6, -35.2, 18.5, 21, B.mats["cuivre_vert"])
    b(-10, 10, -33, -28, 20, 29)
    o.face([(-10, -33, z + 29), (10, -33, z + 29), (0, -33, z + 35)], None, blanc)
    o.face([(-10, -33, z + 29), (0, -33, z + 35), (0, -20, z + 35), (-10, -20, z + 29)], None, blanc)
    o.face([(10, -33, z + 29), (10, -20, z + 29), (0, -20, z + 35), (0, -33, z + 35)], None, blanc)
    o.anneau(0, -33.1, 0, 2.6, z + 21, z + 27, pi, 2 * pi, B.NOIR, seg=20)
    b(-11, 11, -11, 11, 24, 32)
    _dome(o, 0, 0, 8.6, z + 32, 24, blanc, 13)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b(sx * 14 - 4.6, sx * 14 + 4.6, sy * 20 - 4.6, sy * 20 + 4.6, 2, 27)
            _dome(o, sx * 14, sy * 20, 4.0, z + 27, 11, blanc, 6)
    b(-5, 5, 38, 48, 2, 60)               # campanile, derrière
    b(-4.2, 4.2, 38.8, 47.2, 60, 72)
    o.anneau(0, 43, 0, 4.4, z + 72, z + 84, 0, 2 * pi, blanc, ro1=.4, seg=16)
    res.append(o.fin())
    o = B.mailles("maisons")
    for _ in range(210):
        a, q = r.uniform(0, 2 * pi), r.uniform(74, 196)
        x, y = 1.25 * q * math.cos(a), q * math.sin(a)
        if y < 0 and abs(x) < 40:
            continue
        h, w = r.uniform(9, 16), r.uniform(9, 15)
        zz = _butte(x, y) - 3
        B.maison(o, x - w / 2, y - 5, w, r.uniform(9, 12), h, 3.5, zz)
        for k in range(3):
            if r.random() < .6:
                xx = x - w / 2 + w * (k + .5) / 3
                o.boite(xx - .7, xx + .7, y - 5.1, y - 4.95, zz + h - 4, zz + h - 2, lum)
    res.append(o.fin())
    ar = P.arbre(B, 11)
    ar.hide_render = True
    for _ in range(70):
        s, y = r.choice((-1, 1)), r.uniform(-190, -64)
        x = s * r.uniform(11, 42)
        res.append(P.copie(B, ar, (x, y, _butte(x, y) - .3), r.uniform(0, 6), r.uniform(.6, 1)))
    return res


def _verres(B):
    """Deux verres géants : à gauche un glaçon qui flotte, à droite de la glace posée sur un rocher."""
    ob = B.obj
    verre = B.matiere("verre", (.75, .88, .95), .04)
    M.alpha(verre, .07)
    bord = B.matiere("verre_bord", (.80, .92, 1), .1, lueur=.35)
    M.alpha(bord, .75)
    eau = B.matiere("eau_verre", (.01, .24, .48), .1, lueur=.10)
    M.alpha(eau, .34)
    glace = B.matiere("glacon", (.72, .88, .96), .18, lueur=.12)
    M.alpha(glace, .80)
    roche = B.matiere("rocher_verre", (.34, .15, .06), .95)
    o = B.mailles("table")
    o.boite(-9, 9, -9, 7, -.5, 0, B.BOIS)
    o.boite(-9, 9, -9.05, -9, -.5, 0, B.ROUGE)
    for i in range(6):
        o.boite(-9, 9, -6 + 2.15 * i, -5.97 + 2.15 * i, 0, .012, B.NOIR)
    ob["table"] = [o.fin()]
    for x in VX:
        o = B.mailles("verre", (x, 0, 0))
        o.anneau(x, 0, VR - .10, VR, .25, VH, 0, 2 * pi, verre, seg=64)
        for z in (.12, VH):
            o.anneau(x, 0, VR - .12, VR + .03, z - .06, z + .05, 0, 2 * pi, bord, seg=64)
        o.anneau(x, 0, 0, VR, 0, .25, 0, 2 * pi, verre, seg=64)
        ob["table"].append(o.fin(lisser=False))
    ob["eaux"] = []
    for x in VX:                          # hauteur 1, à étirer
        o = B.mailles("eau_verre")
        o.anneau(0, 0, 0, VR - .11, 0, 1, 0, 2 * pi, eau, seg=64)
        ob["eaux"].append(o.fin())
    o = B.mailles("trait")
    o.anneau(0, 0, VR + .01, VR + .05, -.035, .035, 0, 2 * pi, B.ROUGE, seg=64)
    ob["traits"] = [o.fin()]
    ob["traits"].append(P.copie(B, ob["traits"][0], (0, 0, 0)))
    # glaçon de côté 1, arrondi
    o = B.mailles("glacon")
    c, d = .5, .42
    o.boite(-d, d, -d, d, -c, c, glace)
    o.boite(-c, c, -d, d, -d, d, glace)
    o.boite(-d, d, -c, c, -d, d, glace)
    ob["glacon"] = o.fin()
    # rocher, et calotte de glace dessus
    r = random.Random(3)
    o = B.mailles("rocher")
    k, a = 22, [r.uniform(.9, 1.08) for _ in range(22)]
    pr = [(.26, 1.85), (1.4, 1.72), (2.6, 1.5), (3.3, 1.3), (3.5, .01)]
    def anneaux(o, pr, m):
        for (z0, r0), (z1, r1) in zip(pr, pr[1:]):
            for i in range(k):
                j = (i + 1) % k
                p = lambda q, t, w, z: (q * w * math.cos(t), q * w * math.sin(t), z)
                u, v = 2 * pi * i / k, 2 * pi * j / k
                o.face([p(r0, u, a[i], z0), p(r0, v, a[j], z0), p(r1, v, a[j], z1), p(r1, u, a[i], z1)], None, m)
    anneaux(o, pr, roche)
    ob["rocher"] = o.fin()
    glace2 = B.matiere("calotte", (.74, .88, .95), .25, lueur=.10)
    o = B.mailles("calotte")
    anneaux(o, [(-.12, 1.36), (.35, 1.42), (1.1, 1.22), (1.75, .9), (2.05, .5), (2.15, .01)], glace2)
    ob["calotte"] = o.fin()
    # débordement : film sur la paroi, flaque sur la table
    eau2 = B.matiere("eau_deborde", (.03, .30, .45), .05, lueur=.10)
    M.alpha(eau2, .42)
    o = B.mailles("film", (0, 0, 0))
    bas = [.80 + .09 * math.sin(5 * t) + .07 * math.sin(9 * t + 1) + .04 * math.sin(17 * t) for t in [2 * pi * i / 120 for i in range(120)]]
    for i in range(120):                  # manteau d'eau au bord inférieur irrégulier
        u, v, q = 2 * pi * i / 120, 2 * pi * (i + 1) / 120, VR + .05
        c = lambda t, z: (q * math.cos(t), q * math.sin(t), z)
        o.face([c(u, -bas[i]), c(v, -bas[(i + 1) % 120]), c(v, .01), c(u, .01)], None, eau2)
    ob["film"] = o.fin()
    o = B.mailles("flaque")
    n = 90
    b = [1 + .09 * math.sin(3 * t + 1) + .06 * math.sin(7 * t) + .03 * math.sin(11 * t + 2) for t in [2 * pi * i / n for i in range(n)]]
    for i in range(n):
        j = (i + 1) % n
        u, v = 2 * pi * i / n, 2 * pi * j / n
        for q0, q1, z0, z1 in ((0, .95, 1, 1), (.95, 1, 1, 0)):
            o.face([(q0 * b[i] * math.cos(u), q0 * b[i] * math.sin(u), z0), (q1 * b[i] * math.cos(u), q1 * b[i] * math.sin(u), z1),
                    (q1 * b[j] * math.cos(v), q1 * b[j] * math.sin(v), z1), (q0 * b[j] * math.cos(v), q0 * b[j] * math.sin(v), z0)], None, eau2)
    ob["flaque"] = o.fin()


def _villes(B):
    """Quatre colonnes de terre à la hauteur des villes, tranchées en rouge, avec leur panneau."""
    res = []
    r = random.Random(33)
    herbe = B.mats["butte"]
    lum = B.mats["fen_butte"]
    o = B.mailles("colonnes")
    for i, (nom, alt) in enumerate(VILLES):
        x, h = (i - 1.5) * 2.55, alt * EC
        o.boite(x - 1.1, x + 1.1, 0, 2.6, 0, h, B.PIERRE, herbe)
        o.boite(x - 1.1, x + 1.1, -.02, 0, 0, max(.02, h - .05), B.ROUGE)
        for k in range(5):
            xx, hh = x - 1.0 + .41 * k, r.uniform(.45, .85)
            yy = 1.25 + .4 * (k % 2)
            o.boite(xx, xx + .36, yy, yy + .4, h, h + hh, B.BLANC)
            o.face([(xx, yy - .03, h + hh), (xx + .36, yy - .03, h + hh), (xx + .36, yy + .2, h + hh + .22), (xx, yy + .2, h + hh + .22)], None, B.TOIT)
            o.face([(xx + .36, yy + .43, h + hh), (xx, yy + .43, h + hh), (xx, yy + .2, h + hh + .22), (xx + .36, yy + .2, h + hh + .22)], None, B.TOIT)
            o.boite(xx + .12, xx + .24, yy - .01, yy + .01, h + .2, h + .36, lum)
        o.boite(x - .03, x + .03, .42, .48, h, h + 1.0, B.ACIER)
        o.boite(x - 1.08, x + 1.08, .36, .42, h + .55, h + 1.19, B.ROUGE)
        o.boite(x - 1.03, x + 1.03, .345, .36, h + .60, h + 1.14, B.IVOIRE)
        t = _texte(B, nom, .37, B.NOIR)
        t.location = (x, .335, h + .87)
        res.append(t)
    o.boite(-60, 60, -.02, 30, -1.5, 0, B.PIERRE, B.QUAI)
    o.boite(-60, 60, -.04, -.02, -1.5, 0, B.ROUGE)
    res.append(o.fin())
    return res


def construire(B):
    random.seed(70)
    ob = B.obj
    B.cam.data.clip_end = 9000
    B.matiere("cuivre_vert", (.14, .36, .27), .6)
    ob["paris"] = A._ville(B) + T.tour(B) + [T.sommet(B, moderne=True), T.cabine(B)]
    ob["etoile"] = E._ville(B)
    N.matieres(B)
    ob["cite"] = N.cite(B) + [N.corps(B)]
    x, y = N.fleche(B)
    ob["cite"] += _plat(N.toit(B)) + _plat(x) + _plat(y)
    random.seed(71)
    ob["montmartre"] = _montmartre(B)
    _verres(B)
    ob["villes"] = _villes(B)
    ob["mer"], ob["mouettes"] = M.Nappe(B), M.Mouettes(B)
    ob["barque"], ob["rame"] = O.barque(B), O.rame(B)
    ob["toi"] = B.pion(0, 0, 0, B.ROUGE)
    # ciel plein derrière les objets transparents (sinon ils grésillent)
    ciel = B.matiere("ciel", (.0045, .0085, .026), 1, lueur=1)
    next(x for x in ciel.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0, 0, 0, 1)
    o = B.mailles("ciel")
    o.face([(-900, 60, -100), (900, 60, -100), (900, 60, 500), (-900, 60, 500)], None, ciel)
    ob["ciel"] = o.fin()
    for k in ("lanterne", "l1", "l2", "l3"):
        ob[k] = B.lampe((0, 0, 0), 0, (1, .66, .36), .3)


def _plat(x):
    if isinstance(x, (list, tuple)):
        return [z for y in x for z in _plat(y)]
    return [x] if x else []


def _pose(o, x, y, z, rot=(0, 0, 0), k=1.0):
    o.location, o.rotation_euler = (x, y, z), rot
    o.scale = k if isinstance(k, tuple) else (k, k, k)
    o.hide_render = False


def _lampe(B, nom, pos, e, c=(1, .66, .36)):
    B.obj[nom].location, B.obj[nom].data.energy, B.obj[nom].data.color = pos, e, c


def _barque(B, x, y, z, cap, t, rame=True, e=140):
    """Barque et pion rouge ; cap en radians (0 = vers +x), z = surface de l'eau."""
    ob, c, s = B.obj, math.cos(cap), math.sin(cap)
    tg, rl = .035 * math.sin(1.7 * t), .05 * math.sin(2.3 * t)
    P_ = lambda a, b: (x + a * c - b * s, y + a * s + b * c)
    _pose(ob["barque"], x, y, z + .05, (rl, tg, cap))
    px, py = P_(-.35, 0)
    _pose(ob["toi"], px, py, z + .07, (rl + .06 * math.sin(4.2 * t), .12 * math.sin(4.2 * t), cap))
    ob["rame"].hide_render = True
    if rame:
        px, py = P_(-.1 + .35 * math.cos(4.2 * t), -.75)
        _pose(ob["rame"], px, py, z + .8 + .14 * math.sin(4.2 * t), (.28, .5 * math.sin(4.2 * t), cap))
    px, py = P_(1.5, -.7)
    _lampe(B, "lanterne", (px, py, z + 1.9), e)


def _saut(u, n):
    return abs(math.sin(u * pi * n))


def _accueil(B, u, t, k):
    """Première image (et dernière) : toi, en barque, face à la tour Eiffel les pieds dans l'eau."""
    ob = B.obj
    y = -345 + 1.2 * t
    ob["mer"].etat(t, W, (0, y + 20), .5)
    z = W + ob["mer"].hauteur(0, y, t, .5)
    _barque(B, .5, y, z, pi / 2 - .12, t)
    ob["mouettes"].etat(t, (5, y + 22, W + 9), 10)
    _lampe(B, "l1", (4.5, y - 5, W + 4.5), 420)
    B.camera((entre(-.9, -1.2, k), y - entre(9.0, 10.5, k), W + 1.1), (0, y + 80, W + 1.1 + entre(10.5, 11, k)), 26, flou=0)


def etat(B, plan, u):
    ob, e = B.obj, []
    k = lisse(u)
    for nom, plans in (("paris", (0, 1, 2, 9, 10)), ("etoile", (3,)), ("cite", (4,)), ("montmartre", (5,)), ("table", (6, 7)), ("villes", (8,))):
        B.montrer(ob[nom], plan in plans)
    B.montrer(ob["eaux"] + ob["traits"] + [ob[x] for x in ("glacon", "rocher", "calotte", "film", "flaque", "barque", "rame", "toi")], False)
    B.montrer(ob["ciel"], plan in (6, 7, 8))
    ob["mer"].cacher()
    ob["mouettes"].cacher()
    for l in ("lanterne", "l1", "l2", "l3"):
        ob[l].data.energy = 0
    B.soleil.data.color = SOIR
    B.soleil_vers((62, 0, -42), 3.2)
    mer, toi = ob["mer"], ob["toi"]
    if plan == 0:
        _accueil(B, u, u * 2.4, k)
    elif plan == 1:                       # l'eau monte d'un coup et t'emporte
        t = u * 3.2
        n = entre(.25, W, part(u, .10, .92))
        x, y = -16, -84
        mer.etat(t, n, (x, y), .8, coupe=y - 2.0)
        z = n + mer.hauteur(x, y, t, .8)
        _barque(B, x, y, z, .35 + .5 * math.sin(2 * t) * .3, t, rame=False)
        _lampe(B, "l1", (x + 4, y - 7, n + 5), 700)
        B.camera((x - 3 + 3 * k, y - entre(12, 15, k), n + entre(1.6, 2.6, k)), (x + entre(3, 7, k), y + 20, n + entre(4.5, 5.5, k)), 25, flou=0)
        if u > .35:
            e.append(("+ 70 MÈTRES", (x + 4.2, y - 2, n), "h"))
    elif plan == 2:                       # la tour tranchée par l'eau
        t = 4 + u * 3
        x, y = entre(-4, -1, u), -193
        mer.etat(t, W, (0, -190), .5, coupe=-196)
        _barque(B, x, y, W + mer.hauteur(x, y, t, .5), .2, t)
        _lampe(B, "l1", (x + 3, y - 8, W + 5), 900 * (1 - .5 * k))
        _lampe(B, "l2", (-40, -112, 26), 14000, (.35, .75, 1))
        _lampe(B, "l3", (45, -112, 26), 14000, (.35, .75, 1))
        q = part(u, .05, .8)
        B.camera((entre(-6, -2, q), entre(-206, -228, q), entre(W + 1.5, W + 1.0, q)), (0, -40, entre(W + 30, W + 14, q)), 26, flou=0)
        if u > .5:
            e += [("1ER ÉTAGE, AU SEC", (22, -36, 59), "h"), ("36 M D'EAU", (0, -100, 17), "h")]
    elif plan == 3:                       # sous l'arche
        t = 8 + u * 3
        x = entre(25, 32.5, u)
        mer.etat(t, WA, (30, 0), .6)
        _barque(B, x, -.6, WA + mer.hauteur(x, -.6, t, .6), 0, t, e=420)
        B.soleil_vers((60, 0, 52), 3.0)
        _lampe(B, "l1", (x + 7, -5, WA + 5), 260)
        _lampe(B, "l2", (0, 0, WA + 9), 2600)
        B.camera((entre(52, 48, k), entre(-5, -3.5, k), WA + entre(1.3, 1.5, k)), (0, entre(.8, .4, k), WA + entre(10.5, 10, k)), 24, flou=0)
    elif plan == 4:                       # le toit de Notre-Dame devient une berge
        t = 12 + u * 3
        x, y = entre(-106, -101, u), entre(-57, -54, u)
        mer.etat(t, WN, (-90, -45), .5)
        _barque(B, x, y, WN + mer.hauteur(x, y, t, .5), .45, t)
        ob["mouettes"].etat(t, (-45, -25, WN + 20), 14, 1.3)
        _lampe(B, "l1", (x - 2, y - 7, WN + 5), 600)
        B.camera((x - entre(8.5, 10, k), y - entre(5, 6, k), WN + entre(1.3, 1.6, k)), (x + 46, y + 40, WN + entre(10.5, 11, k)), 25, flou=0)
    elif plan == 5:                       # l'île de Montmartre
        t = 16 + u * 3
        y = entre(-252, -246, u)
        mer.etat(t, WM, (0, y + 20), .5)
        _barque(B, 1.2, y, WM + mer.hauteur(1.2, y, t, .5), pi / 2, t)
        ob["mouettes"].etat(t, (-8, y + 30, WM + 14), 10)
        _lampe(B, "l1", (5, y - 6, WM + 5), 500)
        B.camera((entre(-.8, -1.6, k), y - entre(12, 14, k), WM + entre(1.4, 1.9, k)), (0, y + 80, WM + entre(12, 12.5, k)), 33, flou=0)
        if u > .25:
            e.append(("130 M D'ALTITUDE", (12, -66, 130), "d"))
    elif plan in (6, 7):                  # les deux verres
        B.soleil.data.color = JOUR
        B.soleil_vers((48, 0, -32), 2.6)
        _lampe(B, "l1", (-5, -7, 8), 650, (1, .80, .6))
        _lampe(B, "l2", (5, -6, 8), 650, (.7, .86, 1))
        _pose(ob["traits"][0], VX[0], 0, NIVV)
        _pose(ob["rocher"], VX[1], 0, 0)
        if plan == 6:                     # le glaçon fond, le niveau ne bouge pas
            f = part(u, .30, .92)
            c = 2.15 * (1 - f) ** .5 + 1e-3
            b = .04 * math.sin(u * 14)
            _pose(ob["glacon"], VX[0], 0, NIVV - .40 * c + b, (.05 * math.sin(9 * u), .06 * math.cos(8 * u), .3 + .6 * u), c)
            ob["glacon"].hide_render = c < .05
            haut = max(NIVV + .10 * c + b, NIVV - .95)
            _pose(toi, VX[0], -.1, entre(NIVV + .08 * c + b, NIVV - .95 + b, part(u, .55, .9)), (0, .16 * math.sin(u * 20), 0))
            _pose(ob["eaux"][0], VX[0], 0, .26, k=(1, 1, NIVV - .26))
            n2, q = VH - .55, 1.0
            B.camera((entre(-3.6, -2.6, k), -entre(9.6, 11.4, k), entre(5.4, 5.0, k)), (entre(-2.7, -2.0, k), 0, entre(2.0, 1.8, k)), 34, flou=.15)
            if u > .45:
                e.append(("MÊME NIVEAU", (VX[0], -VR, NIVV), "b"))
        else:                             # la calotte fond, ça déborde
            f = part(u, .12, .85)
            q = (1 - f) ** .7
            n2 = min(VH + .02, entre(VH - .55, VH + .02, part(u, .10, .38)))
            _pose(ob["eaux"][0], VX[0], 0, .26, k=(1, 1, NIVV - .26))
            d = part(u, .34, .60)
            if d > .01:
                _pose(ob["film"], VX[1], 0, VH, k=(1, 1, VH * d))
            g = part(u, .48, 1)
            if g > .01:
                s = VR + 3.6 * g
                _pose(ob["flaque"], VX[1], 0, .01, k=(s, s, .10))
            h = part(u, .55, .8)
            _pose(toi, entre(.35, -.55, h), entre(-2.4, -3.0, h), .05 + .45 * _saut(part(u, .5, .95), 3), (0, -.18 * h * (1 - h) * 4, 0), 1.1)
            B.camera((entre(1.3, 2.0, k), -entre(11.2, 12.2, k), entre(5.2, 5.6, k)), (entre(1.9, 1.9, k), 0, entre(1.6, 1.3, k)), 33, flou=.15)
            if u > .5:
                e.append(("ÇA DÉBORDE", (VX[1] - .2, -VR, VH), "h"))
        _pose(ob["eaux"][1], VX[1], 0, .26, k=(1, 1, n2 - .26))
        _pose(ob["calotte"], VX[1], 0, 3.42, k=(.3 + .7 * q, .3 + .7 * q, max(.02, 1.15 * q)) if q > .03 else 1e-3)
        ob["calotte"].hide_render = q < .03
    elif plan == 8:                       # quelles villes restent au sec ?
        t = u * 3
        n = entre(.1, 70 * EC, part(u, .02, .42))
        mer.etat(t, n, (0, 0), .10, coupe=-.06)
        B.soleil.data.color = JOUR
        B.soleil_vers((50, 0, -25), 3.0)
        yb = entre(3.5, .9, part(u, .28, .5))
        _barque(B, -1.5, yb, n + .02, .12 + .1 * math.sin(t), t, e=40)
        ob["barque"].scale = (.62,) * 3
        _pose(toi, -1.7, yb, n + .05, (0, .08 * math.sin(4 * t), 0), .72)
        ob["rame"].hide_render = True
        _lampe(B, "l1", (-4, -6, 3.5), 420, (.5, .85, 1))
        _lampe(B, "l2", (4, -7, 10), 700, (1, .8, .6))
        B.camera((entre(-1.0, .9, k), -entre(18.5, 20.5, k), entre(3.6, 4.4, k)), (0, 1, entre(2.4, 2.7, k)), 36, flou=0)
        for i, (nom, alt) in enumerate(VILLES):
            if u > (.14, .26, .55, .68)[i]:
                e.append((f"{alt} M", ((i - 1.5) * 2.55, 0, max(.25, alt * EC - .7 if alt > 70 else alt * EC * .5)), "b" if alt < 70 else "h"))
    elif plan == 9:                       # l'eau redescend : tu te poses sur la pelouse
        t = u * 3
        n = entre(22, -.6, part(u, 0, .72))
        y = -333
        mer.etat(t, n, (0, y + 20), .5)
        z = max(SOL + .12, n + mer.hauteur(.5, y, t, .5))
        _barque(B, .5, y, z, pi / 2 - .12, t, rame=n > 1)
        _lampe(B, "l1", (4.5, y - 5, z + 4.5), 420)
        B.camera((entre(-2.4, -1.0, k), y - entre(12, 9.5, k), z + entre(1.9, 1.2, k)), (0, y + 80, z + 13.5), 25, flou=0)
        if u > .2:
            e.append(("PLUS DE 5 000 ANS ?", (0, -30, 118), "h"))
    else:                                 # elle remonte : on retrouve la première image
        q = part(u, 0, .62)
        n = entre(1, W, q)
        t = 0 - 2.0 * (1 - u)
        y = -345
        mer.etat(t, n, (0, y + 20), .5)
        z = n + mer.hauteur(0, y + 1.2 * t, t, .5)
        _barque(B, .5, y + 1.2 * t, z, pi / 2 - .12, t)
        ob["mouettes"].etat(t, (5, y + 22 + 1.2 * t, n + 9), 10)
        _lampe(B, "l1", (4.5, y + 1.2 * t - 5, n + 4.5), 420)
        y += 1.2 * t
        B.camera((-.9, y - entre(11.5, 9.0, k), n + entre(1.6, 1.1, k)), (0, y + 80, n + 1.1 + entre(11.5, 10.5, k)), 26, flou=0)
    return e


SOL = .15
