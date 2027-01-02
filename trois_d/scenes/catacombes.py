"""Perdu dans les catacombes : les galeries suivent les rues de Paris, et portent leurs noms. Sortie : la rue d'Enfer."""
import math
import random

from ..base import entre, lisse, part, pi
from .. import decor_catacombes as D
from .. import decor_paris as P

EPISODE = {
    "titre": "Perdu dans les catacombes de Paris : gauche ou droite ?",
    "accroche": [("PERDU DANS LES CATACOMBES", 1), ("GAUCHE OU DROITE ?", 0)],
    "phrases": [
        {"voix": "Tu es perdu dans les catacombes de Paris. Gauche, ou droite ?", "plan": 0, "rouge": ["perdu", "catacombes", "gauche", "droite"]},
        {"voix": "À droite… des millions de morts.", "plan": 1, "rouge": ["millions", "morts"]},
        {"voix": "Demi-tour ! Mais autour, près de 300 kilomètres de galeries.", "plan": 2, "rouge": ["300", "kilomètres"]},
        {"voix": "Crier ? La rue est 20 mètres plus haut.", "plan": 3, "rouge": ["20", "mètres"]},
        {"voix": "Et ta lampe faiblit…", "plan": 4, "rouge": ["faiblit"]},
        {"voix": "Sauf que là, sur le mur… un nom de rue !", "plan": 5, "rouge": ["nom", "rue"]},
        {"voix": "Depuis 1777, des galeries suivent les rues, juste en dessous. Paris a son double !", "plan": 6, "rouge": ["1777", "double"]},
        {"voix": "À gauche, c'est la rue… d'Enfer. Tu fonces !", "plan": 7, "rouge": ["gauche", "enfer", "denfer"]},
        {"voix": "130 marches… et tu respires.", "plan": 8, "rouge": ["130", "marches"]},
        {"voix": "Place d'Enfer : aujourd'hui, Denfert-Rochereau !", "plan": 9, "rouge": ["enfer", "denfer", "denfertrochereau", "denfert"]},
        {"voix": "Toi, tu étais parti à gauche ?", "plan": 10, "rouge": ["gauche"]},
    ],
    "description": "Sous Paris courent près de 300 kilomètres de galeries d'anciennes carrières. En 1774, la rue d'Enfer s'effondre en partie. Le 4 avril 1777, Louis XVI crée l'Inspection des carrières : "
                   "ses ingénieurs consolident le sous-sol avec des galeries qui suivent le plan des rues, et des plaques qui portent leurs noms. Un deuxième Paris, sous le premier ! "
                   "À partir de 1786, une partie devient l'ossuaire où reposent plusieurs millions de Parisiens. La place d'Enfer a été rebaptisée Denfert-Rochereau en 1879, presque sans changer de son. "
                   "L'escalier de l'entrée compte 130 marches. Et toi, gauche ou droite ?\n\n"
                   "Attention : se promener dans les carrières en dehors du musée des Catacombes est interdit et dangereux.\n"
                   "Animation 3D : l'histoire de la personne perdue est imaginée ; le carrefour, la plaque, le labyrinthe, l'escalier et la place sont schématiques.",
    "hashtags": ["#Catacombes", "#Paris", "#Souterrain", "#HistoireDeFrance", "#3D"],
    "sources": ["Musée des Catacombes de Paris, dossier pédagogique (galeries qui « suivent le plan des rues », « plaques portant le nom des rues en surface », 20 mètres sous terre, 130 marches) : catacombes.paris.fr",
                "Musée des Catacombes de Paris, dossier de presse 2026 (4 avril 1777, plusieurs millions de Parisiens, 130 marches) : catacombes.paris.fr",
                "Sortir à Paris, « Sous Paris, une équipe inspecte 300 kilomètres de galeries » (effondrement de la rue d'Enfer, 17 décembre 1774) : sortiraparis.com",
                "Ville de Paris, « 1 lieu, 3 histoires : la place Denfert-Rochereau » (place d'Enfer, renommée en 1879 ; entrée des Catacombes dans un pavillon de la barrière d'Enfer) : paris.fr",
                "Gilles Thomas, annales.org (« doublure » du Paris du siècle des Lumières, noms de rues sous terre)"],
    "musique": "filature.mp3",
}

NUIT, JOUR, AUBE = (.50, .66, 1), (1, .77, .53), (1, .66, .42)
MY, AX = D.MY, D.AX
PLX, PLZ = -1.5, 3.17                     # la plaque, au-dessus de l'arche de gauche
NA = D.NM


def construire(B):
    random.seed(1777)
    ob = B.obj
    M = D.matieres(B)
    ob["carrefour"] = D.carrefour(B)
    ob["ossuaire"] = D.ossuaire(B)
    ob["laby"], ob["glaby"] = D.labyrinthe(B)
    ob["bas"], ob["haut"], ob["gd"] = D.double(B)
    ob["coupe"], ob["place"] = D.coupe(B), D.place(B)
    ob["rue_enfer"] = D.plaque(B, "RUE D'ENFER", 1.9, .50, .25, gravee=True)
    ob["rue_enfer"][0].location = (PLX, MY, PLZ)
    ob["p_enfer"] = D.plaque(B, "PLACE\nD'ENFER", 2.5, 1.15, .42)
    ob["p_denfert"] = D.plaque(B, "PLACE\nDENFERT-\nROCHEREAU", 2.5, 1.5, .36)
    o = B.mailles("poteau")
    o.boite(-.05, .05, -.0, .1, 0, 3.0, B.NOIR)
    ob["poteau"] = o.fin()
    # poussière qui cache la plaque
    ob["croute"], r = [], random.Random(5)
    for i in range(12):
        for j in range(4):
            o = B.mailles("croute")
            n = 7
            e = r.uniform(.10, .13)
            f = [(e * math.cos(2 * pi * k / n) * r.uniform(.85, 1.15), 0, e * .85 * math.sin(2 * pi * k / n) * r.uniform(.85, 1.15)) for k in range(n)]
            g = [(x * .7, -.03, z * .7) for x, _, z in f]
            o.face(g, None, M["poussiere"])
            for k in range(n):
                o.face([f[k], f[(k + 1) % n], g[(k + 1) % n], g[k]], None, M["poussiere"])
            ob["croute"].append((o.fin(), PLX - .92 + 1.84 * (i + .5) / 12 + r.uniform(-.02, .02), PLZ - .24 + .48 * (j + .5) / 4, r.random(), i))
    ob["toi"] = B.pion(0, 0, 0, B.ROUGE)
    ob["lant"] = D.lanterne(B)
    ob["gens"] = [B.pion(0, 0, 0, m) for m in (B.NOIR, B.IVOIRE, B.MARINE, B.IVOIRE, B.NOIR, B.MARINE)]
    ob["ldir"] = B.lampe((0, 0, 0), 0, (1, .62, .30), .05)
    for k in ("l1", "l2", "l3", "l4"):
        ob[k] = B.lampe((0, 0, 0), 0, (1, .70, .42), .3)


def _pose(o, x, y, z, rot=(0, 0, 0), k=1.0):
    o.location, o.rotation_euler = (x, y, z), rot
    o.scale = k if isinstance(k, tuple) else (k, k, k)
    o.hide_render = False


def _lampe(B, nom, pos, e, c=(1, .70, .42)):
    B.obj[nom].location, B.obj[nom].data.energy, B.obj[nom].data.color = pos, e, c


def _saut(u, n):
    return abs(math.sin(u * pi * n))


def _toi(B, x, y, z, t, e=90, cote=(.42, -.12), haut=1.02, k=1.0, saut=0.0, penche=(0, 0)):
    """Le pion et sa lanterne, qui éclaire tout."""
    ob = B.obj
    _pose(ob["toi"], x, y, z + saut, (penche[0], penche[1], 0), k)
    lx, ly, lz = x + cote[0] * k, y + cote[1] * k, z + saut + haut * k + .02 * math.sin(5 * t)
    _pose(ob["lant"], lx, ly, lz, (.10 * math.sin(4 * t), .12 * math.sin(3.1 * t), 0), k)
    v = 1 + .06 * math.sin(17 * t) + .04 * math.sin(29 * t)
    _lampe(B, "ldir", (lx, ly, lz - .2 * k), e * v, (1, .62, .30))


def _carrefour(B, t, x=0.0, y=-.5, saut=0.0, e=185, propre=False, penche=(0, 0)):
    ob = B.obj
    _toi(B, x, y, 0, t, e, saut=saut, penche=penche)
    _lampe(B, "l1", (0, -5.5, 4.2), 60, (.55, .70, 1))
    _lampe(B, "l2", (-AX, MY + 6, 2.0), 9, (.45, .62, 1))
    _lampe(B, "l3", (AX, MY + 6, 2.0), 9, (1, .32, .16))
    B.montrer(ob["rue_enfer"], True)
    if not propre:
        for c, px, pz, h, i in ob["croute"]:
            _pose(c, px, MY - .066, pz)


CAM0 = ((0, -7.3, 1.85), (0, MY, 1.30), 29)


def etat(B, plan, u):
    ob, e = B.obj, []
    k, t = lisse(u), u * 3
    for nom, plans in (("carrefour", (0, 4, 5, 7, 10)), ("ossuaire", (1,)), ("laby", (2,)), ("coupe", (3, 8)), ("place", (9,)),
                       ("rue_enfer", ()), ("p_enfer", ()), ("p_denfert", ())):
        B.montrer(ob[nom], plan in plans)
    B.montrer([ob["bas"], ob["haut"]], plan == 6)
    B.montrer([c[0] for c in ob["croute"]] + ob["gens"] + [ob["poteau"]], False)
    for l in ("ldir", "l1", "l2", "l3", "l4"):
        ob[l].data.energy = 0
    B.soleil.data.color = NUIT
    B.soleil_vers((50, 0, -30), 0)
    B.contre.data.energy = 0 if plan in (0, 1, 4, 5, 7, 10) else .5
    if plan in (0, 10):                   # le carrefour : il regarde à gauche, à droite
        x = .32 * math.sin(2 * pi * u) if plan == 0 else .32 * math.sin(2 * pi * u) * (1 - u)
        _carrefour(B, t if plan == 0 else t - 3, x, -.5, .05 * _saut(u, 4), penche=(0, .16 * math.sin(2 * pi * u)))
        q = k if plan == 0 else 1 - k
        (cx, cy, cz), cib, f = CAM0
        B.camera((cx, cy + .9 * q, cz), (0, MY, cib[2]), f, flou=0)
        if plan == 0 and u > .45 or plan == 10:
            e += [("GAUCHE ?", (-AX, MY, 1.55), "h"), ("DROITE ?", (AX, MY, 1.55), "h")]
    elif plan == 1:                       # à droite : le mur d'ossements
        y = entre(-5.0, -1.9, part(u, 0, .55))
        r = part(u, .58, .75)
        _toi(B, -.45 - .1 * r, y - .5 * r, 0, t, 130, saut=.10 * _saut(part(u, 0, .55), 4) + .25 * _saut(part(u, .58, .75), 1), penche=(.18 * r, 0))
        _lampe(B, "l1", (0, -6, 3.2), 26, (.55, .70, 1))
        B.camera((entre(.35, .25, k), y - entre(5.0, 5.2, k), entre(1.9, 2.1, k)), (entre(.1, 0, k), 0, entre(.95, 1.05, k)), 28, flou=0)
    elif plan == 2:                       # le labyrinthe sans fin
        g = ob["glaby"][0, 0]
        x, y = g[0] + .2 * math.sin(6 * t), g[1] + .2 * math.cos(5 * t)
        B.soleil_vers((38, 0, -35), entre(.9, 1.5, k))
        _toi(B, x, y, 0, t, entre(260, 2600, k), saut=.2 * _saut(u, 7), k=1.25)
        _lampe(B, "l1", (x, y - 1, 9), 1400 * k, (1, .62, .30))
        q = part(u, .08, 1)
        h = entre(10, 70, q ** 1.3)
        B.camera((x + .5, y - h * .62, h), (x, y + h * entre(.02, .10, q), 0), 32, flou=0)
        if u > .55:
            e.append(("PRÈS DE 300 KM", (x, y, 1), "h"))
    elif plan == 3:                       # en coupe : 20 m de terre au-dessus de toi
        x = -2.2
        B.soleil.data.color = (.95, .88, .85)
        B.soleil_vers((55, 0, -28), 2.0)
        q = part(u, .10, .82)
        _toi(B, x, .7, D.GZ, t, 120, saut=.32 * _saut(u, 5))
        _lampe(B, "l2", (-4.3, 1.0, 3.3), 160)
        _lampe(B, "l3", (8.6, 1.0, 3.3), 160)
        for i, p in enumerate(ob["gens"][:5]):
            s = -1 if i % 2 else 1
            _pose(p, -9 + 4.1 * i + s * 2.2 * u, .9 + .5 * (i % 3), .16, (0, .05 * math.sin(20 * u + i), 0))
        z = entre(D.GZ + 1.3, -12.3, q)
        B.camera((entre(-1.5, .5, q), -entre(7.6, 33, q), z + entre(.9, 2.2, q)), (entre(-1.8, -.6, q), 0, z), entre(32, 30, q), flou=0)
        if u > .55:
            e.append(("20 MÈTRES", (-5.6, -.1, -9.5), "g"))
    elif plan == 4:                       # la lampe baisse
        v = entre(1, .16, part(u, .1, .9)) * (1 if math.sin(40 * u) + math.sin(23 * u) > -.9 else .35)
        y = entre(-7.2, -6.2, u)
        _toi(B, 0, y, 0, t, 75 * v, cote=(-.44, .12), saut=.05 * _saut(u, 3))
        _lampe(B, "l1", (0, -3.2, 4.6), 42, (.50, .66, 1))
        _lampe(B, "l2", (0, -13, 3.5), 22, (.45, .60, 1))
        B.camera((entre(-.5, -.3, k), entre(-1.2, -1.9, k), 1.5), (0, -9, entre(.75, .70, k)), 30, flou=0)
    elif plan == 5:                       # la poussière tombe : un nom apparaît
        x, y = entre(-.55, -.72, k), entre(.9, 1.75, part(u, 0, .4))
        _carrefour(B, t, x, y, .05 * _saut(u, 2), e=entre(26, 95, part(u, .05, .5)), propre=True)
        _toi(B, x, y, 0, t, entre(26, 95, part(u, .05, .5)), cote=(-.50, .15), haut=entre(1.1, 2.05, part(u, .1, .45)))
        for c, px, pz, h, i in ob["croute"]:
            d = .30 + .30 * i / 12 + .10 * h
            q = max(0, min(1, (u - d) / .22))
            _pose(c, px, MY - .066 - .35 * q, pz - 3.2 * q * q, (3 * q * (h - .5), 2 * q * h, 0))
            c.hide_render = q >= 1
        B.camera((entre(-.2, -.9, k), entre(-4.4, -3.6, k), entre(2.1, 2.3, k)), (entre(-1.0, -1.25, k), MY, entre(1.35, 1.75, k)), 30, flou=0)
    elif plan == 6:                       # la ville se soulève : le même plan en dessous
        B.soleil.data.color = JOUR
        B.soleil_vers((46, 0, -38), 2.3)
        q = part(u, .10, .62)
        h = entre(5.3, 34, q)
        ob["bas"].location.z = 0
        ob["haut"].location.z = h
        g = ob["gd"]
        a, b = g[0, -2], g[0, -1]
        f = part(u, .35, 1)
        x, y = entre(a[0], b[0], .25 + .6 * f), entre(a[1], b[1], .25 + .6 * f)
        _toi(B, x, y, 0, t, 900 * part(u, .1, .5), saut=.25 * _saut(f, 7), k=2.6)
        _lampe(B, "l1", (-18, -58, 20), 12000 * q, (1, .74, .48))
        _lampe(B, "l2", (22, -56, 18), 9000 * q, (1, .74, .48))
        B.camera((entre(18, 34, k), -entre(112, 142, k), entre(66, 78, k)), (entre(2, 0, k), 0, entre(-12, -8, k)), entre(33, 34, k), flou=0)
        if u > .55:
            e += [("LES RUES", (-6, -38, h + 9), "h"), ("LES GALERIES", (26, -38, 3.2), "h")]
    elif plan == 7:                       # à gauche, toute !
        q = part(u, .30, .98)
        x = entre(-.72, -AX, part(u, .25, .5))
        y = entre(1.3, 9.5, q ** 1.4)
        _carrefour(B, t, x, y, .14 * _saut(q, 6), e=100, propre=True, penche=(-.10 * (q > .02), 0))
        _toi(B, x, y, 0, t, 110, saut=.14 * _saut(q, 6), penche=(-.10 * (q > .02), 0))
        _lampe(B, "l4", (-1.1, .6, 3.0), 34, (1, .70, .40))
        B.camera((entre(-.9, -1.35, k), entre(-3.6, -1.9, k), entre(2.2, 2.0, k)), (-1.45, MY, entre(1.35, 1.75, k)), 30, flou=0)
    elif plan == 8:                       # l'escalier en colimaçon, jusqu'à la rue
        B.soleil.data.color = (.95, .88, .85)
        B.soleil_vers((55, 0, -28), 2.0)
        q = part(u, .0, .96)
        m = entre(18, NA - 2, q)
        a = D.ANG(m) + .22
        x, y, z = D.SX + 1.0 * math.cos(a), 1.0 * math.sin(a), D.GZ + 20 * (m + 1) / NA
        _toi(B, x, y, z, t, 90, cote=(.34, -.2), saut=.05 * _saut(q, 30))
        _lampe(B, "l2", (-4.3, 1.0, 3.3), 160)
        _lampe(B, "l3", (8.6, 1.0, 3.3), 160)
        _lampe(B, "l1", (D.SX, -4.5, z + 2.5), 160, (1, .74, .48))
        for i, p in enumerate(ob["gens"][:4]):
            _pose(p, (-8.5, -2.2, 7.2, 10.5)[i], 1.3 + .4 * (i % 2), .16)
        w = part(u, .55, 1)
        B.camera((D.SX - entre(3.5, 4.5, k), -entre(13, 17, w), z + entre(3.2, 4.0, k)), (D.SX - .1, 0, z + entre(.3, 1.6, w)), 31, flou=0)
        if u < .8:
            e.append(("130 MARCHES", (D.SX + D.SR, -.1, z - 1.5), "d"))
    else:                                 # plan 9 : la place, et son nom qui bascule
        B.soleil.data.color = AUBE
        B.soleil_vers((62, 0, -35), 2.6)
        q = part(u, 0, .45)
        y = entre(1.6, -4.6, q)
        s = .12 * _saut(q, 5) + .35 * _saut(part(u, .55, .95), 2)
        _pose(ob["toi"], .55, y, s)
        _pose(ob["lant"], .97, y - .12, s + 1.02)
        _lampe(B, "l2", (-4.2, -3.9, 3.2), 260)
        _lampe(B, "l3", (4.6, -3.9, 3.2), 260)
        _lampe(B, "l4", (0, 1.6, 3.4), 200)
        _lampe(B, "l1", (-1.5, -10.5, 3.6), 130)
        px, py, pz = -1.45, -5.0, 3.35
        _pose(ob["poteau"], px, py + .06, 0)
        b = part(u, .50, .66)             # la plaque tourne sur elle-même
        for nom, vu, a in (("p_enfer", b < .5, pi * b), ("p_denfert", b >= .5, pi * (b - 1))):
            B.montrer(ob[nom], vu)
            ob[nom][0].location, ob[nom][0].rotation_euler = (px, py, pz), (0, 0, a)
        for i, p in enumerate(ob["gens"]):
            _pose(p, (-6.5, 4.0, 6.8, -9, 8.5, 3.2)[i] + (.6 if i % 2 else -.6) * u, (-2.5, -1.8, -4, -6, 1, -7.5)[i] + (2 if i == 5 else 0), 0)
        B.camera((entre(1.2, .2, k), entre(-15, -14.2, k), 2.3), (entre(-.3, -.35, k), 0, entre(3.3, 2.7, k)), 29, flou=0)
    return e
