"""Le trésor caché dans le coq de Notre-Dame : trois reliques à 96 m, l'incendie de 2019, et les 2 000 noms du nouveau coq."""
import math
import random

from ..base import entre, lisse, part, pi
from .. import decor_notredame as N
from .. import decor_paris as P
from .. import decor_phare as F

EPISODE = {
    "titre": "Notre-Dame : le trésor caché dans le coq, à 96 mètres",
    "accroche": [("LE TRÉSOR CACHÉ", 1), ("TOUT EN HAUT DE NOTRE-DAME", 0)],
    "phrases": [
        {"voix": "En haut de Notre-Dame, ce coq cache un trésor.", "plan": 0, "rouge": ["coq", "trésor"]},
        {"voix": "Dans son ventre : trois reliques.", "plan": 1, "rouge": ["trois", "reliques"]},
        {"voix": "Dont un fragment de la couronne d'épines !", "plan": 2, "rouge": ["couronne", "épines"]},
        {"voix": "Mais le 15 avril 2019, le toit brûle.", "plan": 3, "rouge": ["2019", "brûle"]},
        {"voix": "La flèche s'effondre… et le coq avec.", "plan": 4, "rouge": ["s'effondre", "coq"]},
        {"voix": "On le croit fondu.", "plan": 5, "rouge": ["fondu"]},
        {"voix": "Sauf que le lendemain, à l'écart des flammes… le voilà !", "plan": 6, "rouge": ["lendemain", "voilà"]},
        {"voix": "Cabossé. Mais ses reliques sont intactes !", "plan": 7, "rouge": ["cabossé", "intactes"]},
        {"voix": "En 2023, un nouveau coq prend sa place, avec les reliques… et près de 2 000 noms.", "plan": 8, "rouge": ["2023", "2", "000", "noms"]},
        {"voix": "Ceux de tous les bâtisseurs qui ont relevé la cathédrale.", "plan": 9, "rouge": ["tous", "bâtisseurs"]},
        {"voix": "Toi, tu cacherais quoi dedans ?", "plan": 10, "rouge": ["quoi"]},
    ],
    "description": "Au sommet de la flèche de Notre-Dame de Paris, à 96 mètres, le coq contenait trois reliques : une de saint Denis, une de sainte Geneviève, "
                   "et un fragment de la couronne d'épines, selon la tradition chrétienne. Le 15 avril 2019, il tombe avec la flèche. D'abord annoncé fondu, il est découvert le lendemain "
                   "au pied du grand toit, côté nord, cabossé mais entier. Trop abîmé pour remonter, il est confié à la Cité de l'architecture et du patrimoine. "
                   "Le 16 décembre 2023, un nouveau coq doré le remplace, avec les reliques et un document portant près de 2 000 noms : ceux des personnes qui ont participé à la reconstruction. "
                   "Et toi, tu cacherais quoi dedans ?\n\n"
                   "Animation 3D : les grandes dimensions de la cathédrale sont réelles. Les détails, l'intérieur du coq, les reliques, la chute, l'incendie, le quartier et la foule sont schématiques ; "
                   "l'échafaudage présent en 2019 n'est pas montré.",
    "hashtags": ["#NotreDame", "#Paris", "#HistoireDeFrance", "#Secret", "#3D"],
    "sources": ["Ville de Paris, « L'histoire de la flèche de Notre-Dame » : paris.fr/pages/l-histoire-en-images-de-la-fleche-de-notre-dame-6716",
                "Diocèse de Paris, « Bénédiction du coq de la flèche de Notre-Dame de Paris » (reliques intactes, près de 2 000 noms) : dioceseparis.fr/benediction-du-coq-de-la-fleche-de.html",
                "Ministère de la Culture, « Le jour où la cathédrale a retrouvé sa flèche » : culture.gouv.fr",
                "Aleteia, 17 avril 2019 (d'abord annoncé fondu, tombé hors du foyer) : fr.aleteia.org"],
    "musique": "medieval-calm.mp3",
}

JOUR, NUIT, SOIR = (1, .77, .53), (.55, .68, 1), (1, .50, .26)
CZ = N.COQ_Z
PZ = 94.0                                   # plancher de l'échafaudage, sous le coq
GX, GY, GZ = -26.0, 8.25, N.EAVE            # là où il est tombé : chemin de ronde nord
RELIQUES = ((-.115, .425), (-.02, .405), (.075, .43))


def _reliques(B):
    """Trois petits tubes de verre lumineux à bouchons de laiton (origine : pattes du coq)."""
    lum = B.matiere("relique", (1, .74, .30), lueur=5)
    o = B.mailles("reliques")
    for x, z in RELIQUES:
        o.anneau(x, 0, 0, .024, z - .055, z + .055, 0, 2 * pi, lum, seg=14)
        for a, b in ((-.07, -.05), (.05, .07)):
            o.anneau(x, 0, 0, .029, z + a, z + b, 0, 2 * pi, B.LAITON, seg=14)
    return o.fin()


def _couronne(B):
    """Anneau de joncs tressés et ses épines (agrandi, schématique)."""
    m, ep = B.matiere("jonc", (.42, .27, .11), .7), B.matiere("epine", (.22, .12, .05), .6)
    o = B.mailles("couronne")
    n = 48
    for b in range(5):
        def p(i):
            t = 2 * pi * i / n
            r = .27 + .024 * math.cos(6 * t + 2 * pi * b / 5)
            return (r * math.cos(t), r * math.sin(t), .024 * math.sin(6 * t + 2 * pi * b / 5))
        for i in range(n):
            N.poutre(o, p(i), p(i + 1), .010, m)
    r = random.Random(33)
    for i in range(34):
        t = 2 * pi * i / 34 + r.uniform(-.05, .05)
        h = r.uniform(-.045, .06)
        k = r.choice((1, 1, -1))
        a = (.27 * math.cos(t), .27 * math.sin(t), h * .3)
        N.poutre(o, a, ((.27 + k * .075) * math.cos(t + .1), (.27 + k * .075) * math.sin(t + .1), h), .0045, ep)
    return o.fin()


def _plancher(B):
    """Petit échafaudage au sommet de la flèche."""
    clair = B.matiere("bois_clair", (.50, .27, .11), .7)
    o = B.mailles("plancher")
    for i in range(8):
        y = -.98 + .25 * i
        if abs(y + .11) > .2:
            o.boite(-1.75, 1.95, y, y + .225, PZ - .06, PZ, clair)
        else:
            o.boite(-1.75, -.2, y, y + .225, PZ - .06, PZ, clair)
            o.boite(.2, 1.95, y, y + .225, PZ - .06, PZ, clair)
    for x in (-1.7, 1.9):
        for y in (-.9, .92):
            o.anneau(x, y, 0, .035, 62, PZ + (1.15 if y > 0 else 0), 0, 2 * pi, B.ACIER, seg=8)
        for k in range(14):
            N.poutre(o, (x, -.9, 63.5 + 2.15 * k), (x, .92, 63.5 + 2.15 * k), .028, B.ACIER)
    for k in range(14):
        z = 63.5 + 2.15 * k
        for y in (-.9, .92):
            N.poutre(o, (-1.7, y, z), (1.9, y, z), .028, B.ACIER)
        N.poutre(o, (-1.7, .92, z), (1.9, .92, z + 2.15), .022, B.ACIER)
    N.poutre(o, (-1.7, .92, PZ + 1.12), (1.9, .92, PZ + 1.12), .028, B.ACIER)
    N.poutre(o, (-1.7, .92, PZ + .6), (1.9, .92, PZ + .6), .022, B.ACIER)
    return o.fin()


def construire(B):
    random.seed(96)
    ob = B.obj
    B.cam.data.clip_end = 4000
    N.matieres(B)
    vieux = B.matiere("cuivre_vieux", (.17, .33, .25), .5, metal=.35)
    or_ = B.matiere("dorure", (1, .64, .18), .24, metal=1)
    ob["dedans_coq"] = B.matiere("dedans_coq", (.30, .16, .05), .6)
    ob["cite"] = N.cite(B)
    ob["corps"] = N.corps(B)
    ob["toit"], ob["foret"] = N.toit(B), N.foret(B)
    ob["ruine"] = N.foret(B, manque=.55)
    ob["voutes"] = N.voutes(B)
    ob["base"], ob["aiguille"] = N.fleche(B)
    ob["apotres"] = N.apotres(B)
    ob["plancher"] = _plancher(B)
    ob["vieux"], ob["vieux_ouvert"] = N.coq(B, vieux), N.coq(B, vieux, ouvert=True)
    ob["bosse"], ob["bosse_ouvert"] = N.coq(B, vieux, bosses=.016, graine=4), N.coq(B, vieux, ouvert=True, bosses=.016, graine=4)
    ob["neuf"] = N.coq(B, or_)
    ob["reliques"], ob["couronne"] = _reliques(B), _couronne(B)
    o = B.mailles("fragment")
    lum = B.matiere("fragment", (.9, .02, .02), lueur=1.3)
    N.poutre(o, (-.05, 0, -.012), (.05, 0, .012), .011, lum)
    ob["fragment"] = o.fin()
    # incendie : flammes sur tout le grand toit, fumée, lampes
    pl = [(random.uniform(-49, 42), random.uniform(-4.5, 4.5), random.uniform(33, 38), random.uniform(5, 11)) for _ in range(62)]
    pl += [(random.uniform(-4, 4), random.uniform(-21, 21), random.uniform(33, 38), random.uniform(5, 10)) for _ in range(24)]
    pl += [(random.uniform(-3, 3), random.uniform(-3, 3), 42 + 2.6 * k, random.uniform(4, 7)) for k in range(8)]
    ob["feu"] = F.Feu(B, pl, 15)
    ob["braises"] = F.Feu(B, [(random.uniform(-48, -8), random.uniform(-5, 5), 32.2, random.uniform(.8, 2.2)) for _ in range(60)], 16)
    ob["fumee"] = [F.Fumee(B, 22, 5, (.05, .045, .045)), F.Fumee(B, 22, 6, (.05, .045, .045))]
    ob["lampes_feu"] = [B.lampe((x, y, 47), 0, (1, .36, .08), 4) for x, y in ((-40, 0), (-16, 0), (26, 0), (0, -17))]
    ob["lampe"] = B.lampe((0, 0, 0), 0, (1, .70, .42), .25)
    ob["lampe2"] = B.lampe((0, 0, 0), 0, (.6, .75, 1), .4)
    # trajectoire rouge du coq
    o = B.mailles("point")
    for i in range(6):
        t0, t1 = -pi / 2 + pi * i / 6, -pi / 2 + pi * (i + 1) / 6
        o.anneau(0, 0, 0, math.cos(t0) + 1e-3, math.sin(t0), math.sin(t1), 0, 2 * pi, B.ROUGE, ro1=math.cos(t1) + 1e-3, seg=12)
    p0 = o.fin(lisser=True)
    ob["points"] = [p0] + [P.copie(B, p0, (0, 0, 0)) for _ in range(23)]
    # gravats sur le chemin de ronde
    o = B.mailles("gravats")
    r = random.Random(16)
    for _ in range(46):
        x, y = GX + r.uniform(-7, 9), r.uniform(6.9, 8.9)
        if abs(x - GX) < 1.0 and y > 7.5:
            continue
        a, l = r.uniform(0, pi), r.uniform(.15, .7)
        N.poutre(o, (x, y, GZ + .05), (x + l * math.cos(a), min(8.9, y + l * math.sin(a) * .5), GZ + r.uniform(.05, .3)), r.uniform(.03, .08), r.choice((B.mats["nd_brule"], B.mats["nd_plomb"], B.mats["nd_brule"])))
    ob["gravats"] = o.fin()
    # personnages
    ob["toi"] = B.pion(0, 0, 0, B.ROUGE)
    ob["amis"] = [B.pion(0, 0, 0, m) for m in (B.NOIR, B.IVOIRE, B.MARINE, B.IVOIRE, B.NOIR, B.MARINE)]
    f = [P.foule(B, 90, 11, g) for g in range(3)]
    ob["foule"] = f + [P.copie(B, f[i % 3], (0, 0, 0)) for i in range(3, 22)]
    # crochet de la grue, liste de noms
    ob["cable"] = P.cable(B, B.ACIER, .022)
    pap, encre = B.matiere("parchemin", (.80, .70, .50), .8), B.matiere("encre", (.10, .06, .05), .8)
    o = B.mailles("liste")
    lo, n = 24.0, 240
    for i in range(48):
        z0, z1 = -lo * i / 48, -lo * (i + 1) / 48
        y0, y1 = .05 * math.sin(i * .45), .05 * math.sin((i + 1) * .45)
        o.face([(-.42, y0, z0), (.42, y0, z0), (.42, y1, z1), (-.42, y1, z1)], None, pap)
        for k in range(5):
            t = (k + .5) / 5
            z, y = entre(z0, z1, t), entre(y0, y1, t) - .006
            for a, b in ((-.36, -.36 + r.uniform(.2, .31)), (.03, .03 + r.uniform(.2, .32))):
                o.face([(a, y, z - .015), (b, y, z - .015), (b, y, z + .015), (a, y, z + .015)], None, encre)
    ob["liste"] = o.fin()
    o = B.mailles("rouleau")
    o.tube([(-.5, 1), (.5, 1)], .07, m=pap, seg=16)
    for a, b in ((-.58, -.5), (.5, .58)):
        o.tube([(a, 1), (b, 1)], .09, m=B.LAITON, seg=16)
    ob["rouleau"] = o.fin()


def _pose(o, x, y, z, rot=(0, 0, 0), k=1.0):
    o.location, o.rotation_euler, o.scale = (x, y, z), rot, (k, k, k)
    o.hide_render = False


def _saut(u, n):
    return abs(math.sin(u * pi * n))


def _incendie(B, t, source=-30, force=1.0):
    ob = B.obj
    ob["feu"].etat(t, force)
    vent = (-30, 8) if source < 0 else (26, 26)
    ob["fumee"][0].etat(t, (source, 2, 44), 70, vent, 10)
    ob["fumee"][1].etat(t + 1.1, (source * .55 - 8 * (source < 0), 3, 44), 64, vent, 8)
    for i, l in enumerate(ob["lampes_feu"]):
        l.data.energy = 42000 * (1 + .25 * math.sin(t * 9 + 2 * i))


def etat(B, plan, u):
    ob = B.obj
    k = lisse(u)
    feu, apres = plan in (3, 4), plan in (5, 6, 7)
    # tout remettre à zéro
    for x in ("vieux", "vieux_ouvert", "bosse", "bosse_ouvert", "neuf", "reliques", "couronne", "fragment", "cable", "liste", "rouleau", "toi"):
        ob[x].hide_render = True
        ob[x].scale = (1, 1, 1)
        ob[x].rotation_euler = (0, 0, 0)
    B.montrer(ob["amis"] + ob["points"] + ob["foule"], False)
    B.montrer(ob["toit"], not feu and not apres)
    B.montrer(ob["foret"], feu)
    B.montrer(ob["ruine"], apres)
    B.montrer(ob["voutes"], feu or apres)
    B.montrer([ob["base"], ob["aiguille"]], not apres)
    B.montrer(ob["apotres"], not feu and not apres)
    B.montrer(ob["plancher"], plan in (0, 1, 2, 8, 10))
    B.montrer(ob["gravats"], plan in (6, 7))
    ob["aiguille"].location, ob["aiguille"].rotation_euler = (0, 0, N.CASSE), (0, 0, 0)
    ob["feu"].cacher(), ob["braises"].cacher()
    for f in ob["fumee"]:
        f.cacher()
    for l in ob["lampes_feu"] + [ob["lampe"], ob["lampe2"]]:
        l.data.energy = 0
    B.soleil.data.color = NUIT
    B.soleil_vers((52, 0, -35), 1.5)
    toi, e = ob["toi"], []
    if plan in (0, 10):                 # en équilibre à côté du coq, puis toute la cathédrale
        q = k if plan == 0 else 1 - lisse(min(1, u * 1.25))
        _pose(ob["vieux" if plan == 0 else "neuf"], 0, 0, CZ, (0, 0, .10 * math.sin(u * 7)))
        _pose(toi, entre(1.15, .95, part(u, 0, .4)) if plan == 0 else 1.0, -.15, PZ + (.10 * _saut(u, 4) if q < .5 else 0))
        ob["lampe"].location, ob["lampe"].data.energy = (.9, -2.2, 97.0), 190
        g = q ** 1.6
        B.camera((entre(.75, 36, g), entre(-4.4, -60, g), entre(95.9, 92, g)), (entre(.42, 0, g), 0, entre(95.15, 74, g)), entre(44, 37, g), flou=.55)
    elif plan == 1:                     # la coupe : trois tubes dans le ventre
        _pose(ob["vieux_ouvert"], 0, 0, CZ)
        _pose(ob["reliques"], 0, 0, CZ)
        _pose(toi, .98, .15, PZ)
        ob["lampe"].location, ob["lampe"].data.energy = (.5, -1.8, 96.4), 95
        ob["lampe2"].location, ob["lampe2"].data.energy = (-1.6, -1.2, 96.6), 60
        B.camera((entre(.5, -.05, k), entre(-3.2, -1.75, k), entre(95.9, 95.72, k)), (entre(.28, .02, k), 0, entre(95.45, 95.47, k)), 46, flou=.35)
        if u > .35:
            e.append(("3 RELIQUES", (RELIQUES[2][0], 0, CZ + RELIQUES[2][1] + .05), "d"))
    elif plan == 2:                     # la couronne, le fragment qui la quitte
        _pose(ob["vieux_ouvert"], 0, 0, CZ)
        _pose(ob["reliques"], 0, 0, CZ)
        _pose(toi, .98, .15, PZ)
        ob["lampe"].location, ob["lampe"].data.energy = (.5, -1.8, 96.6), 100
        ob["lampe2"].location, ob["lampe2"].data.energy = (-1.6, -1.2, 96.6), 60
        cz = CZ + 1.16
        a = .5 * math.sin(3 * u)
        _pose(ob["couronne"], 0, -.12, cz, (.42, 0, a))
        q = part(u, .38, .85)
        dep, arr = (0, -.42, cz - .10), (RELIQUES[1][0], -.02, CZ + RELIQUES[1][1])
        x, y, z = entre(dep, arr, q)
        _pose(ob["fragment"], x, y - .28 * math.sin(pi * q), z, (0, 1.2 * q, 1.4 * q), entre(1.5, .85, q))
        B.camera((entre(-.5, .35, k), -3.1, 96.2), (.16, 0, entre(95.85, 95.78, k)), 46, flou=.3)
        if u < .5:
            e.append(("COURONNE D'ÉPINES", (.2, -.3, cz + .02), "h"))
    elif plan == 3:                     # depuis le quai
        B.soleil.data.color = SOIR
        B.soleil_vers((74, 0, -62), 1.7)
        _incendie(B, u * 2.6)
        _pose(toi, -50.5, -89.5 - .5 * u, 0, (0, .05 * math.sin(u * 9), 0))
        for i, (x, y) in enumerate(((-47.6, -88.2), (-45.2, -89.0), (-53.4, -87.8), (-43.5, -87.4), (-55.6, -88.6), (-41.5, -88.6))):
            _pose(ob["amis"][i], x, y, 0)
        _pose(ob["vieux"], 0, 0, CZ)
        ob["lampe"].location, ob["lampe"].data.energy = (-52, -93, 4), 260
        B.camera((entre(-55.5, -53.5, k), entre(-99.8, -99.4, k), 1.5), (entre(-34, -31, k), -50, entre(23, 25, k)), 27, flou=.25)
        if u > .4:
            e.append(("15 AVRIL 2019", (0, 0, 84), "g"))
    elif plan == 4:                     # depuis la tour sud : l'aiguille bascule, le coq s'échappe
        B.soleil.data.color = SOIR
        B.soleil_vers((74, 0, -62), 1.3)
        _incendie(B, 3 + u * 2.6, 24)
        _pose(toi, -51.9, -19.3, 67.4, (0, -.12 * part(u, .3, .6), 0), 1.9)
        ob["lampe"].location, ob["lampe"].data.energy = (-55, -25, 73), 900
        q = max(0, min(1, (u - .12) / .72)) ** 2
        ob["aiguille"].rotation_euler = (.10 * q, -1.75 * q, 0)
        ob["aiguille"].location = (-2.5 * q, 0, N.CASSE - 22 * max(0, q - .45))
        h = CZ - N.CASSE
        ql = max(0, min(1, (.42 - .12) / .72)) ** 2                    # le coq lâche à u = .42
        def tete(qq):
            return (-h * math.sin(1.75 * qq) - 2.5 * qq, 0, N.CASSE + h * math.cos(1.75 * qq))
        def vol(t):
            a = tete(ql)
            return (entre(a[0], GX, t), entre(a[1], GY, t), entre(a[2], GZ + 1, t) + 16 * 4 * t * (1 - t) * .6)
        if u < .42:
            _pose(ob["vieux"], *tete(q), (0, -1.75 * q, 0), entre(1, 7, part(u, 0, .3)))
            c = tete(q)
        else:
            t = min(1, (u - .42) / .52)
            c = vol(t)
            _pose(ob["vieux"], *c, (0, -1.75 * ql - 7 * t, 0), 7)
            for i, p in enumerate(ob["points"]):
                ti = i / 24
                if ti < t - .05:
                    _pose(p, *vol(ti), k=.42)
        B.camera((entre(-86, -80, k), entre(-41, -38, k), 78), (0, 0, entre(65, 59, k)), 31, flou=.1)
        if u < .9:
            e.append(("LE COQ", (c[0], c[1], c[2] + 3), "d"))
    elif plan == 5:                     # la nuit, les braises
        B.soleil_vers((40, 0, 30), .7)
        ob["braises"].etat(u * 1.6, 1)
        _pose(toi, -43.2, 8.0, GZ)
        for i, (x, w) in enumerate(((-42, 1), (-30, 1), (-16, 1))):
            l = ob["lampes_feu"][i]
            l.location, l.data.energy = (x, 0, 35), 5200 * (1 + .2 * math.sin(u * 14 + i))
        ob["lampe"].location, ob["lampe"].data.energy = (-45, 10.5, 36.5), 150
        B.camera((entre(-48.6, -48.0, k), entre(11.6, 11.2, k), 36.6), (-36, 1.6, 33.4), 30, flou=.3)
    elif plan == 6:                     # au matin, sur le chemin de ronde
        B.soleil.data.color = JOUR
        B.soleil_vers((58, 0, 150), 3.6)
        q = part(u, .05, .72)
        x = entre(GX + 9.5, GX + 1.25, q)
        _pose(toi, x, 8.1, GZ + .22 * _saut(q, 6), (0, -.12 * (q < .98), 0))
        _pose(ob["bosse"], GX, GY - .1, GZ + .45, (.25, 1.0, .4), 1.6)
        ob["lampe"].location, ob["lampe"].data.energy = (GX + .4, GY + 3, GZ + 3), 260 * part(u, .55, .8)
        B.camera((entre(GX - 3.4, GX - .6, k), entre(14.2, 11.8, k), entre(37.6, 36.6, k)), (entre(GX + 6.2, GX + .75, k), 7.9, entre(33.9, 33.9, k)), entre(33, 42, k), flou=.45)
        if u > .74:
            e.append(("LE VOILÀ", (GX + .25, GY, GZ + 1.0), "h"))
    elif plan == 7:                     # cabossé, ouvert : reliques intactes
        B.soleil.data.color = JOUR
        B.soleil_vers((50, 0, 165), 2.4)
        ouvert = u > .42
        rz = pi + .15
        _pose(ob["bosse_ouvert" if ouvert else "bosse"], GX, GY - .15, GZ + 1.0, (0, 0, rz), 1.25)
        o = ob["cable"]                  # posé sur une caisse : voir socle ci-dessous
        o.location, o.scale, o.hide_render = (GX, GY - .15, GZ), (14, 14, 1.0), False
        if ouvert:
            _pose(ob["reliques"], GX, GY - .15, GZ + 1.0, (0, 0, rz), 1.25)
        _pose(toi, GX - 1.05, GY - .1, GZ + .07 * _saut(u, 3))
        ob["lampe"].location, ob["lampe"].data.energy = (GX - .4, GY + 2.2, GZ + 3.0), 110
        B.camera((entre(GX - .9, GX - .3, k), entre(12.9, 12.2, k), GZ + 2.1), (entre(GX - .45, GX - .5, k), GY, GZ + 1.42), 44, flou=.4)
        if u > .55:
            e.append(("INTACTES", (GX + .13, GY, GZ + 1.56), "g"))
    elif plan == 8:                     # le nouveau coq se pose, la liste se déroule
        B.soleil.data.color = JOUR
        B.soleil_vers((66, 0, -38), 3.8)
        q = part(u, 0, .36)
        z = entre(CZ + .95, CZ, q)
        _pose(ob["neuf"], 0, 0, z, (0, 0, .5 * (1 - q)))
        P.tendre(ob["cable"], (0, 0, z + .72), (0, 0, z + 30))
        ob["cable"].hide_render = u > .40
        _pose(toi, 1.12, -.2, PZ + .08 * _saut(u, 5))
        r = part(u, .44, .98)
        if u > .42:
            _pose(ob["liste"], .95, -1.12, PZ + .35)
            ob["liste"].scale = (1, 1, max(.01, r))
            _pose(ob["rouleau"], .95, -1.14, PZ + .35 - 24 * r, (9 * r, 0, 0))
        ob["lampe"].location, ob["lampe"].data.energy = (.5, -3, 97.5), 120
        B.camera((entre(-1.2, 5.5, k), entre(-5.4, -17, k), entre(95.4, 93.5, k)), (.45, 0, entre(95.6, 91.4, k)), 42, flou=.4)
        if u > .62:
            e.append(("PRÈS DE 2 000 NOMS", (.95, -1.12, 91.2), "d"))
    elif plan == 9:                     # ils sont tous là, devant la façade
        B.soleil.data.color = JOUR
        B.soleil_vers((62, 0, -72), 3.9)
        i = 0
        for a in range(4):
            for b in range(6):
                if a == 3 and b in (0, 5):
                    continue
                ob["foule"][i].hide_render = False
                ob["foule"][i].location = (-83 - 12.2 * a, -31 + 12.2 * b, .10 * _saut(u + .13 * i, 6))
                i += 1
        _pose(toi, -127.5, -7.5, .35 * _saut(u, 5) * (u < .8), k=1)
        B.camera((entre(-133.5, -151, k), entre(-10, -14, k), entre(2.7, 11, k)), (entre(-100, -66, k), entre(-2, 0, k), entre(9, 15, k)), 27, flou=.25)
    return e
