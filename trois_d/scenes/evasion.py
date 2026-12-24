"""S'évader de la Bastille : l'évasion de Latude et Allègre, 25 février 1756 (reprend la forteresse de bastille.py)."""
import math
import random

from . import bastille as F
from ..base import entre, lisse, part, pi

EPISODE = {
    "titre": "Tu es enfermé à la Bastille : comment tu sors ?",
    "accroche": [("TU ES ENFERMÉ", 1), ("À LA BASTILLE", 0)],
    "phrases": [
        {"voix": "Tu es enfermé à la Bastille. Comment tu sors ?", "plan": 0, "rouge": ["enfermé", "sors"]},
        {"voix": "Les murs ? 3 mètres de pierre.", "plan": 1, "rouge": ["3", "mètres"]},
        {"voix": "Mais en 1756, un prisonnier lève la tête… la cheminée !", "plan": 2, "rouge": ["1756", "cheminée"]},
        {"voix": "Des grilles la bloquent. Il les descelle.", "plan": 3, "rouge": ["grilles"]},
        {"voix": "Puis, pendant 18 mois, il fabrique une échelle… avec son linge et ses bûches.", "plan": 4, "rouge": ["18", "mois", "échelle"]},
        {"voix": "Le 25 février, il sort par le toit. En dessous, 24 mètres de vide.", "plan": 5, "rouge": ["toit", "24", "vide"]},
        {"voix": "En bas, un fossé glacé… et encore un mur.", "plan": 6, "rouge": ["glacé", "mur"]},
        {"voix": "Avec son complice, il le perce pendant des heures.", "plan": 7, "rouge": ["perce", "heures"]},
        {"voix": "Libre !… Trois mois plus tard, Latude est repris.", "plan": 8, "rouge": ["libre", "repris"]},
        {"voix": "Mais son échelle existe toujours : elle est au musée Carnavalet, à Paris.", "plan": 9, "rouge": ["échelle", "carnavalet"]},
    ],
    "description": "Le 25 février 1756, Jean Henri Latude et son compagnon de cellule Antoine Allègre s'évadent de la Bastille par la cheminée, "
                   "avec une échelle de linge et de bois fabriquée en secret pendant dix-huit mois. Latude est repris à Amsterdam trois mois plus tard. "
                   "L'échelle est conservée au musée Carnavalet. Et toi, tu aurais tenté ?\n\n"
                   "Animation 3D : la forteresse suit ses dimensions réelles, la cellule, la cheminée et la salle du musée sont schématiques.",
    "hashtags": ["#Bastille", "#Évasion", "#HistoireDeFrance", "#Paris", "#3D"],
    "sources": ["BnF, Prisonniers célèbres de la Bastille : multimedia-ext.bnf.fr/pdf/Bastille3.pdf",
                "BnF, La forteresse : multimedia-ext.bnf.fr/pdf/Bastille1.pdf",
                "F. Funck-Brentano, Légendes et archives de la Bastille, chapitre Latude"],
    "musique": "thriller.mp3",
}

TX, TY, H = F.TX, F.TY, F.H
SOL = F.NIV[4]                       # la cellule
CX, CY = TX - 1.55, TY + 1.0         # conduit de la cheminée
EY = TY - 6.75                       # échelle, à l'extérieur de la tour
MX = 400                             # musée, loin de la forteresse
NUIT, JOUR = (.50, .66, 1), (1, .77, .53)
GRILLES = (SOL + 3.0, SOL + 5.4, SOL + 7.8)


def _echelle(B, nom, origine, haut, larg=.8, pas=.42):
    """Échelle de corde et de bûches : origine = point d'accroche, pend vers le bas."""
    x, y, z = origine
    o = B.mailles(nom, origine)
    for s in (-1, 1):
        o.boite(x + s * larg / 2 - .05, x + s * larg / 2 + .05, y - .05, y + .05, z - haut, z, B.IVOIRE)
    for i in range(int(haut / pas)):
        zz = z - .25 - i * pas
        o.boite(x - larg / 2 - .1, x + larg / 2 + .1, y - .07, y + .07, zz - .06, zz + .06, B.obj["bois_clair"])
    return o.fin()


def construire(B):
    F.construire(B)
    random.seed(1756)
    B.obj["bois_clair"] = B.matiere("bois_clair", (.50, .27, .11), .7)
    feu = B.matiere("feu", (1, .28, .04), lueur=9)
    suie = B.matiere("suie", (.035, .03, .028), .95)
    # tour ouverte : planchers percés par le conduit, cellule meublée
    o = B.mailles("cellule")
    for z in F.NIV:
        o.anneau(TX, TY, 0, F.RI + .02, z - .55, z, F.OB, F.OA + 2 * pi, B.DALLE, coupe=B.ROUGE)
    o.boite(TX + .7, TX + 2.5, TY + .75, TY + 1.6, SOL, SOL + .45, B.BOIS)
    o.boite(TX + .75, TX + 2.45, TY + .8, TY + 1.55, SOL + .45, SOL + .62, B.IVOIRE)
    o.boite(TX + 2.0, TX + 2.4, TY + .85, TY + 1.5, SOL + .62, SOL + .78, B.BLANC)
    # conduit : fond noir de suie, joues de pierre tranchées en rouge
    z0, z1 = SOL + 2.1, H + 2.4
    o.boite(CX - .75, CX + .75, CY + .55, CY + .7, SOL, z1, suie)
    for s in (-1, 1):
        a, b = sorted((CX + s * .75, CX + s * .98))
        o.boite(a, b, CY - .5, CY + .7, SOL, z1, B.PIERRE)
        o.boite(a, b, CY - .54, CY - .5, SOL, z1, B.ROUGE)
    o.boite(CX - 1.1, CX + 1.1, CY - .7, CY - .45, z0 - .35, z0, B.PIERRE)
    for a, b in ((-.5, -.1), (-.2, .3), (.05, .5)):
        o.boite(CX + a, CX + b, CY - .1, CY + .15, SOL + .02, SOL + .2, B.BOIS)
    B.obj["cellule"] = [o.fin()]
    o = B.mailles("feu")
    for x, h in ((-.3, .35), (0, .55), (.28, .4)):
        o.anneau(CX + x, CY, 0, .16, SOL + .2, SOL + .2 + h, 0, 2 * pi, feu, ro1=.01, seg=10)
    B.obj["feu"] = [o.fin()]
    B.obj["grilles"] = []
    for z in GRILLES:
        o = B.mailles("grille", (CX, CY, z))
        for k in range(5):
            x = CX - .6 + .3 * k
            o.boite(x - .045, x + .045, CY - .5, CY + .55, z - .05, z + .05, B.ACIER)
        for y in (CY - .45, CY + .1):
            o.boite(CX - .75, CX + .75, y - .05, y + .05, z - .06, z + .06, B.ACIER)
        B.obj["grilles"].append(o.fin())
    B.obj["lampe_cellule"] = B.lampe((TX + .3, TY - .3, SOL + 3.2), 0)
    B.obj["lampe_feu"] = B.lampe((CX + .2, CY - .7, SOL + .7), 0, (1, .4, .12))
    B.obj["lampe_conduit"] = B.lampe((CX, CY - 1.3, SOL + 6.5), 0, (1, .62, .35), .5)
    B.obj["lanterne"] = B.lampe((0, 0, 0), 0, (1, .55, .24), .3)
    # héros (rouge) et complice (ivoire)
    B.obj["latude"] = B.pion(0, 0, 0, B.ROUGE)
    B.obj["allegre"] = B.pion(0, 0, 0, B.IVOIRE)
    B.obj["echelle"] = _echelle(B, "echelle", (TX, EY, H + 1.2), H + 1.2 + 5.6)
    B.obj["ouvrage"] = _echelle(B, "ouvrage", (TX + .1, TY - .75, SOL + 3.4), 3.3, .8, .30)      # en cours de fabrication, dans la cellule
    # mur du fossé : bloc de pierres descellables devant un trou noir
    o = B.mailles("trou")
    o.boite(-3.3, 3.3, -41.99, -41.9, -5.1, -1.5, B.NOIR)
    B.obj["trou"] = [o.fin()]
    B.obj["pierres"] = []
    for r in range(5):
        for c in range(6):
            w, dec = 1.2, .6 * (r % 2)
            x0, z0 = -3.9 + c * w + dec, -5.1 + r * .72
            o = B.mailles("pierre", (x0 + w / 2, -41.7, z0 + .36))
            o.boite(x0 + .03, x0 + w - .03, -42, -41.45, z0 + .03, z0 + .69, B.PIERRE)
            B.obj["pierres"].append((o.fin(), r, c))
    # cage qui retombe sur Latude
    o = B.mailles("cage", (0, -46, 0))
    for i in range(12):
        a = 2 * pi * i / 12
        x, y = 1.05 * math.cos(a), -46 + 1.05 * math.sin(a)
        o.boite(x - .06, x + .06, y - .06, y + .06, 0, 2.7, B.ACIER)
    for z in (0, 1.35, 2.7):
        o.anneau(0, -46, .95, 1.15, z, z + .12, 0, 2 * pi, B.ACIER, seg=36)
    B.obj["cage"] = o.fin()
    # musée
    o = B.mailles("musee")
    o.boite(MX - 14, MX + 14, -9, 4, -.4, 0, B.BOIS)
    o.boite(MX - 14, MX + 14, 4, 4.6, 0, 11, B.MARINE)
    o.boite(MX - 2.2, MX + 2.2, 3.55, 4, 1.2, 9.2, B.IVOIRE)
    for a, b, c, d in ((-2.5, 2.5, 9.2, 9.5), (-2.5, 2.5, .9, 1.2), (-2.5, -2.2, 1.2, 9.2), (2.2, 2.5, 1.2, 9.2)):
        o.boite(MX + a, MX + b, 3.4, 4, c, d, B.LAITON)
    for s in (-1, 1):
        o.boite(MX + s * 8 - 1.8, MX + s * 8 + 1.8, 3.7, 4, 2.4, 6.6, B.LAITON)
        o.boite(MX + s * 8 - 1.5, MX + s * 8 + 1.5, 3.66, 3.7, 2.7, 6.3, B.BLANC)
    B.obj["musee"] = [o.fin(), _echelle(B, "relique", (MX, 3.3, 8.9), 7.4, 1.3, .55)]
    B.obj["musee"] += [B.pion(MX + x, y, 0, m) for x, y, m in
                       ((-3.6, -.5, B.NOIR), (-2.1, .4, B.IVOIRE), (2.6, -.2, B.MARINE), (3.9, .6, B.ROUGE), (.9, -2.2, B.NOIR))]
    B.obj["spot"] = B.lampe((MX, -2.5, 8.5), 0, (1, .82, .6), .6)


def _pose(ob, x, y, z, penche=0):
    ob.location = (x, y, z)
    ob.rotation_euler = (0, penche, 0)
    ob.hide_render = False


def etat(B, plan, u):
    ob = B.obj
    n = len(F.ASSISES) - 1
    ouverte, musee = plan in (0, 1, 2, 3, 4), plan == 9
    F._assises(B, n, True)
    for o in ob["porte"]:
        if o:
            o.location.x, o.location.y = TX, TY
            o.scale = (1, 1, 1)
    B.montrer(ob["porte"], not ouverte)
    for k in ("chambres", "sept", "passants", "aujourdhui"):
        B.montrer(ob[k], False)
    B.montrer([ob["place"], ob["trace"]], False)
    B.montrer([ob["eau"], ob["pont"], ob["cour"], ob["corps"]], True)
    B.montrer(ob["cellule"], ouverte)
    B.montrer(ob["feu"], plan == 0)
    B.montrer(ob["grilles"], ouverte)
    B.montrer(ob["ouvrage"], plan == 4)
    B.montrer(ob["echelle"], plan in (5, 6))
    B.montrer(ob["trou"], plan == 7)
    B.montrer([p for p, _, _ in ob["pierres"]], plan == 7)
    B.montrer(ob["cage"], False)
    B.montrer(ob["musee"], musee)
    B.montrer([ob["latude"], ob["allegre"]], False)
    ob["eau"].location.z = -4.6
    F._lampes(B, lambda i: 0)
    for k in ("lampe_cellule", "lampe_feu", "lampe_conduit", "lanterne", "spot"):
        ob[k].data.energy = 0
    B.soleil.data.color = NUIT
    B.soleil_vers((52, 0, -35), .9)
    for z, g in zip(GRILLES, ob["grilles"]):
        g.location = (CX, CY, z)
        g.rotation_euler = (0, 0, 0)
    e = []
    if ouverte:
        ob["lampe_cellule"].data.energy = 330
        ob["lampe_feu"].data.energy = 130 if plan == 0 else 0
    if plan == 0:                       # la cellule, puis la tour entière : tu es minuscule
        _pose(ob["latude"], TX + 1.0 * math.sin(u * 2 * pi), TY - .3, SOL)
        k = lisse(u)
        B.camera((TX + entre(1.5, 9, k), TY - entre(10, 58, k), SOL + entre(2.4, 6, k)), (TX, TY, SOL + entre(1.5, -1.5, k)), entre(38, 46, k), flou=.6)
    elif plan == 1:                     # le mur tranché
        _pose(ob["latude"], TX + entre(.2, 2.35, lisse(min(1, u * 1.6))), TY - .5, SOL)
        B.camera((TX + entre(3, 4.6, lisse(u)), TY - 17, SOL + 2.2), (TX + entre(2.6, 3.7, lisse(u)), TY - 1, SOL + 1.4), entre(42, 54, lisse(u)), flou=.6)
        if u > .25:
            e.append(("3 M DE PIERRE", (TX + 4.1, TY - 1.8, SOL + 2.6), "h"))
    elif plan == 2:                     # il lève la tête : la caméra monte dans le conduit
        _pose(ob["latude"], entre(TX + .8, CX, lisse(min(1, u * 2.2))), CY - .55, SOL)
        ob["lampe_conduit"].data.energy = 420 * part(u, .35, .8)
        z = SOL + entre(1.2, 5.6, part(u, .3, .95))
        B.camera((TX - .4, TY - entre(12, 19, lisse(u)), z + 1), (entre(TX - .5, CX + .5, u), TY, z), 42, flou=.5)
        if u > .62:
            e.append(("LA CHEMINÉE", (CX, CY - .5, SOL + 6.4), "d"))
    elif plan == 3:                     # les grilles sautent une à une
        ob["lampe_conduit"].data.energy = 420
        for i, g in enumerate(ob["grilles"]):
            q = part(u, .18 + .22 * i, .42 + .22 * i)
            g.location.y = CY - 4.5 * q
            g.location.z = GRILLES[i] - 5 * q * q
            g.rotation_euler = (2.2 * q, .5 * q, 0)
            g.hide_render = q > .97
        zl = SOL + entre(1.3, 6.2, u)
        _pose(ob["latude"], CX, CY, min(zl, SOL + 6.2))
        B.camera((CX + 2.2, TY - 15, zl + 1.6), (CX + .4, TY, zl + 1.2), 44, flou=.5)
        if .12 < u < .75:
            e.append(("GRILLES DE FER", (CX + .4, CY - .5, GRILLES[1]), "d"))
    elif plan == 4:                     # l'échelle se fabrique barreau après barreau
        for g in ob["grilles"]:
            g.hide_render = True
        _pose(ob["latude"], TX - .95, TY - .9, SOL)
        _pose(ob["allegre"], TX + 1.25, TY - .8, SOL)
        k = part(u, 0, .8)
        ob["ouvrage"].scale = (1, 1, entre(.08, 1, k))
        ob["ouvrage"].location.z = SOL + .08 + 3.3 * entre(.08, 1, k)      # elle grandit depuis le sol
        ob["lampe_cellule"].location = (TX + .3, TY - 1.8, SOL + 3.4)
        B.camera((TX + entre(-3, 3, lisse(u)), TY - entre(11, 9.5, u), SOL + 2.3), (TX + .1, TY - .4, SOL + 1.75), 40, flou=.6)
        if u > .30:
            e.append(("18 MOIS DE TRAVAIL", (TX + .5, TY - .8, SOL + 3.0), "h"))
    elif plan == 5:                     # sortie par le toit, descente le long de la tour
        B.soleil_vers((48, 0, -30), 2.4)
        zz = entre(H + .2, 2, part(u, .30, 1))
        _pose(ob["latude"], TX, EY - .35, zz)
        _pose(ob["allegre"], TX + .2, TY - 4.0, H - 1.4 + 1.4)
        ob["lanterne"].location, ob["lanterne"].data.energy = (TX + 1.2, EY - 1.8, zz + 1.8), 420
        k = lisse(u)
        B.camera((TX + entre(6, 15, k), TY - entre(20, 46, k), entre(H + 5, H + 1, k)), (TX, EY, entre(H, 9.5, k)), entre(44, 42, k), flou=.5)
        if u > .55:
            e.append(("24 M DE VIDE", (TX, EY, 10), "g"))
    elif plan == 6:                     # l'eau glacée, puis le mur d'en face
        B.soleil_vers((48, 0, -30), 2.4)
        k = part(u, .1, .95)
        y = entre(EY - 1.5, -37, k)
        bob = .08 * math.sin(u * 20)
        _pose(ob["latude"], TX - 6 * k, y, -5.55 + bob)
        _pose(ob["allegre"], TX + 1.8 - 6 * k, y + 1.6, -5.55 - bob)
        ob["lanterne"].location, ob["lanterne"].data.energy = (TX + 1 - 6 * k, y - 1.5, -2.6), 330
        B.camera((TX + entre(8, 3, k), y + entre(-9, 8.5, k), entre(-1.6, -.4, k)), (TX + .6 - 6 * k, y - 1.5 * k, entre(-5.6, -5.2, k)), entre(38, 32, k), flou=.5)
        if u < .45:
            e.append(("EAU GLACÉE", (TX - 6 * k, y, -3.9), "h"))
        elif u > .68:
            e.append(("ENCORE UN MUR", (TX - 7, -42, -1.6), "h"))
    elif plan == 7:                     # le mur cède pierre par pierre
        B.soleil_vers((48, 0, 150), 1.6)
        random.seed(7)
        for p, r, c in ob["pierres"]:
            d = math.hypot((c - 2.4) / 1.3, (r - 1.4))
            q = part(u, .06 + .20 * d + random.uniform(0, .08), .22 + .20 * d + random.uniform(0, .08)) if d < 2.1 else 0
            p.location.y = -41.7 + 3.4 * q
            p.location.z = -5.1 + r * .72 + .36 - 3.2 * q * q
            p.rotation_euler = (1.6 * q, .7 * q * (c - 2.5), 0)
            p.hide_render = p.location.z < -5.6
        pousse = part(u, .72, 1)             # la brèche ouverte, ils s'y engouffrent
        _pose(ob["latude"], entre(-1.5, -.5, pousse), entre(-39.9, -41.6, pousse), -5.45 + .09 * math.sin(u * 26))
        _pose(ob["allegre"], entre(1.7, .9, pousse), entre(-39.5, -40.8, pousse), -5.45 + .09 * math.cos(u * 23))
        ob["lanterne"].location, ob["lanterne"].data.energy = (.4, -37.8, -1.8), 520
        B.camera((entre(3.5, -1.5, u), entre(-28, -31, u), -2.4), (0, -42, -4.3), 38, flou=.5)
    elif plan == 8:                     # libre… puis la cage
        B.soleil.data.color = JOUR
        B.soleil_vers((60, 0, 40), 3.6)
        k = part(u, 0, .42)
        _pose(ob["latude"], entre(-7, 0, k), -46, abs(math.sin(u * 20)) * .35 * (1 - k))
        _pose(ob["allegre"], entre(-9, 9, part(u, 0, .7)), -47.6, abs(math.cos(u * 20)) * .35 * (u < .7))
        B.montrer(ob["cage"], u > .5)
        ob["cage"].location.z = entre(14, 0, part(u, .52, .66) ** 2)
        B.camera((entre(-3, 3, lisse(u)), -59, 3.2), (entre(-2, 0, lisse(u)), -46, entre(3.4, 2.2, lisse(u))), entre(30, 36, lisse(u)), flou=.8)
        if u > .70:
            e.append(("3 MOIS DE LIBERTÉ", (0, -46, 2.8), "h"))
    else:                               # l'échelle au musée
        ob["spot"].data.energy = 1500
        B.soleil.data.color = JOUR
        B.soleil_vers((40, 0, 20), .9)
        k = lisse(u)
        B.camera((MX + entre(-5, 2, k), -entre(21, 14, k), entre(3.2, 4.2, k)), (MX, 3, entre(4.3, 4.6, k)), 36, flou=.5)
        if u > .4:
            e.append(("MUSÉE CARNAVALET", (MX + .5, 3.3, 6.4), "h"))
    return e
