"""Le lac sous l'Opéra Garnier : pourquoi l'architecte a remis de l'eau sous son propre bâtiment (décor : decor_opera.py)."""
import math
import random

from ..base import entre, lisse, part, pi
from .. import decor_opera as O
from .. import decor_paris as P

EPISODE = {
    "titre": "Opéra Garnier : le lac secret, sous la scène",
    "accroche": [("LE LAC SECRET", 1), ("SOUS L'OPÉRA DE PARIS", 0)],
    "phrases": [
        {"voix": "Sous l'Opéra de Paris se cache… un lac !", "plan": 0, "rouge": ["lac"]},
        {"voix": "Cinq étages sous la scène, il attend dans le noir.", "plan": 1, "rouge": ["cinq", "étages"]},
        {"voix": "Dans le roman, le fantôme de l'Opéra habite là.", "plan": 2, "rouge": ["fantôme"]},
        {"voix": "La vraie histoire ? En 1862, l'eau envahit le chantier !", "plan": 3, "rouge": ["1862", "envahit"]},
        {"voix": "Des pompes à vapeur tournent jour et nuit… pendant cinq mois.", "plan": 4, "rouge": ["cinq", "mois"]},
        {"voix": "Mais la nappe pousse toujours dessous. Alors Garnier ose l'impensable…", "plan": 5, "rouge": ["pousse", "impensable"]},
        {"voix": "Il remet de l'eau ! Dans une cuve, pour peser contre la nappe.", "plan": 6, "rouge": ["remet", "peser"]},
        {"voix": "5 000 mètres cubes : deux piscines olympiques !", "plan": 7, "rouge": ["deux", "piscines"]},
        {"voix": "Aujourd'hui, des pompiers y plongent chaque mois.", "plan": 8, "rouge": ["pompiers", "plongent"]},
        {"voix": "Toi, tu irais ?", "plan": 9, "rouge": ["irais"]},
    ],
    "description": "Sous la scène du Palais Garnier, à Paris, il y a bien un « lac » : une grande cuve voûtée de plus de 1 000 m², remplie de 5 000 m³ d'eau. "
                   "En 1862, le terrain est gorgé d'eau et des pompes à vapeur tournent jour et nuit pendant cinq mois. Charles Garnier fait alors construire une cuve, "
                   "puis y fait monter l'eau pour compenser la pression de la nappe et stabiliser l'édifice. Gaston Leroux en a fait le repaire de son Fantôme de l'Opéra. "
                   "Les plongeurs des sapeurs-pompiers de Paris s'y entraînent une fois par mois. Et toi, tu irais ?\n\n"
                   "Animation 3D : les grandes proportions du bâtiment sont respectées ; les décors, les dessous, les pompes, la cuve et la barque sont schématiques. "
                   "Le lac ne se visite pas.",
    "hashtags": ["#OpéraGarnier", "#Paris", "#FantômeDeLOpéra", "#HistoireDeFrance", "#3D"],
    "sources": ["Opéra national de Paris, « Le Palais Garnier » (brochure) : cuve de 5 000 m³, pompes à vapeur pendant cinq mois en 1862, cinq niveaux de dessous, plongeurs des sapeurs-pompiers",
                "Bibliothèque municipale de Lyon, Guichet du Savoir, d'après l'Opéra de Paris et Charles Garnier (« Le Nouvel Opéra de Paris ») : guichetdusavoir.org/question/voir/48659",
                "Gaston Leroux, « Le Fantôme de l'Opéra », 1910",
                "Bassin olympique : 50 x 25 x 2 m, soit 2 500 m³"],
    "musique": "enquete.mp3",
}

NUIT, JOUR = (.55, .68, 1), (1, .77, .53)
BX = 9.0                                 # travée de la trappe
EAU, FOND = O.EAU, O.FOND


def construire(B):
    random.seed(1862)
    ob = B.obj
    m = O.matieres(B)
    ob["terrain"] = O.terrain(B)
    ob["piliers"], ob["voutes"] = O.piliers(B), O.voutes(B)
    ob["haut"] = [O.dessous(B), O.elevation(B)]
    ob["surface"], ob["pane"] = O.surface(B)
    ob["socle"] = B.socle(-75, 62, 0, 34, -20)
    ob["barque"], ob["rame"] = O.barque(B), O.rame(B)
    # le quartier, derrière
    im = P.immeuble(B, 24, 14)
    im.hide_render = True
    ob["quartier"] = [P.copie(B, im, (x, 44, 0)) for x in (-62, -37, -12, 13, 38, 63)]
    # plateau de la trappe
    o = B.mailles("plateau")
    o.boite(-1.4, 1.4, .3, 3.5, -.2, 0, m["bois"])
    o.boite(-1.4, 1.4, .25, .3, -.2, 0, m["or"])
    ob["plateau"] = o.fin()
    corde = P.cable(B, B.IVOIRE, .04)
    corde.hide_render = True
    ob["cordes"] = [P.copie(B, corde, (0, 0, 0)) for _ in range(4)]
    # personnages
    ob["toi"] = B.pion(0, 0, 0, B.ROUGE)
    o = B.mailles("chapeau")
    o.anneau(0, 0, 0, .34, 0, .035, 0, 2 * pi, B.NOIR, seg=24)
    o.anneau(0, 0, 0, .2, .035, .42, 0, 2 * pi, B.NOIR, ro1=.22, seg=24)
    o.anneau(0, 0, 0, .206, .05, .12, 0, 2 * pi, B.LAITON, seg=24)
    ob["chapeau"] = o.fin()
    o = B.mailles("fantome")             # silhouette de Leroux : cape, chapeau, deux yeux qui brillent
    cape = B.matiere("cape", (.006, .006, .012), .6)
    o.anneau(0, 0, 0, .55, 0, 1.42, 0, 2 * pi, cape, ro1=.2, seg=20)
    o.anneau(0, 0, .16, .34, 1.28, 1.62, .9 - pi / 2, 2 * pi - .9 - pi / 2, cape, ro1=.42, ri1=.40, seg=24)
    o.anneau(0, 0, .0, .2, 1.36, 1.86, 0, 2 * pi, cape, ro1=.17, seg=18)
    o.anneau(0, 0, 0, .46, 1.84, 1.88, 0, 2 * pi, cape, seg=24)
    o.anneau(0, 0, 0, .23, 1.88, 2.18, 0, 2 * pi, cape, ro1=.19, seg=20)
    oeil = B.matiere("oeil", (1, .62, .10), lueur=22)
    for s in (-1, 1):
        o.boite(s * .08 - .03, s * .08 + .03, -.215, -.17, 1.62, 1.665, oeil)
    ob["fantome"] = o.fin()
    # chantier : estrade, échafaudages, ouvriers, pompes, tuyaux, vapeur
    o = B.mailles("estrade")
    o.boite(-3.4, 3.4, .4, 3.4, -.25, 0, m["bois"])
    for x in (-3.2, 0, 3.0):
        for y in (.5, 3.1):
            o.boite(x, x + .2, y, y + .2, -6.25, -.25, B.BOIS)
    for z in (-1.7, -3.4):
        o.boite(-3.3, 3.3, .44, .56, z, z + .15, B.BOIS)
    ob["estrade"] = o.fin()
    o = B.mailles("etais")
    for x in range(-22, 24, 4):
        o.boite(x, x + .3, O.PROF - .5, O.PROF - .1, FOND, -.6, B.BOIS)
    for z in (-9, -6, -3):
        o.boite(O.XA, O.XB, O.PROF - .72, O.PROF - .52, z, z + .3, B.BOIS)
    for x, y, h in ((-15, 7, .9), (-13.6, 8, .6), (12, 6, .8), (13, 8, 1.0), (17, 9, .7)):
        for k in range(3):
            o.boite(x - .8 + .2 * k, x + .8 - .2 * k, y - .5, y + .5, FOND + h * k * .5, FOND + h * (k + 1) * .5, m["pierre"])
    ob["etais"] = o.fin()
    ob["ouvriers"] = [B.pion(0, 0, 0, c) for c in (B.IVOIRE, B.MARINE, B.NOIR, B.IVOIRE, B.MARINE, B.NOIR)]
    o = B.mailles("seau")
    o.anneau(0, 0, 0, .15, 0, .32, 0, 2 * pi, B.ACIER, ro1=.2, seg=14)
    ob["seaux"] = [o.fin()]
    ob["seaux"] += [P.copie(B, ob["seaux"][0], (0, 0, 0)) for _ in range(5)]
    c, v = O.pompe(B)
    ob["pompes"] = [(c, v)] + [(P.copie(B, c, (0, 0, 0)), P.copie(B, v, (0, 0, 0))) for _ in range(3)]
    vapeur = B.matiere("vapeur", (.75, .75, .80), 1)
    next(x for x in vapeur.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Alpha"].default_value = .55
    o = B.mailles("bouffee")
    for i in range(8):
        t0, t1 = -pi / 2 + pi * i / 8, -pi / 2 + pi * (i + 1) / 8
        o.anneau(0, 0, 0, math.cos(t0) + 1e-4, math.sin(t0), math.sin(t1), 0, 2 * pi, vapeur, ro1=math.cos(t1) + 1e-4, seg=28)
    b0 = o.fin(lisser=True)
    ob["vapeur"] = [b0] + [P.copie(B, b0, (0, 0, 0)) for _ in range(23)]
    tuyau = P.cable(B, B.matiere("tuyau", (.16, .11, .08), .5), .17)
    tuyau.hide_render = True
    ob["tuyaux"] = [P.copie(B, tuyau, (0, 0, 0)) for _ in range(8)]
    # flèches : la nappe pousse (bleu), la cuve pèse (or)
    bleu, dore = B.matiere("fleche_bleue", (.10, .42, 1), lueur=.9), B.matiere("fleche_or", (1, .45, .07), lueur=.9)
    f = O.cone(B, "fleche", bleu, .95, 3.0)
    ob["pousse"] = [f] + [P.copie(B, f, (0, 0, 0)) for _ in range(6)]
    f = O.cone(B, "poids", dore, .95, 3.0)
    ob["poids"] = [f] + [P.copie(B, f, (0, 0, 0)) for _ in range(6)]
    jet = B.matiere("jet", (.10, .34, .48), .12, lueur=.12)
    f = O.jet(B, "geyser", jet)
    ob["jets"] = [f] + [P.copie(B, f, (0, 0, 0)) for _ in range(7)]
    o = B.mailles("cascade")
    o.boite(-.7, .7, -.15, .15, -1, 0, jet)
    ob["cascades"] = [o.fin()]
    ob["cascades"].append(P.copie(B, ob["cascades"][0], (0, 0, 0)))
    # deux bassins olympiques (2 m de fond), tranchés comme le reste
    clair = B.matiere("bassin", (.015, .20, .36), .12, lueur=.10)
    ob["bassins"] = []
    for k in range(2):
        o = B.mailles("bassin")
        o.boite(O.XA, O.XB, 0, O.PROF, 0, 2, clair)
        for j in range(1, 6):
            for i in range(24):
                o.boite(O.XA + 2 * i + .2, O.XA + 2 * i + 1.4, 2.2 * j - .1, 2.2 * j + .1, 2, 2.12, B.ROUGE if i % 2 else B.IVOIRE)
        for x in (O.XA, O.XB - .5):
            o.boite(x, x + .5, 0, O.PROF, 2, 2.35, B.IVOIRE)
        ob["bassins"].append(o.fin())
    # plongeurs : pions marine à casque laiton, bouteilles et lampe
    o = B.mailles("plongeur")
    P.petit_pion(o, 0, 0, 0, B.MARINE, 1, 16)
    o.anneau(0, 0, 0, .27, 1.34, 1.62, 0, 2 * pi, B.LAITON, ro1=.24, seg=18)
    o.anneau(0, 0, 0, .24, 1.62, 1.78, 0, 2 * pi, B.LAITON, ro1=.05, seg=18)
    for s in (-1, 1):
        o.anneau(s * .12, .30, 0, .11, .5, 1.2, 0, 2 * pi, B.ROUGE, seg=12)
    ob["plongeurs"] = [o.fin()]
    ob["plongeurs"] += [P.copie(B, ob["plongeurs"][0], (0, 0, 0)) for _ in range(2)]
    faisceau = B.matiere("faisceau", (1, .85, .5), lueur=.5)
    next(x for x in faisceau.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Alpha"].default_value = .09
    o = B.mailles("faisceau")
    o.anneau(0, 0, 0, .06, 0, 4.2, 0, 2 * pi, faisceau, ro1=.95, seg=20)
    ob["faisceaux"] = [o.fin()]
    ob["faisceaux"] += [P.copie(B, ob["faisceaux"][0], (0, 0, 0)) for _ in range(2)]
    o = B.mailles("bulle")
    for i in range(5):
        t0, t1 = -pi / 2 + pi * i / 5, -pi / 2 + pi * (i + 1) / 5
        o.anneau(0, 0, 0, .09 * math.cos(t0) + 1e-4, .09 * math.sin(t0), .09 * math.sin(t1), 0, 2 * pi, jet, ro1=.09 * math.cos(t1) + 1e-4, seg=10)
    ob["bulles"] = [o.fin(lisser=True)]
    ob["bulles"] += [P.copie(B, ob["bulles"][0], (0, 0, 0)) for _ in range(17)]
    for k in ("lanterne", "l1", "l2", "l3", "l4", "l5", "l6"):
        ob[k] = B.lampe((0, 0, 0), 0, (1, .60, .28), .3)


def _pose(ob, x, y, z, rot=(0, 0, 0), k=(1, 1, 1)):
    ob.location, ob.rotation_euler, ob.scale, ob.hide_render = (x, y, z), rot, k, False


def _lampe(B, nom, pos, e, c=(1, .60, .28)):
    B.obj[nom].location, B.obj[nom].data.energy, B.obj[nom].data.color = pos, e, c


def _eau(B, z):
    s, p = B.obj["surface"], B.obj["pane"]
    B.montrer([s, p], z > FOND + .02)
    s.location = (0, 0, z)
    p.location, p.scale = (0, 0, z), (1, 1, max(.01, z - FOND))


def _barque(B, x, y, u, avec=True, e=230):
    ob, t = B.obj, u * 2 * pi
    b = .03 * math.sin(2 * t)
    _pose(ob["barque"], x, y, EAU + b, (.03 * math.sin(t), .015 * math.cos(2 * t), 0))
    if avec:
        _pose(ob["toi"], x - .35, y, EAU + b + .02, (0, .10 * math.sin(2 * t), 0))
        _pose(ob["rame"], x - .15 + .3 * math.cos(2 * t), y - .75, EAU + .75 + .15 * math.sin(2 * t), (.28, .5 * math.sin(2 * t), 0))
    _lampe(B, "lanterne", (x + 1.45, y - .9, EAU + 1.75), e)


def _garnier(B, x, y, z, penche=0):
    _pose(B.obj["toi"], x, y, z, (0, penche, 0))
    _pose(B.obj["chapeau"], x + 1.64 * math.sin(penche), y, z + 1.64 * math.cos(penche), (0, penche, 0))


def _salle(B, f=1):
    """Lumières de l'Opéra vu en entier."""
    _lampe(B, "l1", (-14, -2, 17), 5200 * f)
    _lampe(B, "l2", (6, 1.5, 16), 4200 * f)
    _lampe(B, "l3", (-34, 3, 12), 2600 * f)
    _lampe(B, "l4", (1, 1.2, .2), 700 * f)
    _lampe(B, "l5", (16.5, 1.2, .2), 700 * f)
    _lampe(B, "l6", (34, 2, 10), 1500 * f)


def _pompes(B, u, tours, places, z=0):
    ob = B.obj
    for i, ((c, v), (x, y)) in enumerate(zip(ob["pompes"], places)):
        _pose(c, x, y, z)
        _pose(v, x + 1.35, y - .55, z + 1.55, (0, tours * u * 2 * pi + i, 0))
        for j in range(6):
            q = (u * 2.6 + j / 6 + .37 * i) % 1
            r = entre(.18, .85, q)
            _pose(ob["vapeur"][i * 6 + j], x - 1.5 + 1.3 * q * q, y + .4 * q, z + 4.8 + 3.6 * q, k=(r, r, r))
            ob["vapeur"][i * 6 + j].hide_render = q > .97


def etat(B, plan, u):
    ob = B.obj
    k = lisse(u)
    chantier = plan in (3, 4, 5, 6)
    B.montrer([ob["terrain"], ob["socle"]], True)
    B.montrer(ob["haut"] + [ob["voutes"]], not chantier and plan != 7)
    B.montrer(ob["piliers"], not chantier or plan == 6)
    B.montrer(ob["quartier"], plan in (0, 1, 4, 7))
    B.montrer([ob[c] for c in ("barque", "rame", "plateau", "toi", "chapeau", "fantome", "estrade", "etais")], False)
    B.montrer(ob["cordes"] + ob["ouvriers"] + ob["seaux"] + ob["vapeur"] + ob["tuyaux"] + ob["pousse"] + ob["poids"] + ob["jets"] + ob["cascades"]
              + ob["bassins"] + ob["plongeurs"] + ob["faisceaux"] + ob["bulles"] + [x for p in ob["pompes"] for x in p], False)
    for c in ("lanterne", "l1", "l2", "l3", "l4", "l5", "l6"):
        ob[c].data.energy = 0
    B.soleil.data.color = NUIT
    B.soleil_vers((55, 0, -34), 1.3)
    _eau(B, EAU)
    e = []
    if plan == 0:                        # la barque dans le noir, puis tout l'Opéra au-dessus
        q = lisse(max(0, (u - .20) / .80))
        x = entre(2.2, 3.5, u)
        _barque(B, x, 2.0, u * 1.4, e=150)
        _salle(B)
        _lampe(B, "l4", (2.4, -3.2, -4.2), 190)
        _lampe(B, "l5", (4.6, 7.5, -4.6), 150)
        _lampe(B, "l6", (-10, 1.5, -4.6), 300 * q)
        _lampe(B, "l3", (16, 1.5, -4.6), 300 * q)
        B.camera((entre(4.6, -1, q), entre(-6.4, -100, q ** 1.5), entre(-4.6, 14, q)), (entre(2.9, 0, q), entre(2, 6, q), entre(-5.35, 9.5, q)), entre(31, 36, q), flou=.25 * (1 - q))
    elif plan == 1:                      # la trappe : descente des cinq dessous
        q = part(u, .10, .96)
        z = entre(O.SCENE, EAU + .35, q)
        _pose(ob["plateau"], BX, 0, z)
        _pose(ob["toi"], BX, 1.7, z, (0, .04 * math.sin(u * 30), 0))
        for c, (x, y) in zip(ob["cordes"], ((-1.3, .4), (1.3, .4), (-1.3, 3.4), (1.3, 3.4))):
            P.tendre(c, (BX + x, y, z), (BX + x, y, O.SCENE + 14))
        _salle(B, .8)
        _lampe(B, "l2", (6, -1, 15), 2600)
        _lampe(B, "l4", (4, 1.0, max(-2, z + .5)), 260)
        _lampe(B, "l5", (14.5, 1.0, max(-2, z - .5)), 260)
        _lampe(B, "lanterne", (BX + 1.6, -.6, z + 2.2), 130)
        _lampe(B, "l6", (BX, 5, -4.6), 200)
        B.camera((BX + entre(4.5, -2.5, k), entre(-10.5, -12, k), z + entre(3.1, 1.9, k)), (BX, 1.5, z + entre(.2, .7, k)), entre(30, 32, k), flou=.3)
        n = sum(z < v + 1.1 for v in O.DESSOUS)
        if n and u < .92:
            e.append((f"DESSOUS {n}", (BX + 1.5, 3.4, z + 1.0), "d"))
    elif plan == 2:                      # le fantôme sort de derrière un pilier
        x = entre(1.3, 2.3, k)
        _barque(B, x, 1.9, u, e=110)
        s = part(u, .20, .60)
        fx = entre(6.6, 3.45, s)
        _pose(ob["fantome"], fx, 5.9, EAU + .05 + .05 * math.sin(u * 9), (0, 0, -.25))
        _lampe(B, "l4", (fx + .9, 8.6, -4.7), 230 * s, (.35, .60, 1))
        _lampe(B, "l5", (.8, 8, -4.8), 130, (.35, .60, 1))
        _lampe(B, "l6", (1.5, -3.0, -4.3), 130)
        B.camera((entre(1.6, 1.9, k), entre(-6.0, -4.9, k), EAU + entre(1.6, 1.35, k)), (entre(2.6, 3.1, k), 3.6, EAU + entre(.85, .95, k)), entre(28, 31, k), flou=.3)
        if u > .60:
            e.append(("LE FANTÔME", (fx, 5.9, EAU + 2.15), "h"))
    elif plan == 3:                      # le chantier inondé : l'eau monte jusqu'aux pieds de Garnier
        B.soleil.data.color = JOUR
        B.soleil_vers((48, 0, -36), 3.6)
        ob["etais"].hide_render = False
        zE = -6.2
        n = entre(-10.4, -6.45, part(u, 0, .95)) + .05 * math.sin(u * 25)
        _eau(B, n)
        _pose(ob["estrade"], 0, .6, zE)
        saut = abs(math.sin(u * 14)) * .12
        _garnier(B, .3 + .5 * math.sin(u * 7), 2.0, zE + saut, .10 * math.sin(u * 14))
        for i, (w, x0) in enumerate(zip(ob["ouvriers"], (-6.6, -5.0, -4.4, 4.6, 5.4, 7.0))):      # ils fuient vers l'estrade, l'eau à la taille
            x = x0 * entre(1, .92, k)
            y = 1.6 + 1.5 * (i % 3)
            zz = max(FOND, n - 1.0)
            _pose(w, x, y, zz + .08 * math.sin(u * 22 + i), (0, (-.16 if x0 > 0 else .16) + .1 * math.sin(u * 18 + i), 0))
        for i, j in enumerate(ob["jets"]):          # l'eau jaillit des parois
            _pose(j, -21 + 6 * i, O.PROF - .2, -8.4 + 1.4 * (i % 3), (1.9, 0, 0), (1.6, 1.6, 2.6 + .4 * math.sin(u * 30 + i)))
        B.camera((entre(4.8, -3.6, k), entre(-8.2, -11.5, k), zE + entre(1.5, 4.2, k)), (0, 3, zE + entre(.6, -.6, k)), entre(33, 30, k), flou=.3)
        if u > .45:
            e.append(("1862", (.3, 2.0, zE + 2.1), "h"))
    elif plan == 4:                      # les pompes, jour et nuit
        nuit = .5 - .5 * math.cos(u * 4 * pi)
        B.soleil.data.color = entre(JOUR, (.35, .50, 1), nuit)
        B.soleil_vers((entre(46, 62, nuit), 0, entre(-70, 40, (u * 2) % 1)), entre(3.8, .7, nuit))
        ob["etais"].hide_render = False
        _eau(B, entre(-6.5, -10.6, k))
        lieux = [(-28.2 - 5.6 * i, 3.4 + .3 * i) for i in range(4)]
        _pompes(B, u, 9, lieux)
        for i, (x, y) in enumerate(lieux[:4]):
            P.tendre(ob["tuyaux"][2 * i], (x + 1.8, y + .3, .8), (-23.6 + .5 * i, y + 1 + i, .8))
            P.tendre(ob["tuyaux"][2 * i + 1], (-23.6 + .5 * i, y + 1 + i, .8), (-23.6 + .5 * i, y + 1 + i, -11))
        _garnier(B, entre(-32.6, -29.6, u), 1.2, 0, .05 * math.sin(u * 26))
        for i, w in enumerate(ob["ouvriers"][:3]):
            _pose(w, -30.4 - 5.6 * i, 1.7, 0, (0, .22 * math.sin(u * 40 + i), 0))
        _lampe(B, "l1", (-28, -2.5, 3.4), 900 * nuit)
        _lampe(B, "l2", (-38, -2.5, 3.4), 900 * nuit)
        B.camera((entre(-24.6, -22.0, k), entre(-9.5, -12.5, k), entre(2.5, 5.2, k)), (entre(-31, -29.5, k), 2.8, entre(1.3, .4, k)), entre(29, 28, k), flou=.3)
        if u > .5:
            e.append(("5 MOIS", (-29.7, 3.4, 4.7), "h"))
    elif plan == 5:                      # la nappe pousse sous le fond
        B.soleil.data.color = JOUR
        B.soleil_vers((48, 0, -36), 3.0)
        ob["etais"].hide_render = False
        _eau(B, FOND)
        q = part(u, .05, .5)
        for i, f in enumerate(ob["pousse"]):
            _pose(f, -9 + 3.0 * i, -1.15, -16.9 + .55 * abs(math.sin(u * 11)), k=(1, 1, max(.02, 1.05 * q)))
        secousse = .07 * math.sin(u * 46) * (u < .55)
        _garnier(B, 0, 2.0, FOND + abs(secousse), secousse * 1.4)
        for i, (w, x) in enumerate(zip(ob["ouvriers"], (-4.4, -2.6, 2.8, 4.6))):
            _pose(w, x, 3.2 + .8 * (i % 2), FOND + abs(secousse), (0, -secousse, 0))
        for i, j in enumerate(ob["jets"]):
            h = part(u, .12 + .04 * i, .3 + .04 * i) * (1.3 + .5 * math.sin(u * 28 + 2 * i))
            _pose(j, -6.6 + 1.9 * i, 5.2 + 1.3 * (i % 2), FOND, k=(1.6, 1.6, max(.02, 1.5 * h)))
        _lampe(B, "l1", (0, -5, -7), 700)
        B.camera((entre(-5, 1.5, k), entre(-19, -15.5, k), entre(-9.6, -9.2, k)), (0, 1.5, entre(-12.6, -11.4, k)), 32, flou=.2)
        if .18 < u < .62:
            e.append(("LA NAPPE POUSSE", (3, -1.15, -14.4), "d"))
    elif plan == 6:                      # il remplit la cuve : poids contre poussée
        B.soleil.data.color = JOUR
        B.soleil_vers((48, 0, -36), 3.0)
        n = entre(FOND + .3, EAU, part(u, .02, .72))
        _eau(B, n)
        for c, x in zip(ob["cascades"], (-4.5, 4.5)):
            _pose(c, x, 9.6, -.5, k=(2.0, 2, max(.1, -.5 - n)))
            c.hide_render = u > .74
        _pose(ob["estrade"], 3, .9, -4.9, k=(.72, 1, 1))
        _garnier(B, 3, 1.9, -4.9, .06 * math.sin(u * 16))
        for i, f in enumerate(ob["pousse"]):
            _pose(f, -9 + 3.0 * i, -1.15, -16.9, k=(1, 1, 1.05))
        q = part(u, .42, .70)
        for i, f in enumerate(ob["poids"]):
            _pose(f, -9 + 3.0 * i, -1.15, FOND + 3.5 + .5 * (1 - q), (pi, 0, 0), (1, 1, max(.02, 1.05 * q)))
            f.hide_render = q < .03
        _lampe(B, "l1", (0, -5, -3), 700)
        B.camera((entre(6, 1, k), entre(-13, -21, k), entre(-3.7, -6.5, k)), (3, 2, entre(-5.8, -9.6, k)), 32, flou=.2)
        if u > .68:
            e.append(("L'EAU PÈSE", (6, -1.15, -8.4), "d"))
    elif plan == 7:                      # deux bassins olympiques tombent dans la cuve
        B.soleil.data.color = entre(NUIT, JOUR, .6)
        B.soleil_vers((42, 0, -34), 3.0)
        for i, b in enumerate(ob["bassins"]):
            v = part(u, .30 + .22 * i, .62 + .22 * i)
            z0 = 3.5 + 6.5 * i
            _pose(b, 0, 0, entre(z0, FOND + .05 + 2.6 * i, v), k=(1, 1, entre(1, 1.3, v)))
        _eau(B, FOND)
        z2 = ob["bassins"][1].location.z + 2 * ob["bassins"][1].scale.z      # le pion fait trempette dans le bassin du haut
        _pose(ob["toi"], -14, 1.6, z2 - .55 + .08 * math.sin(u * 18), (0, .10 * math.sin(u * 14), 0))
        B.camera((entre(-24, -30, k), entre(-15, -27, k), entre(16.5, 10, k)), (entre(-13, -9, k), 3, entre(7.5, -5.5, k)), entre(27, 28, k), flou=.1)
        for i, a in ((0, .06), (1, .16)):
            if a < u < .52 + .2 * i:
                e.append((f"PISCINE {i + 1}", (-10 + 6 * i, 0, ob["bassins"][i].location.z + 1), "h"))
    elif plan == 8:                      # les plongeurs, sous l'eau
        for i, (p, f, (x0, y, z)) in enumerate(zip(ob["plongeurs"], ob["faisceaux"], ((-2.6, 1.6, -8.4), (-4.9, 3.3, -9.7), (-6.6, 1.8, -7.6)))):
            x = x0 + 4.2 * u
            zz = z + .12 * math.sin(u * 9 + i)
            a = 1.42 + .08 * math.sin(u * 12 + i)
            _pose(p, x, y, zz, (0, a, 0))
            _pose(f, x + 1.75, y, zz + .1, (0, 1.75, 0))
            for j in range(6):
                q = (u * 2 + j / 6 + i * .3) % 1
                r = entre(.6, 1.5, q)
                _pose(ob["bulles"][6 * i + j], x + 1.5 - .8 * q, y - .1 + .15 * math.sin(9 * q + j), min(EAU - .1, zz + .3 + 2.6 * q), k=(r, r, r))
        _lampe(B, "l1", (1.5 + 4 * u, 1.2, -8.6), 420, (1, .82, .55))
        _lampe(B, "l2", (-3, 6, -8), 300, (.30, .65, 1))
        _lampe(B, "l3", (6, 7, -8), 260, (.30, .65, 1))
        _lampe(B, "l4", (-1, 5, -4.4), 170)
        _barque(B, 3.2 + .3 * u, 2.4, u, e=170)
        B.camera((entre(-3.5, 1.8, k), entre(-12.5, -11.5, k), entre(-7.6, -7.0, k)), (entre(-1.2, 1.4, k), 2, entre(-7.9, -7.3, k)), 31, flou=.25)
        if u > .58:
            e.append(("SAPEURS-POMPIERS", (-1.4 + 4.2 * u, 1.6, -8.2), "b"))
    else:                                # retour à la barque… et deux yeux dans le noir
        _barque(B, entre(1.6, 2.2, u), 2.0, u, e=150)
        _pose(ob["fantome"], 4.7, 6.2, EAU + .05, (0, 0, -.2))
        ob["fantome"].hide_render = u < .22
        _lampe(B, "l6", (5.4, 9, -4.7), 190 * part(u, .22, .5), (.35, .60, 1))
        _lampe(B, "l5", (3, 7.5, -4.6), 60)
        _lampe(B, "l4", (2.4, -3.2, -4.2), 190)
        B.camera((entre(3.6, 4.6, k), entre(-7.2, -6.4, k), -4.6), (2.9, 2, -5.35), 31, flou=.25)
    return e
