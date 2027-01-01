"""La porte cachée de la chambre de la Reine, à Versailles : la fuite de Marie-Antoinette, le matin du 6 octobre 1789."""
import math
import random

from ..base import entre, lisse, part, pi
from .. import decor_versailles as V

EPISODE = {
    "titre": "Versailles : la porte secrète qui a sauvé la reine",
    "accroche": [("LA PORTE SECRÈTE", 1), ("DE MARIE-ANTOINETTE", 0)],
    "phrases": [
        {"voix": "À Versailles, Marie-Antoinette s'enfuit… par une porte cachée dans le mur !", "plan": 0, "rouge": ["cachée", "mur"]},
        {"voix": "6 heures du matin : la foule est déjà dans l'escalier.", "plan": 1, "rouge": ["foule", "escalier"]},
        {"voix": "« Fuyez chez le roi ! »", "plan": 2, "rouge": ["fuyez", "roi"]},
        {"voix": "Derrière la tenture, un passage y mène.", "plan": 3, "rouge": ["passage"]},
        {"voix": "Sauf qu'au bout… c'est fermé !", "plan": 4, "rouge": ["fermé"]},
        {"voix": "Elle frappe, de toutes ses forces… Un valet ouvre enfin.", "plan": 5, "rouge": ["frappe", "ouvre"]},
        {"voix": "Elle court chez le roi. Personne !", "plan": 6, "rouge": ["personne"]},
        {"voix": "Lui aussi a son passage secret, juste en dessous… Il est parti la sauver !", "plan": 7, "rouge": ["dessous", "sauver"]},
        {"voix": "Il arrive : le lit est vide.", "plan": 8, "rouge": ["vide"]},
        {"voix": "Ils finissent par se retrouver, vivants.", "plan": 9, "rouge": ["vivants"]},
        {"voix": "La porte, elle, est toujours là. Tu l'aurais remarquée ?", "plan": 10, "rouge": ["toujours", "remarquée"]},
    ],
    "description": "Le 6 octobre 1789, vers 6 heures du matin, la foule venue de Paris entre dans le château de Versailles et monte par l'escalier de la Reine. "
                   "Prévenue par un garde, une femme de chambre ferme les portes et presse Marie-Antoinette de fuir chez le roi. La reine prend la porte cachée à gauche de son lit, "
                   "mais celle qui donne sur l'antichambre de l'Œil-de-bœuf est fermée : elle doit frapper jusqu'à ce qu'un serviteur l'entende. "
                   "Au même moment, Louis XVI part la chercher par un autre couloir, le passage du Roi… et ne la trouve pas. La famille se rejoint ensuite chez le roi. "
                   "La porte se voit toujours dans la chambre de la Reine. Et toi, tu l'aurais remarquée ?\n\n"
                   "Animation 3D : le plan du château est simplifié (pièces alignées, distances raccourcies), les décors et les personnages sont schématiques.",
    "hashtags": ["#Versailles", "#MarieAntoinette", "#PassageSecret", "#HistoireDeFrance", "#3D"],
    "sources": ["Récit du matin du 6 octobre 1789 (6 heures, escalier de marbre, portes fermées, porte close de l'Œil-de-bœuf, serviteur, passage du Roi, famille réunie) : château de Versailles, fiche thématique « Les journées d'octobre 1789 »",
                "Porte à gauche du lit, prise par la reine le 6 octobre 1789 : château de Versailles, Google Arts & Culture, « Tour of the Queen's Chamber »",
                "« Elles frappèrent de toutes leurs forces », porte fermée de l'autre côté, roi absent de sa chambre, parti par les couloirs sous l'Œil-de-bœuf : Mme Campan, Mémoires, livre II, chapitre II"],
    "musique": "thriller.mp3",
}

AUBE, CHAUD = (.52, .66, 1), (1, .77, .53)
PX = (V.PX0 + V.PX1) / 2
Z2 = -3.15                           # sol du passage du Roi
LAMPES = ("l_reine", "l_lit", "l_passage", "l_passage2", "l_oeil", "l_roi", "l_sous", "l_esc", "l_porte", "l_anti")


def _couronne(B, p, t=1):
    o = B.mailles("couronne")
    o.anneau(0, 0, .17, .215, 1.60, 1.70, 0, 2 * pi, B.LAITON, seg=20)
    for i in range(8):
        a = 2 * pi * i / 8
        x, y = .195 * math.cos(a), .195 * math.sin(a)
        o.anneau(x, y, 0, .045, 1.70, 1.82, 0, 2 * pi, B.LAITON, ro1=.004, seg=6)
    c = o.fin()
    c.parent = p
    return c


def _bonnet(B, p, m):
    o = B.mailles("bonnet")
    o.anneau(0, 0, 0, .27, 1.55, 1.60, 0, 2 * pi, m, seg=18)
    o.anneau(0, 0, 0, .235, 1.60, 1.78, 0, 2 * pi, m, ro1=.12, seg=18)
    c = o.fin()
    c.parent = p
    return c


def construire(B):
    random.seed(1789)
    ob = B.obj
    ob.update(V.chateau(B))
    ob["reine_p"] = B.pion(0, 0, 0, B.ROUGE)
    ob["roi_p"] = B.pion(0, 0, 0, B.LAITON, 1.8)
    ob["cr"], ob["cl"] = _couronne(B, ob["reine_p"]), _couronne(B, ob["roi_p"])
    ob["cl"].scale = (1.06, 1.06, 1.06)
    ob["femme"] = B.pion(0, 0, 0, B.MARINE, 1.65)
    ob["bonnet"] = _bonnet(B, ob["femme"], B.mats["linge"])
    ob["valet"] = B.pion(0, 0, 0, B.NOIR)
    ob["enfants"] = [B.pion(0, 0, 0, B.IVOIRE, t) for t in (1.25, .95)]
    # lanterne du roi
    o = B.mailles("lanterne_roi")
    o.anneau(0, 0, 0, .09, 0, .2, 0, 2 * pi, B.mats["flamme_b"], seg=10)
    o.anneau(0, 0, 0, .12, .2, .27, 0, 2 * pi, B.LAITON, ro1=.03, seg=10)
    o.anneau(0, 0, 0, .12, -.04, 0, 0, 2 * pi, B.LAITON, seg=10)
    ob["lanterne_roi"] = o.fin()
    # verrou de la porte, couverture jetée, coups frappés
    o = B.mailles("couverture", (0, 0, 0))
    o.boite(-1.3, .5, -.9, .9, .0, .12, B.mats["soie_roi"])
    o.boite(-1.0, .2, -1.1, .5, .12, .22, B.mats["linge"])
    ob["jetee"] = o.fin()
    o = B.mailles("couverture2")
    o.boite(-1.3, .5, -.9, .9, .0, .12, B.mats["soie"])
    o.boite(-1.0, .2, -1.1, .5, .12, .22, B.mats["linge"])
    ob["jetee2"] = o.fin()
    o = B.mailles("matelas")                     # les valets dormaient dans l'antichambre
    o.boite(-17.5, -14.9, 12.1, 13.1, 0, .24, B.mats["linge"])
    ob["matelas"] = o.fin()
    ob["ondes"] = []
    rouge = B.matiere("onde", (1, .05, .05), lueur=4)
    for i in range(3):
        o = B.mailles("onde")
        o.anneau(0, 0, .93, 1, -.012, .012, 0, 2 * pi, rouge, seg=40)
        ob["ondes"].append(o.fin())
    # la foule de l'escalier : pions et torches
    mats = [B.NOIR, B.BOIS, B.IVOIRE, B.MARINE, B.QUAI]
    ob["foule"] = []
    for i in range(46):
        p = B.pion(0, 0, 0, mats[i % 5], random.uniform(1.55, 1.8))
        ob["foule"].append((p, (i // 5) * .95 + random.uniform(-.25, .25), 1.2 + 1.45 * (i % 5) + random.uniform(-.3, .3), random.uniform(0, 6)))
        if i % 4 == 0:
            o = B.mailles("torche")
            o.anneau(.38, 0, 0, .035, .7, 2.1, 0, 2 * pi, B.BOIS, seg=8)
            o.anneau(.38, 0, 0, .10, 2.1, 2.25, 0, 2 * pi, B.mats["flamme_b"], ro1=.15, seg=10)
            o.anneau(.38, 0, 0, .15, 2.25, 2.65, 0, 2 * pi, B.mats["flamme_b"], ro1=.01, seg=10)
            t = o.fin()
            t.parent = p
            ob.setdefault("torches", []).append(t)
    ob["visiteurs"] = [B.pion(0, 0, 0, m, t) for m, t in ((B.NOIR, 1.75), (B.IVOIRE, 1.62), (B.MARINE, 1.7))]
    for k in LAMPES:
        ob[k] = B.lampe((0, 0, 0), 0, (1, .68, .38), .35)


def _pose(ob, x, y, z=0, saut=0, penche=0, cap=0):
    ob.location, ob.rotation_euler, ob.hide_render = (x, y, z + abs(saut)), (0, penche, cap), False


def _lampe(B, nom, pos, e):
    B.obj[nom].location, B.obj[nom].data.energy = pos, e


def _reine(B, *a, **k):
    _pose(B.obj["reine_p"], *a, **k)
    B.obj["cr"].hide_render = False


def _roi(B, x, y, z, **k):
    _pose(B.obj["roi_p"], x, y, z, **k)
    B.obj["cl"].hide_render = False
    _pose(B.obj["lanterne_roi"], x + .42, y - .25, z + .95)


def _pas(u, n):
    """Petits bonds de course."""
    return .11 * abs(math.sin(u * n))


def etat(B, plan, u):
    ob = B.obj
    B.montrer([ob[k] for k in ("reine_p", "roi_p", "cr", "cl", "femme", "bonnet", "valet", "lanterne_roi", "jetee", "jetee2", "matelas")] + ob["enfants"] + ob["ondes"] + ob["visiteurs"], False)
    B.montrer([p for p, *_ in ob["foule"]] + ob["torches"], plan == 1)
    ob["secrete"].rotation_euler = (0, 0, 0)
    for i, b in enumerate(ob["battants"] + ob["porte_oeil"]):
        b.rotation_euler = (0, 0, 0)
    for k in LAMPES:
        ob[k].data.energy = 0
    B.soleil.data.color = AUBE
    B.soleil_vers((58, 0, -24), 1.1)
    B.contre.data.energy = .4
    # éclairage de fond de la maison de poupée
    _lampe(B, "l_reine", (5.7, 2.6, 4.2), 420)
    _lampe(B, "l_lit", (5.7, 5.6, 3.6), 150)
    _lampe(B, "l_passage", (-9, 10.2, 2.5), 90)
    _lampe(B, "l_passage2", (-.4, 10.3, 2.5), 90)
    _lampe(B, "l_oeil", (-19.4, 13, 4.3), 480)
    _lampe(B, "l_roi", (-31.5, 12, 4.3), 480)
    e = []
    k = lisse(u)
    if plan == 0:                                   # elle court vers le mur… qui s'ouvre
        ob["secrete"].rotation_euler = (0, 0, entre(.25, 1.5, part(u, 0, .35)))
        q = part(u, .05, .85)
        _reine(B, entre(3.0, PX + .05, min(1, q * 1.25)), entre(5.0, 10.4, q), 0, _pas(u, 22))
        _lampe(B, "l_porte", (PX + .3, 10.9, 2.0), 260)
        B.camera((entre(4.6, 3.9, k), entre(-1.6, 1.6, k), entre(2.5, 2.0, k)), (entre(2.6, 2.3, k), 9, entre(.9, 1.1, k)), 32, flou=.4)
    elif plan == 1:                                 # la foule monte ; au fond, la chambre
        for i, (p, dx, y, ph) in enumerate(ob["foule"]):
            x = 20.9 + dx - entre(0, 2.6, u)
            z = 0 if x < 20.2 else max(-4.4, -.2 * math.ceil((x - 20.2) / .42))
            _pose(p, x, y, z, .10 * math.sin(u * 20 + ph))
        _reine(B, 9.2, 4.7)
        _lampe(B, "l_esc", (26, 3, 3.4), 900)
        _lampe(B, "l_anti", (15.5, 3, 4.5), 500)
        ob["battants"][0].rotation_euler, ob["battants"][1].rotation_euler = (0, 0, 1.4), (0, 0, -1.4)
        B.camera((entre(33, 29.5, k), entre(-7.5, -6.4, k), entre(1.4, 3.4, k)), (entre(23.5, 19, k), 3.6, entre(-.9, .6, k)), entre(30, 30, k), flou=.3)
        if u > .25:
            e.append(("6 OCTOBRE 1789", (21.5, 4, 2.3), "h"))
    elif plan == 2:                                 # les battants claquent
        f = 1.35 * (1 - part(u, .02, .40))
        ob["battants"][0].rotation_euler, ob["battants"][1].rotation_euler = (0, 0, f), (0, 0, -f)
        _pose(ob["femme"], entre(9.7, 10.65, part(u, 0, .4)), 3.7, 0, penche=.14 * part(u, .3, .5))
        ob["bonnet"].hide_render = False
        _reine(B, entre(7.6, 6.9, part(u, .5, 1)), entre(3.6, 3.0, k), 0, .25 * math.sin(pi * part(u, .30, .6)))
        _lampe(B, "l_anti", (14, 3.7, 3), 500)
        B.camera((entre(3.4, 4.2, k), entre(-3.6, -2.6, k), 2.3), (entre(9.0, 8.6, k), 3.9, 1.0), 32, flou=.4)
    elif plan == 3:                                 # de l'autre côté du mur : le passage, en coupe
        ob["secrete"].rotation_euler = (0, 0, 1.5)
        x = entre(-.3, -8.6, u)
        _reine(B, x, 11.2, 0, _pas(u, 26), penche=-.12)
        _lampe(B, "l_porte", (x + .5, 10.0, 2.2), 130)
        B.camera((x + entre(-3.9, 1.9, k), entre(3.2, 2.9, k), entre(2.4, 1.9, k)), (x - entre(.0, .5, k), 11.2, entre(.9, .9, k)), 31, flou=.35)
        if u > .25:
            e.append(("PASSAGE CACHÉ", (x - 1.6, 11.9, 2.4), "h"))
    elif plan == 4:                                 # fermé
        q = part(u, 0, .38)
        x = entre(-9.5, -12.5, q)
        _reine(B, x + .25 * math.sin(pi * part(u, .38, .62)), 11.0, 0, _pas(u, 26) * (q < 1), penche=-.10 * (q < 1))
        _lampe(B, "l_porte", (-11.2, 10.0, 2.2), 150)
        B.camera((entre(-8.6, -9.6, k), entre(6.2, 7.2, k), 2.0), (entre(-11.6, -12.6, k), 11.1, entre(.9, .85, k)), entre(30, 31, k), flou=.35)
        if u > .42:
            e.append(("FERMÉ !", (-13, 10.9, 1.9), "h"))
    elif plan == 5:                                 # coupe au milieu de la porte : elle frappe, il dort
        c = math.sin(u * 46) if u < .62 else 0
        ouv = part(u, .70, .88)
        ob["porte_oeil"][0].rotation_euler, ob["porte_oeil"][1].rotation_euler = (0, 0, 1.45 * ouv), (0, 0, -1.45 * ouv)
        _reine(B, entre(-12.55 - .10 * max(0, c), -13.3, part(u, .86, 1)), 11.0, 0, penche=-.16 * max(0, c))
        ob["matelas"].hide_render = False
        reveil = part(u, .36, .44)
        _pose(ob["valet"], entre(-17.1, -14.9, part(u, .46, .68)), entre(12.6, 11.0, part(u, .46, .68)), entre(.52, 0, reveil), .10 * math.sin(u * 40) * (.46 < u < .68), penche=entre(1.42, 0, reveil))
        if u < .62:
            for i, w in enumerate(ob["ondes"]):
                r = (u * 4.6 + i / 3) % 1
                w.location, w.rotation_euler, w.hide_render = (-13.56 - .9 * r, 11.0, 1.2), (0, pi / 2, 0), False
                w.scale = (entre(.15, 1.1, r),) * 3
        _lampe(B, "l_porte", (-11.4, 10.0, 2.3), 130)
        _lampe(B, "l_sous", (-15.5, 10.2, 2.9), 170)
        B.camera((entre(-12.5, -12.3, k), entre(.9, 2.0, k), 2.2), (entre(-14.3, -13.7, k), 11.2, .85), 31, flou=.3)
        if u < .36:
            e.append(("UN VALET DORT", (-15.9, 12.5, .8), "h"))
    elif plan == 6:                                 # la chambre du Roi, vide
        x = entre(-26.6, -29.4, part(u, 0, .5))
        _reine(B, x, entre(13.2, 13.9, part(u, 0, .5)), 0, _pas(u, 26) * (u < .5), cap=0, penche=.10 * math.sin(u * 16) * (u > .55))
        _pose(ob["jetee"], -30.9, 15.6, .98, penche=0)
        ob["jetee"].rotation_euler = (.0, 0, .35)
        _lampe(B, "l_lit", (-31.5, 14.2, 3.4), 260)
        B.camera((entre(-26.9, -28.3, k), entre(5.6, 7.4, k), entre(2.5, 2.2, k)), (entre(-29.6, -30.6, k), 15.5, entre(1.2, 1.2, k)), 30, flou=.35)
        if u > .55:
            e.append(("PERSONNE", (-31.5, 15.8, 1.3), "h"))
    elif plan == 7:                                 # les deux passages, l'un au-dessus de l'autre : ils se croisent
        xr = entre(-5.0, -12.6, u)
        xl = entre(-13.4, -5.2, u)
        _reine(B, xr, 11.25, 0, _pas(u, 40), penche=-.12)
        _roi(B, xl, 10.7, Z2, saut=_pas(u, 40), penche=.12)
        _lampe(B, "l_sous", (xl + .6, 10.0, Z2 + 1.9), 190)
        _lampe(B, "l_porte", (xr - .3, 10.1, 2.3), 130)
        B.camera((entre(-10.2, -8.0, k), entre(-4.6, -4.0, k), entre(-.2, .8, k)), (entre(-9.5, -8.7, k), 11, entre(-1.7, -1.5, k)), 33, flou=.25)
        if u > .18:
            e.append(("LE ROI", (xl - .2, 10.7, Z2 + 1.3), "g"))
            if xr > -11.8:
                e.append(("LA REINE", (xr, 11.2, 1.8), "h"))
    elif plan == 8:                                 # il sort du mur : personne
        ob["secrete"].rotation_euler = (0, 0, 1.5)
        q = part(u, 0, .45)
        _roi(B, entre(PX, 3.1, q), entre(10.4, 6.6, q), 0, saut=_pas(u, 26) * (q < 1), penche=.10 * math.sin(u * 14) * (u > .5))
        _pose(ob["jetee2"], 5.4, 6.9, .98)
        ob["jetee2"].rotation_euler = (0, 0, -.3)
        _lampe(B, "l_porte", (PX + .2, 10.8, 2.0), 220)
        B.camera((entre(1.6, 2.2, k), entre(-1.2, -.2, k), 2.6), (entre(3.6, 4.3, k), 8, entre(1.0, 1.0, k)), 31, flou=.4)
        if u > .45:
            e.append(("LIT VIDE", (5.9, 7.2, 1.2), "h"))
    elif plan == 9:                                 # réunis chez le roi
        B.soleil.data.color = CHAUD
        B.soleil_vers((60, 0, 24), 2.4)
        q = part(u, 0, .5)
        _reine(B, entre(-33.6, -31.9, q), 12.6, 0, _pas(u, 24) * (q < 1))
        _roi(B, entre(-29.3, -30.9, q), 12.6, 0, saut=_pas(u, 22) * (q < 1))
        ob["lanterne_roi"].hide_render = True
        for i, n in enumerate(ob["enfants"]):
            r = part(u, .15 + .1 * i, .65 + .1 * i)
            _pose(n, entre(-34.8 - i, -32.3 + 1.2 * i, r), entre(11.2, 11.7, r), 0, _pas(u + i, 30) * (0 < r < 1))
        B.camera((entre(-29.8, -31.0, k), entre(4.0, 5.6, k), entre(2.6, 2.2, k)), (entre(-31.3, -31.45, k), 13, entre(1.0, .8, k)), 31, flou=.4)
    else:                                           # aujourd'hui : même image qu'au début, la porte est fermée
        B.soleil.data.color = CHAUD
        B.soleil_vers((58, 0, -24), 2.8)
        ob["l_reine"].data.energy = 520
        q = part(u, .0, .5)
        _reine(B, entre(4.0, 3.0, q), entre(4.2, 5.0, q), 0, _pas(u, 18) * (q < 1))
        ob["cr"].hide_render = True                 # ce n'est plus la reine : c'est toi
        _pose(ob["visiteurs"][0], 7.2, 3.9), _pose(ob["visiteurs"][1], 8.3, 4.2), _pose(ob["visiteurs"][2], 9.1, 3.5)
        ob["secrete"].rotation_euler = (0, 0, .25 * part(u, .78, 1))
        _lampe(B, "l_porte", (PX + .3, 10.9, 2.0), 260)
        B.camera((entre(7.0, 4.6, k), entre(-4.0, -1.6, k), entre(2.7, 2.5, k)), (entre(4.4, 2.6, k), 9, entre(1.0, .9, k)), 32, flou=.4)
        if .30 < u < .8:
            e.append(("LA PORTE", (PX, 9, 1.9), "h"))
    return e
