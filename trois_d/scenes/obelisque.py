"""Dresser l'obélisque de la Concorde : Apollinaire Lebas, 25 octobre 1836 (machine, viaduc et bateau schématiques)."""
import math
import random

from ..base import entre, lisse, part, pi
from .. import decor_paris as P

EPISODE = {
    "titre": "Il se place sous 230 tonnes : l'obélisque de la Concorde",
    "accroche": [("SOUS 230 TONNES", 1), ("PLACE DE LA CONCORDE", 0)],
    "phrases": [
        {"voix": "Concorde, 1836. Si l'obélisque tombe, l'ingénieur Lebas est écrasé.", "plan": 0, "rouge": ["tombe", "écrasé"]},
        {"voix": "Il doit dresser 23 mètres de granit à la force des bras.", "plan": 1, "rouge": ["23", "mètres", "bras"]},
        {"voix": "Pour l'embarquer en Égypte, il a fallu découper un bateau.", "plan": 2, "rouge": ["découper", "bateau"]},
        {"voix": "Le 25 octobre, 350 artilleurs poussent les cabestans.", "plan": 3, "rouge": ["350", "artilleurs"]},
        {"voix": "La pointe décolle, devant 200 000 Parisiens.", "plan": 4, "rouge": ["décolle", "200", "000"]},
        {"voix": "Le roi, lui, reste caché. Et si ça ratait ?", "plan": 5, "rouge": ["roi", "caché"]},
        {"voix": "Le bois craque, les boulons se tordent !", "plan": 6, "rouge": ["craque", "tordent"]},
        {"voix": "Et Lebas ? Il est toujours dessous.", "plan": 7, "rouge": ["dessous"]},
        {"voix": "Trois heures plus tard, il est debout !", "plan": 8, "rouge": ["trois", "heures", "debout"]},
        {"voix": "Il n'a plus bougé. Toi, tu serais resté dessous ?", "plan": 9, "rouge": ["dessous"]},
    ],
    "description": "Le 25 octobre 1836, l'ingénieur Apollinaire Lebas dresse l'obélisque de Louxor place de la Concorde, à Paris : 22,84 m de granit, "
                   "environ 230 tonnes, 350 artilleurs sur 10 cabestans et près de 200 000 spectateurs. Il dirige la manœuvre au porte-voix, placé sous le monolithe. "
                   "Commencée vers 11 h 30, la levée s'achève vers 14 h 30. Le roi Louis-Philippe n'apparaît au balcon de l'hôtel de la Marine "
                   "que lorsque le succès semble assuré. Et toi, tu serais resté dessous ?\n\n"
                   "Animation 3D : l'obélisque est à sa vraie taille ; la machine, le viaduc, le bateau, le temple et les façades sont schématiques.",
    "hashtags": ["#Obélisque", "#Concorde", "#Paris", "#HistoireDeFrance", "#3D"],
    "sources": ["Musée national de la Marine, dossier de presse « Le voyage de l'obélisque, Louxor/Paris (1829-1836) » : musee-marine.fr",
                "Le Journal du Dimanche, « La fabuleuse épopée de l'obélisque »",
                "Retronews (BnF), « L'arrivée polémique de l'obélisque de Louxor à Paris »",
                "Herodote.net, 25 octobre 1836"],
    "musique": "thriller.mp3",
}

ZP = 9.0                              # dessus du piédestal (9 m)
PIVOT = (-1.21, ZP)                   # arête autour de laquelle l'obélisque bascule
PIED, MAT = (3.2, 1.0), 26.0          # pied et longueur du portique
EG = 900                              # Égypte, loin de Paris
JOUR, NUIT = (1, .77, .53), (.55, .68, 1)
BX, BY = 62, 78                       # balcon du roi


def _cabestan(B):
    o = B.mailles("cabestan")
    o.anneau(0, 0, 0, .9, 0, 2.1, 0, 2 * pi, B.BOIS, ro1=.7, seg=20)
    o.anneau(0, 0, 0, 1.0, 2.1, 2.4, 0, 2 * pi, B.LAITON, seg=20)
    for i in range(8):
        a = 2 * pi * i / 8
        c, s = math.cos(a), math.sin(a)
        for r0, r1 in ((.6, 6.4),):
            q = [(r0 * c - .09 * s, r0 * s + .09 * c), (r1 * c - .09 * s, r1 * s + .09 * c), (r1 * c + .09 * s, r1 * s - .09 * c), (r0 * c + .09 * s, r0 * s - .09 * c)]
            o.face([(x, y, 1.42) for x, y in q[::-1]], None, B.obj["bois_clair"])
            o.face([(x, y, 1.24) for x, y in q], None, B.obj["bois_clair"])
            for (xa, ya), (xb, yb) in zip(q, q[1:] + q[:1]):
                o.face([(xa, ya, 1.42), (xb, yb, 1.42), (xb, yb, 1.24), (xa, ya, 1.24)], None, B.obj["bois_clair"])
        for r in (2.4, 3.6, 4.8, 6.0):      # les artilleurs, derrière leur barre
            P.petit_pion(o, r * c + .42 * s, r * s - .42 * c, 0, B.MARINE if r != 3.6 else B.IVOIRE, 1)
    return o.fin()


def _palais(B, x0, x1, y):
    """Façade à colonnade de la place, tournée vers -y (schématique)."""
    mur = B.matiere("palais", (.58, .50, .39), .85)
    fen = B.matiere("vitre_palais", (.05, .05, .07), .2)
    o = B.mailles("palais")
    o.boite(x0, x1, y + 3.5, y + 22, 0, 22, mur)
    o.boite(x0, x1, y, y + 3.6, 7.2, 8, mur)
    o.boite(x0 - .4, x1 + .4, y - .5, y + 22, 18.6, 21.2, mur)
    o.boite(x0, x1, y - .2, y + .2, 21.2, 22.4, mur)
    n = 15
    for i in range(n + 1):
        x = x0 + 1 + (x1 - x0 - 2) * i / n
        o.boite(x - 1.2, x + 1.2, y, y + 3.6, 0, 7.2, mur)
        o.anneau(x, y + .9, 0, .62, 8, 18.6, 0, 2 * pi, mur, ro1=.5, seg=14)
        if i < n:
            xm = x + (x1 - x0 - 2) / n / 2
            o.boite(xm - 1.1, xm + 1.1, y + 3.42, y + 3.5, 8.3, 15.5, fen)
            o.boite(xm - 1.2, xm + 1.2, y + 3.42, y + 3.5, .3, 5.4, B.NOIR)
            for k in range(5):
                o.boite(x + 1 + k * 1.0, x + 1.18 + k * 1.0, y + .05, y + .2, 8, 9, mur)
    o.boite(x0, x1, y, y + .25, 9, 9.2, mur)
    return o.fin()


def _place(B):
    sable = B.matiere("place", (.36, .31, .245), .95)
    o = B.mailles("place")
    o.boite(-170, 170, -120, 110, -2, 0, B.QUAI, sable)
    for r in (16, 40):                # cercles de pavés
        o.anneau(0, 0, r, r + .5, 0, .03, 0, 2 * pi, B.QUAI, seg=80)
    res = [o.fin(), B.socle(-170, 170, -120, 110, -2)]
    o = B.mailles("piedestal")
    g = B.matiere("granit_rose", (.40, .24, .19), .6)
    for d, a, b in ((3.4, 0, .9), (2.9, .9, 1.9), (2.35, 1.9, 2.4), (2.05, 2.4, 7.6), (2.3, 7.6, 8.1), (1.75, 8.1, ZP)):
        o.boite(-d, d, -d, d, a, b, g)
    res.append(o.fin())
    return res


def _egypte(B):
    """Plage de Louxor : temple, second obélisque, bateau à plat coupé dans sa longueur."""
    sable = B.matiere("sable", (.52, .36, .19), .95)
    ocre = B.matiere("temple", (.50, .37, .23), .9, (3.2, 1.1))
    coque = B.matiere("bordage", (.20, .11, .05), .7)
    o = B.mailles("egypte")
    o.boite(EG - 70, EG + 90, -34, 70, -4, 0, sable)
    for s in (-1, 1):                 # pylône : deux massifs en talus
        x0, x1 = sorted((EG + 4 + s * 4, EG + 4 + s * 30))
        b = [(x0, 44), (x1, 44), (x1, 54), (x0, 54)]
        t = [(x0 + 2.2, 46), (x1 - 2.2, 46), (x1 - 2.2, 53), (x0 + 2.2, 53)]
        for i in range(4):
            j = (i + 1) % 4
            lo = math.dist(b[i], b[j])
            o.face([(*b[i], 0), (*b[j], 0), (*t[j], 23), (*t[i], 23)], [(0, 0), (lo, 0), (lo, 23), (0, 23)], ocre)
        o.boite(x0 + 1.4, x1 - 1.4, 45.4, 53.6, 23, 24.6, ocre)
    o.boite(EG, EG + 8, 46, 53, 0, 13, ocre)
    o.boite(EG + 1.6, EG + 6.4, 45.8, 46.2, 0, 10, B.NOIR)
    vert = B.matiere("palme", (.07, .16, .05), .9)
    for x, y, h in ((-34, 30, 10), (-40, 36, 13), (44, 32, 12), (52, 26, 9), (-28, 38, 8)):
        o.anneau(EG + x, y, 0, .4, 0, h, 0, 2 * pi, B.BOIS, ro1=.25, seg=8)
        for k in range(9):
            a = 2 * pi * k / 9
            c, s = math.cos(a), math.sin(a)
            for r0, z0, r1, z1, w in ((0, .1, 2.0, .9, .5), (2.0, .9, 3.8, -.9, .35)):
                o.face([(EG + x + r0 * c - w * s, y + r0 * s + w * c, h + z0), (EG + x + r1 * c - w * s, y + r1 * s + w * c, h + z1),
                        (EG + x + r1 * c + w * s, y + r1 * s - w * c, h + z1), (EG + x + r0 * c + w * s, y + r0 * s - w * c, h + z0)], None, vert)
    o.boite(EG + 17, EG + 80, -1.3, 1.5, 0, .35, B.BOIS)       # glissière
    res = [o.fin(), B.socle(EG - 70, EG + 90, -34, 70, -4)]
    res.append(P.obelisque(B, (EG - 14, 40, 0)))
    zq, r = 4.4, 4.4
    corps = [(-23, .55), (-20, .78), (-14, .95), (-6, 1), (8, 1), (14, .97)]
    proue = [(14, .97), (17, .88), (20, .66), (22.5, .34), (23.6, .05)]
    av = []
    for nom, prof in (("bateau", corps), ("proue", proue)):
        o = B.mailles(nom)
        o.tube([(EG + x, f) for x, f in prof], r, coupe=B.obj["bois_clair"], m=coque, a0=-pi / 2, a1=.32, epaisseur=.42, seg=48, z=zq, rouge=B.ROUGE)
        for (xa, fa), (xb, fb) in zip(prof, prof[1:]):        # pont
            o.face([(EG + xa, 0, zq + .9), (EG + xb, 0, zq + .9), (EG + xb, r * fb * .93, zq + .9), (EG + xa, r * fa * .93, zq + .9)], None, B.obj["bois_clair"])
            o.face([(EG + xa, 0, zq + .66), (EG + xb, 0, zq + .66), (EG + xb, 0, zq + .9), (EG + xa, 0, zq + .9)], None, B.ROUGE)
            o.face([(EG + xa, r * fa * .93, zq + .66), (EG + xb, r * fb * .93, zq + .66), (EG + xb, 0, zq + .66), (EG + xa, 0, zq + .66)], None, coque)
        if nom == "bateau":
            for x in (-14, -2, 9):
                o.anneau(EG + x, 1.6, 0, .3, zq + .9, zq + 13, 0, 2 * pi, B.BOIS, ro1=.16, seg=10)
                o.boite(EG + x - .12, EG + x + .12, -2.2, 5.4, zq + 9.4, zq + 9.65, B.BOIS)
            o.face([(EG - 23, 0, zq - 2.2), (EG - 23, 2.0, zq - 1), (EG - 23, 2.3, zq + .9), (EG - 23, 0, zq + .9)], None, B.ROUGE)
            o.boite(EG - 20, EG + 14, 0, 2.2, .45, .7, B.BOIS)
        else:                          # mât de beaupré
            o.boite(EG + 21, EG + 28, .1, .4, zq + 1.1, zq + 1.4, B.BOIS)
        av.append(o.fin())
    res.append(av[0])
    B.obj["proue"] = av[1]
    B.obj["ob_egypte"] = P.obelisque(B)
    for x, y, m in ((-9, 2.6, B.IVOIRE), (3, 2.8, B.NOIR), (-18, 1.4, B.IVOIRE)):
        res.append(B.pion(EG + x, y, zq + .9, m))
    B.obj["haleurs"] = [B.pion(EG + 30 + 3 * (i // 2), -3.2 if i % 2 else -4.6, 0, random.choice([B.IVOIRE, B.BOIS, B.NOIR])) for i in range(12)]
    return res


def construire(B):
    random.seed(1836)
    B.obj["bois_clair"] = B.matiere("bois_clair", (.50, .27, .11), .7)
    B.obj["place"] = _place(B)
    B.obj["palais"] = [_palais(B, -112, -13, 80), _palais(B, 13, 112, 80)]
    B.obj["obelisque"] = P.obelisque(B)
    # capuchon doré d'aujourd'hui
    dore = B.matiere("or", (.95, .62, .16), .35, lueur=.5)
    o = B.mailles("dore")
    zf = P.OB_H - P.OB_PYR
    q, h = P.OB_HAUT + .03, P.OB_H + .04
    c = [(-q, -q), (q, -q), (q, q), (-q, q)]
    for i in range(4):
        o.face([(*c[i], zf), (*c[(i + 1) % 4], zf), (0, 0, h)], None, dore)
    B.obj["dore"] = o.fin()
    # viaduc en maçonnerie, tranché rouge du côté du piédestal
    o = B.mailles("viaduc")
    a, b, w = -96, -34, 3.6
    for y, s in ((-w, 1), (w, -1)):
        f = [(a, y, 0), (b, y, 0), (b, y, ZP - .1)]
        uv = [(a, 0), (b, 0), (b, ZP)]
        o.face(f if s > 0 else f[::-1], uv if s > 0 else uv[::-1], B.PIERRE)
    o.face([(a, -w, 0), (b, -w, ZP - .1), (b, w, ZP - .1), (a, w, 0)], None, B.DALLE)
    o.boite(b, -3.5, -w, w, 0, ZP - .1, B.PIERRE, B.DALLE)
    o.boite(-3.52, -3.45, -w, w, 0, ZP - .1, B.ROUGE)
    for x in range(-94, -4, 3):       # longrines et traverses
        z = ZP - .1 if x > b else (ZP - .1) * (x - a) / (b - a)
        o.boite(x, x + .5, -2.6, 2.6, z - .1, z + .1, B.BOIS)
    B.obj["viaduc"] = [o.fin()]
    # portique qui pivote au pied du piédestal
    X, Z = PIED
    o = B.mailles("portique", (X, 0, Z))
    for s in (-1, 1):
        for k in range(3):
            y = s * (4.2 + 1.5 * k)
            o.boite(X - .28, X + .28, y - .28, y + .28, Z, Z + MAT, B.obj["bois_clair"])
        for zz in (.6, 9, 17):
            y0, y1 = sorted((s * 3.7, s * 7.8))
            o.boite(X - .4, X + .4, y0, y1, Z + zz, Z + zz + .55, B.BOIS)
            for k in range(3):
                y = s * (4.2 + 1.5 * k)
                o.boite(X - .5, X - .38, y - .16, y + .16, Z + zz + .1, Z + zz + .42, B.ACIER)
    o.boite(X - .45, X + .45, -8, 8, Z + MAT - .4, Z + MAT + .5, B.BOIS)
    o.boite(X - .5, X + .5, -8.3, 8.3, Z - .45, Z + .35, B.BOIS)
    B.obj["portique"] = o.fin()
    o = B.mailles("appui")
    for s in (-1, 1):
        y0, y1 = sorted((s * 3.5, s * 8.6))
        o.boite(X - 1, X + 1.4, y0, y1, 0, Z - .4, B.PIERRE)
    B.obj["viaduc"].append(o.fin())
    corde = B.matiere("corde", (.62, .47, .27), .9)
    c1 = P.cable(B, corde, .07)
    c1.hide_render = True
    B.obj["haubans"] = [P.copie(B, c1, (0, 0, 0)) for _ in range(4)]
    B.obj["tirants"] = [P.copie(B, c1, (0, 0, 0)) for _ in range(10)]
    cab = _cabestan(B)
    cab.hide_render = True
    B.obj["cabestans"] = [P.copie(B, cab, (44 + 17 * r + 4 * (i % 2), -34 + 17 * i, 0)) for r in range(2) for i in range(5)]
    # foule : même carré de pions recopié
    f1, f2 = P.foule(B, 64, 12), P.foule(B, 64, 12, 9)
    f1.hide_render = f2.hide_render = True
    B.obj["foule"] = []
    for i in range(-13, 14):
        for j in range(-9, 7):
            x, y = 12 * i, 12 * j + 6
            if y > 74 or (abs(y) < 22 and x < 34) or (x > 26 and x < 84 and abs(y) < 48) or (abs(x) < 30 and abs(y) < 30):
                continue
            B.obj["foule"].append(P.copie(B, random.choice([f1, f2]), (x + random.uniform(-1, 1), y, 0), random.choice([0, pi / 2, pi])))
    # fêlures : éclats de bois et boulons qui sautent
    B.obj["eclats"] = []
    for i in range(22):
        o = B.mailles("eclat")
        lo = random.uniform(.25, .6)
        o.boite(-lo, lo, -.07, .07, -.05, .05, B.obj["bois_clair"] if i % 4 else B.ACIER)
        B.obj["eclats"].append((o.fin(), random.uniform(-3.2, 1.6), random.uniform(-3.4, .2), random.uniform(2.5, 7), random.uniform(0, .5), random.uniform(4, 14)))
    o = B.mailles("boulon")
    o.tube([(-.7, 1), (.2, 1)], .16, m=B.ACIER, seg=10)
    o.tube([(-1.0, 1), (-.7, 1), (-.69, .01)], .34, m=B.ACIER, seg=6)
    B.obj["boulons"] = [o.fin()]
    B.obj["boulons"] += [P.copie(B, B.obj["boulons"][0], (0, 0, 0)) for _ in range(5)]
    # personnages
    B.obj["lebas"] = B.pion(0, 0, 0, B.ROUGE)
    o = B.mailles("porte_voix")
    o.tube([(.15, .25), (.95, 1)], .26, m=B.LAITON, seg=16)
    B.obj["porte_voix"] = o.fin()
    B.obj["roi"] = B.pion(0, 0, 0, B.LAITON)
    o = B.mailles("couronne")
    o.anneau(0, 0, .15, .22, 0, .12, 0, 2 * pi, B.LAITON, seg=16)
    for i in range(6):
        a = 2 * pi * i / 6
        o.anneau(.19 * math.cos(a), .19 * math.sin(a), 0, .05, .1, .3, 0, 2 * pi, B.LAITON, ro1=.01, seg=6)
    B.obj["couronne"] = o.fin()
    B.obj["cour"] = [B.pion(BX + x, BY + 4.2, 8, m) for x, m in ((-2.4, B.NOIR), (2.3, B.MARINE))]
    o = B.mailles("rideau")
    ri = B.matiere("rideau", (.28, .012, .02), .85)
    for i in range(9):
        o.boite(-1.5 + .33 * i, -1.2 + .33 * i, -.05 - .05 * (i % 2), .05, 0, 6.6, ri)
    B.obj["rideau"] = o.fin()
    # drapeau planté au sommet
    o = B.mailles("drapeau")
    o.boite(-.04, .04, -.04, .04, 0, 3.4, B.BOIS)
    for k, m in enumerate((B.MARINE, B.IVOIRE, B.ROUGE)):
        o.boite(.05 + .75 * k, .8 + .75 * k, -.03, .03, 1.9, 3.3, m)
    B.obj["drapeau"] = o.fin()
    B.obj["egypte"] = _egypte(B)
    B.obj["promeneurs"] = [B.pion(x, y, 0, m) for x, y, m in ((7, 3, B.NOIR), (9, 4.2, B.IVOIRE), (-9, 7, B.MARINE), (12, -6, B.IVOIRE), (-13, -3, B.NOIR), (5, 14, B.MARINE))]
    for k in ("lampe_a", "lampe_b"):
        B.obj[k] = B.lampe((0, 0, 0), 0, (1, .62, .32), .6)


def _pose(ob, x, y, z, rot=(0, 0, 0)):
    ob.location, ob.rotation_euler, ob.hide_render = (x, y, z), rot, False


def _leve(B, deg, secousse=0):
    """Obélisque levé de deg degrés (0 = couché sur le viaduc, 90 = debout) ; portique et câbles suivent."""
    ob = B.obj
    th = math.radians(deg - 90)
    X = PIVOT[0] + P.OB_BAS * math.cos(th)
    Z = PIVOT[1] - P.OB_BAS * math.sin(th)
    _pose(ob["obelisque"], X, 0, Z, (0, th, 0))
    psi = math.radians(entre(-24, 52, deg / 90)) + secousse
    _pose(ob["portique"], PIED[0], 0, PIED[1], (0, psi, 0))
    haut = lambda y: (PIED[0] + MAT * math.sin(psi), y, PIED[1] + MAT * math.cos(psi))
    for i, (c, y) in enumerate(zip(ob["haubans"], (-6, -2, 2, 6))):
        h = 17.5
        P.tendre(c, (X + h * math.sin(th) + 0 * i, (-.95 if y < 0 else .95), Z + h * math.cos(th)), haut(y))
    for i, c in enumerate(ob["tirants"]):
        k = ob["cabestans"][i].location
        P.tendre(c, haut(-7 + 14 * (i % 5) / 4), (k.x, k.y, 1.0))


def _lebas(B, x, y, z, parle=True):
    _pose(B.obj["lebas"], x, y, z)
    if parle:
        _pose(B.obj["porte_voix"], x, y - .05, z + 1.46, (0, -.12, -.35))


def etat(B, plan, u):
    ob = B.obj
    egypte, moderne = plan == 2, plan == 9
    paris = not egypte
    B.montrer(ob["place"] + ob["palais"], paris)
    B.montrer(ob["viaduc"] + [ob["portique"], ob["obelisque"]] + ob["haubans"] + ob["tirants"] + ob["cabestans"], paris)
    B.montrer(ob["foule"], paris and not moderne)
    B.montrer(ob["egypte"] + ob["haleurs"] + [ob["proue"], ob["ob_egypte"]], egypte)
    B.montrer([x[0] for x in ob["eclats"]] + ob["boulons"], False)
    B.montrer([ob[k] for k in ("lebas", "porte_voix", "roi", "couronne", "rideau", "drapeau", "dore")] + ob["promeneurs"], False)
    B.montrer(ob["cour"], plan == 5)
    ob["lampe_a"].data.energy = ob["lampe_b"].data.energy = 0
    B.soleil.data.color = JOUR
    B.soleil_vers((56, 0, -35), 4.0)
    k = lisse(u)
    for i, c in enumerate(ob["cabestans"]):
        c.rotation_euler = (0, 0, (1 if i % 2 else -1) * (.3 * i))
    e = []
    if plan == 0:                       # sous la pierre : elle penche au-dessus de sa tête
        deg = 33 + 1.2 * math.sin(u * 5) + .15 * math.sin(u * 60)
        _leve(B, deg)
        _lebas(B, -8.2, -.6, ZP)
        ob["lampe_a"].location, ob["lampe_a"].data.energy = (-10.5, -3.4, ZP + 1.6), 330
        B.camera((entre(-14.5, -17, k), entre(-7.5, -15, k), ZP + entre(1.3, 1.0, k)), (entre(-8.6, -9, k), 0, ZP + entre(1.5, 2.6, k)), entre(27, 29, k), flou=.4)
    elif plan == 1:                     # couché : la pierre, la machine, les hommes
        _leve(B, 0)
        _lebas(B, entre(-21, -13, u), -2.7, ZP, False)
        B.camera((entre(-37, -46, k), entre(-20, -52, k), entre(15, 27, k)), (entre(-17, 2, k), 0, entre(10, 11, k)), entre(34, 38, k), flou=.5)
        if .16 < u < .62:
            e.append(("23 M, 230 TONNES", (-12, -1.2, ZP + 2.3), "h"))
    elif plan == 2:                     # l'avant du bateau s'écarte, l'obélisque entre
        q = part(u, .12, .42)
        ob["proue"].location = (3.5 * q, -11.5 * q, 0)
        ob["proue"].rotation_euler = (0, 0, 0)
        g = part(u, .38, .97)
        _pose(ob["ob_egypte"], EG + entre(47, 13.6, g), .2, 2.0, (0, -pi / 2, 0))
        for i, h in enumerate(ob["haleurs"]):
            _pose(h, EG + entre(40, 8, g) + 2.6 * (i // 2), -3.4 if i % 2 else -5.0, abs(math.sin(u * 22 + i)) * .12)
        _pose(ob["lebas"], EG + 11.5, .9, 5.3)
        B.soleil_vers((52, 0, -28), 4.6)
        B.camera((EG + entre(29, 25, k), entre(-38, -50, k), entre(13, 19, k)), (EG + entre(16, 14, k), 2, entre(1.6, 2, k)), entre(34, 34, k), flou=.4)
        if .14 < u < .56:
            e.append(("L'AVANT DÉCOUPÉ", (EG + 18 + 3.5 * q, -11.5 * q, 5.6), "h"))
        elif u > .6:
            e.append(("LOUXOR, ÉGYPTE", (EG - 14, 40, 20), "h"))
    elif plan == 3:                     # les cabestans tournent
        _leve(B, entre(0, 5, k))
        for i, c in enumerate(ob["cabestans"]):
            c.rotation_euler.z = .3 * i + 1.25 * u
        _lebas(B, 49.5, -25.6, 0)
        B.camera((entre(63, 78, k), entre(-33, -44, k), entre(6.5, 16, k)), (entre(45, 34, k), entre(-15, -4, k), entre(-.2, 2.5, k)), entre(28, 33, k), flou=.4)
        if u > .4:
            e.append(("350 ARTILLEURS", (48, -17, 2.4), "h"))
    elif plan == 4:                     # la pointe décolle
        _leve(B, entre(5, 24, k))
        for i, c in enumerate(ob["cabestans"]):
            c.rotation_euler.z = .3 * i + 1.25 + u
        _lebas(B, -14 + 1.5 * u, -2.9, ZP)
        B.camera((entre(-33, -45, k), entre(-17, -50, k), entre(11.5, 21, k)), (entre(-19, -5, k), 0, entre(11.5, 9.5, k)), entre(34, 38, k), flou=.5)
    elif plan == 5:                     # le roi derrière son rideau
        _leve(B, 28)
        s = part(u, .35, .6) - .75 * part(u, .72, .9)
        x = BX + entre(-2.2, .15, s)
        _pose(ob["roi"], x, BY + 4.4, 8)
        _pose(ob["couronne"], x, BY + 4.4, 9.66)
        _pose(ob["rideau"], BX - 2.0, BY + 3.9, 8)
        ob["lampe_a"].location, ob["lampe_a"].data.energy = (BX + 1, BY - 1.5, 11), 500
        B.soleil_vers((50, 0, -20), 3.4)
        B.camera((BX + entre(4.4, 2.2, k), BY - entre(10, 7, k), entre(10.4, 10.6, k)), (BX - .5, BY + 4, entre(9.4, 9.1, k)), 40, flou=.4)
        if .42 < u < .85:
            e.append(("LOUIS-PHILIPPE", (x, BY + 4.2, 10.0), "h"))
    elif plan == 6:                     # le bois craque
        t = part(u, .05, .2)
        choc = (.010 * math.sin(u * 75) + .006 * math.sin(u * 131)) * t
        _leve(B, 46 + .6 * math.sin(u * 40) * t, choc)
        _lebas(B, -5.4, -1.4, ZP)
        ob["lampe_a"].location, ob["lampe_a"].data.energy = (-1.0, -9.5, ZP + 3), 500
        for i, (o, vx, vy, vz, t0, r) in enumerate(ob["eclats"]):
            v = (u - .12 - t0) * 2.6
            if v > 0:
                z = 10.4 + vz * v - 4.9 * v * v
                if z > .1:
                    _pose(o, 5.3 + vx * v, -5.5 + vy * v, z, (r * v, r * v * .7, i))
        for i, b in enumerate(ob["boulons"]):
            v = max(0, u - .2 - .1 * i) * 2.4
            _pose(b, 5.0 - 2.6 * v, -7.2 + 1.5 * (i % 3) - .8 * v, 10.6 + 1.2 * (i // 3) + 2.5 * v - 4.9 * v * v, (9 * v, .9 * min(1, v * 3) + 4 * v, 0))
            b.hide_render = b.location.z < .2
        B.camera((entre(-7, -5, k), entre(-24, -21, k), entre(10.4, 10.2, k)), (entre(.4, .7, k), -2.5, entre(10, 9.8, k)), entre(31, 30, k), flou=.25)
    elif plan == 7:                     # toujours dessous
        _leve(B, 52 + 1.5 * u + .12 * math.sin(u * 60))
        _lebas(B, -5.0, -.8, ZP)
        ob["lampe_a"].location, ob["lampe_a"].data.energy = (-7.5, -3.6, ZP + 2), 260
        B.camera((entre(-26, -10.5, k), entre(-19, -7.0, k), entre(ZP + 6, ZP + 1.0, k)), (entre(-6, -5.0, k), 0, entre(ZP + 5, ZP + 1.8, k)), entre(34, 26, k), flou=.4)
        if u > .55:
            e.append(("LEBAS", (-5.0, -.8, ZP + 1.7), "h"))
    elif plan == 8:                     # il se pose
        _leve(B, entre(74, 90, part(u, 0, .5)))
        _lebas(B, -7.5, -2.4, ZP)
        if u > .55:
            v = part(u, .55, .7)
            _pose(ob["drapeau"], 0, 0, ZP + P.OB_H - .1 - 2 * (1 - v))
        for i, c in enumerate(ob["cabestans"]):
            c.rotation_euler.z = .3 * i + 2.2 + u
        B.camera((entre(-26, -38, k), entre(-30, -47, k), entre(6, 11, k)), (entre(-3, 0, k), 0, entre(17.5, 14.5, k)), entre(30, 31, k), flou=.5)
        if u > .5:
            e.append(("230 TONNES DEBOUT", (0, 0, ZP + 14), "d"))
    else:                               # aujourd'hui : au pied, la tête levée
        B.montrer(ob["viaduc"] + [ob["portique"]] + ob["haubans"] + ob["tirants"] + ob["cabestans"], False)
        _pose(ob["obelisque"], 0, 0, ZP)
        _pose(ob["dore"], 0, 0, ZP)
        B.montrer(ob["promeneurs"], True)
        _pose(ob["lebas"], entre(-6.6, -5.6, part(u, 0, .5)), -3.6, 0)
        B.soleil.data.color = NUIT
        B.soleil_vers((52, 0, -50), 2.6)
        ob["lampe_a"].location, ob["lampe_a"].data.energy = (-5, -6.5, 1.2), 900
        ob["lampe_b"].location, ob["lampe_b"].data.energy = (-7, -8, 9), 5000
        B.camera((entre(-27, -11, k), entre(-33, -10.5, k), entre(5, 1.2, k)), (entre(0, -3.0, k), entre(0, -1.5, k), entre(11, 3.1, k)), entre(30, 22, k), flou=.4)
    return e
