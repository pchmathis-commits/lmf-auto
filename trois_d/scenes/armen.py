"""L'incendie du phare d'Ar-Men, en pleine tempête (13 et 14 décembre 1923)."""
import math

from ..base import entre, lisse, part, pi
from .. import decor_ciel as C
from .. import decor_paris as P
from .. import decor_phare as D
from ..decor_eiffel import poutre

EPISODE = {
    "titre": "Le phare d'Ar-Men brûle, tu es en haut : comment tu sors ?",
    "accroche": [("TON PHARE BRÛLE", 1), ("COMMENT TU SORS ?", 0)],
    "phrases": [
        {"voix": "Tu es en haut du phare d'Ar-Men. Et dessous… ça brûle !", "plan": 0, "rouge": ["armen", "brûle"]},
        {"voix": "Décembre 1923 : dehors, 26 jours de tempête.", "plan": 1, "rouge": ["26", "jours", "tempête"]},
        {"voix": "L'escalier ? Les flammes montent.", "plan": 2, "rouge": ["flammes"]},
        {"voix": "Reste le balcon… et 30 mètres de vide.", "plan": 3, "rouge": ["30", "mètres", "vide"]},
        {"voix": "François passe le premier. Il a une jambe de bois !", "plan": 4, "rouge": ["jambe", "bois"]},
        {"voix": "Il glisse le long du câble du paratonnerre.", "plan": 5, "rouge": ["câble", "paratonnerre"]},
        {"voix": "En bas, une vague manque de les emporter.", "plan": 6, "rouge": ["vague"]},
        {"voix": "Mais sous le feu, la cave est pleine de pétrole !", "plan": 7, "rouge": ["cave", "pétrole"]},
        {"voix": "Alors ils enfoncent la porte… et ils rentrent.", "plan": 8, "rouge": ["porte", "rentrent"]},
        {"voix": "Seau après seau, pendant 17 heures.", "plan": 9, "rouge": ["17", "heures"]},
        {"voix": "Le phare est sauvé. Toi, tu serais rentré ?", "plan": 10, "rouge": ["sauvé", "rentré"]},
    ],
    "description": "Le 13 décembre 1923, au large de l'île de Sein, le feu prend dans la cuisine du phare d'Ar-Men. La tempête bloque les trois gardiens depuis 26 jours. "
                   "L'escalier est en flammes : François Le Pape, mutilé de la Grande Guerre, descend par le câble du paratonnerre ; Henri Loussouarn et Hervé Menou "
                   "suivent par les filins. En bas, ils enfoncent la porte et combattent le feu à l'eau de mer, étage par étage, pour qu'il n'atteigne pas la cave à pétrole. "
                   "Les trois hommes sont sauvés, et le phare est toujours debout. Et toi, tu serais rentré ?\n\n"
                   "Animation 3D : la tour suit ses grandes dimensions, les étages, le mobilier, le balcon et la mer sont schématiques.",
    "hashtags": ["#ArMen", "#Phare", "#Bretagne", "#HistoireDeFrance", "#3D"],
    "sources": ["Incendie de 1923, 26 jours de tempête, câble du paratonnerre, porte enfoncée, dix-sept heures, cave à pétrole : La Lettre de Phareland n° 78",
                "Récit de l'incendie, 30 mètres de câble, vague sur la plate-forme : Franck Ferrand et Dominique Le Brun, Au cœur de l'histoire (Europe 1)",
                "13 décembre 1923, François Le Pape amputé d'une jambe : philippesaintmarc.wixsite.com/finistere/incendie-armen",
                "Incendie de 1923, gardiens indemnes : V. de la Serna, vliz.be/imisdocs/publications/ocrd/375568.pdf",
                "Dimensions de la tour : ministère de la Culture, fiche Phare d'Ar-Men, et base Mérimée IA29000462"],
    "musique": "thriller.mp3",
}

NUIT, AUBE = (.55, .68, 1), (1, .66, .42)
GZ, NIV = D.GZ, D.NIV
AC = 1.5 * pi + .62                       # le câble du paratonnerre
KX, KY = 3.86 * math.cos(AC), 3.86 * math.sin(AC)
AF = 1.5 * pi - .75                       # les filins
FX, FY = 4.2 * math.cos(AF), 4.2 * math.sin(AF)


def _francois(B):
    """Le pion rouge, une jambe de bois à la place d'une moitié du pied."""
    o = B.mailles("francois")
    k, z0 = .80, .46
    for r0, r1, a, b in ((.34, .34, 0, .12), (.30, .17, .12, 1.18), (.26, .26, 1.18, 1.26)):
        o.anneau(0, 0, 0, r0 * k, z0 + a * k, z0 + b * k, 0, 2 * pi, B.ROUGE, ro1=r1 * k, seg=20)
    for i in range(8):
        t0, t1 = -pi / 2 + pi * i / 8, -pi / 2 + pi * (i + 1) / 8
        o.anneau(0, 0, 0, .22 * k * math.cos(t0) + 1e-4, z0 + (1.48 + .22 * math.sin(t0)) * k, z0 + (1.48 + .22 * math.sin(t1)) * k, 0, 2 * pi, B.ROUGE,
                 ro1=.22 * k * math.cos(t1) + 1e-4, seg=20)
    o.anneau(.13, 0, 0, .10, .06, z0 + .02, 0, 2 * pi, B.ROUGE, seg=14)
    o.anneau(.13, -.03, 0, .15, 0, .09, 0, 2 * pi, B.ROUGE, ro1=.12, seg=14)
    o.anneau(-.14, 0, 0, .045, 0, z0 + .02, 0, 2 * pi, B.mats["bois_clair"], ro1=.085, seg=12)
    o.anneau(-.14, 0, 0, .055, 0, .06, 0, 2 * pi, B.NOIR, seg=12)
    return o.fin(lisser=True)


def construire(B):
    B.cam.data.clip_end = 5000
    ob = B.obj
    ob["ar"], ob["av"], ob["dedans"], ob["porte"], ob["optique"] = D.tour(B)
    ob["recifs"] = D.recifs(B)
    ob["mer"] = D.Mer(B)
    ob["gerbe"], ob["gerbe2"] = D.Gerbe(B, 17000, 1), D.Gerbe(B, 11000, 2)
    ob["eau_seau"] = D.Gerbe(B, 1300, 5, grain=.9)
    ob["braises"] = D.Gerbe(B, 90, 8, B.matiere("braise", (1, .28, .04), lueur=6), .55)
    f = []
    for z, h in ((NIV[1], 1.25), (NIV[2], 1.15)):
        f.append([(-1.1, .55, z, h * 1.1), (-.55, .75, z, h * 1.35), (0, .5, z, h), (.5, .8, z, h * 1.4), (1.05, .5, z, h * 1.05), (.85, 1.1, z, h * 1.5), (-.9, 1.05, z, h * 1.5)])
    ob["feu1"], ob["feu2"] = D.Feu(B, f[0], 1), D.Feu(B, f[1], 2)
    ob["feu3"] = D.Feu(B, [(-1.0, .9, NIV[3], .8), (-.4, 1.1, NIV[3], 1.0), (.6, .95, NIV[3], 1.1), (1.1, .7, NIV[3], .8)], 3)
    dehors = [(x, -D.re(z) - .12, z + 1.0, h) for z in NIV[1:3] for x, h in ((-.2, 1.7), (.2, 1.45), (0, 2.0))]
    ob["feu_fen"] = D.Feu(B, dehors, 4)
    ob["feu_porte"] = D.Feu(B, [(-.4, -3.55, .05, 1.3), (.35, -3.5, .05, 1.6), (0, -3.3, .05, 1.9)], 6)
    ob["fumee"], ob["fumee2"] = D.Fumee(B, 18, 2), D.Fumee(B, 14, 3)
    ob["pluie"] = D.pluie(B)
    ob["francois"] = _francois(B)
    ob["henri"], ob["herve"] = B.pion(0, 0, 0, B.IVOIRE), B.pion(0, 0, 0, B.LAITON)
    ob["cable"] = P.cable(B, B.LAITON, .035)
    ob["filins"] = [P.cable(B, B.IVOIRE, .035) for _ in range(2)]
    o = B.mailles("potence")
    a = AF
    for da in (-.09, .09):
        c, s = math.cos(a + da), math.sin(a + da)
        poutre(o, (3.5 * c, 3.5 * s, GZ), (3.5 * c, 3.5 * s, GZ + 2.2), .05, B.NOIR)
        poutre(o, (3.5 * c, 3.5 * s, GZ + 2.2), (4.3 * c, 4.3 * s, GZ + 2.2), .05, B.NOIR)
    ob["potence"] = o.fin()
    gardes = [B.mailles("garde_ar"), B.mailles("garde_av")]             # chaîne autour de la plate-forme
    for i in range(18):
        o = gardes[i >= 9]
        a = 2 * pi * i / 18
        poutre(o, (5.75 * math.cos(a), 5.75 * math.sin(a), 0), (5.75 * math.cos(a), 5.75 * math.sin(a), 1.0), .045, B.NOIR)
        b = 2 * pi * (i + 1) / 18
        if i not in (0, 17):
            poutre(o, (5.75 * math.cos(a), 5.75 * math.sin(a), .95), (5.75 * math.cos(b), 5.75 * math.sin(b), .95), .025, B.NOIR)
    ob["garde"], ob["garde_av"] = gardes[0].fin(), gardes[1].fin()
    ob["seaux"] = []
    for _ in range(3):
        o = B.mailles("seau")
        o.anneau(0, 0, .13, .15, 0, .36, 0, 2 * pi, B.ACIER, ro1=.20, ri1=.18, seg=16)
        o.anneau(0, 0, 0, .17, .24, .26, 0, 2 * pi, B.EAU, seg=16)
        ob["seaux"].append(o.fin())
    nu = [(150 * math.cos(a) * d, 150 * math.sin(a) * d, h, t) for a, d, h, t in
          [(.3 + .35 * i, (2.2, 3.4, 2.7)[i % 3], (105, 190, 145)[i % 3], (66, 88, 76)[i % 3]) for i in range(18)]]
    ob["nuages"] = C.nuages(B, nu, 9)
    n = B.mats["nuage"].node_tree.nodes
    ob["_nuage"] = next(x for x in n if x.type == "BSDF_PRINCIPLED").inputs["Base Color"]
    for x in ob["nuages"]:
        x.visible_shadow = False
        x.scale = (1.7, 1.7, .42)
    nu = next(x for x in n if x.type == "BSDF_PRINCIPLED").inputs
    nu["Emission Color"].default_value, nu["Emission Strength"].default_value = (.045, .065, .12, 1), .55
    for m, nom in (("fenetre_feu", "_fen"), ("verre_phare", "_verre")):
        ob[nom] = next(x for x in B.mats[m].node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs
    for k in ("l_feu1", "l_feu2", "l_heros", "l_cave", "l_optique", "eclair", "l_haut"):
        ob[k] = B.lampe((0, 0, 0), 0, (1, .42, .12), .35)
    ob["l_heros"].data.color = (1, .74, .50)
    ob["l_haut"].data.color = (1, .74, .45)
    ob["l_cave"].data.color = (1, .62, .32)
    ob["l_optique"].data.color = (1, .78, .45)
    ob["eclair"].data.color = (.72, .84, 1)


def _pose(ob, pos, rot=(0, 0, 0), k=1):
    ob.location, ob.rotation_euler, ob.hide_render = pos, rot, False
    ob.scale = (k, k, k) if isinstance(k, (int, float)) else k


def _lampe(B, nom, pos, e):
    B.obj[nom].location, B.obj[nom].data.energy = pos, e


def _feu(B, t, force=1.0, coupe=True, trois=0.0):
    """Les étages en feu : flammes visibles en coupe, ou sortant des fenêtres."""
    ob = B.obj
    v = .85 + .15 * math.sin(t * 23) * math.sin(t * 9.7)
    if coupe:
        ob["feu1"].etat(t, force)
        ob["feu2"].etat(t + 3, force)
        if trois > .05:
            ob["feu3"].etat(t + 5, trois)
        _lampe(B, "l_feu1", (.1, -.35, NIV[1] + 1.5), 190 * v * force)
        _lampe(B, "l_feu2", (-.1, -.35, NIV[2] + 1.5), 190 * v * force)
    else:
        ob["feu_fen"].etat(t, force)
        _lampe(B, "l_feu1", (0, -4.6, NIV[1] + 2.4), 240 * v * force)
        _lampe(B, "l_feu2", (0, -4.4, NIV[2] + 2.4), 240 * v * force)


def _balcon(B, t):
    """Première image : le gardien au bord du balcon, côté droit (visible en coupe)."""
    x = 2.75 + .22 * math.sin(t * 2.1)
    _pose(B.obj["francois"], (x, .15, GZ + .06 * abs(math.sin(t * 6))), (0, .07 * math.sin(t * 4.2), 0))
    _lampe(B, "l_haut", (x + 1.2, -2.6, GZ + 2.6), 130)


def _cam_balcon(B, k):
    """k = 0 : tout près de lui ; k = 1 : la tour ouverte, le feu, la mer."""
    B.camera((entre(4.5, 9.0, k), -entre(4.1, 43, k), entre(GZ + 2.6, 18.5, k)), (entre(2.45, .6, k), 0, entre(GZ + .95, 13.6, k)), entre(30, 33, k), flou=entre(.35, .12, k))


def etat(B, plan, u):
    ob = B.obj
    durees = (3.4, 4.8, 2.2, 2.9, 3.2, 2.7, 2.7, 3.0, 3.1, 2.7, 3.4)
    s = u * durees[plan]                    # secondes depuis le début du plan
    t = 4 * plan + s
    B.montrer([ob["ar"], ob["dedans"], ob["optique"], ob["recifs"], ob["garde"], ob["potence"]], True)
    coupe = plan in (0, 2, 7, 9)
    B.montrer([ob["av"], ob["garde_av"]], not coupe)
    _pose(ob["porte"], (-.72, -3.80, 0))
    ob["porte"].hide_render = coupe
    B.montrer([ob[k] for k in ("francois", "henri", "herve")] + ob["seaux"], False)
    for k in ("feu1", "feu2", "feu3", "feu_fen", "feu_porte", "fumee", "fumee2"):
        ob[k].cacher()
    for k in ("gerbe", "gerbe2", "eau_seau", "braises"):
        ob[k].cacher()
    for k in ("l_feu1", "l_feu2", "l_heros", "l_cave", "l_optique", "eclair", "l_haut"):
        ob[k].data.energy = 0
    ob["l_cave"].data.color = (1, .62, .32)
    B.montrer(ob["nuages"], True)
    ob["_nuage"].default_value = (.13, .16, .23, 1)
    B.soleil.data.color = NUIT
    B.soleil_vers((52, 0, -35), 1.5)
    B.contre.data.energy = .9
    ob["_fen"]["Emission Strength"].default_value = 0 if plan == 10 else 1.15
    ob["_verre"]["Emission Strength"].default_value = .15 if plan == 10 else 1.9
    force = 1.0
    P.tendre(ob["cable"], (KX, KY, -.0), (KX, KY, GZ + 1.2))
    for i, f in enumerate(ob["filins"]):
        x, y = FX + (.45 if i else -.45) * math.sin(AF), FY - (.45 if i else -.45) * math.cos(AF)
        P.tendre(f, (x, y, .2), (x, y, GZ + 2.2))
    B.montrer([ob["cable"], ob["potence"]] + ob["filins"], not coupe)
    if plan not in (9, 10):
        _lampe(B, "l_optique", (0, 0, GZ + 2.9), 90)
    cible_pluie = (0, -12, 0)
    e = []
    k = lisse(u)

    def eclair(*quand):
        v = sum(max(0, 1 - abs(u - q) / .035) for q in quand)
        _lampe(B, "eclair", (-30, -45, 60), 260000 * v)
        B.soleil.data.energy += 3.5 * v
    if plan == 0:
        _feu(B, t, 1.0, True, .7)
        ob["fumee"].etat(t, (-.9, .3, GZ - 1.2), 9, (-4.5, 1.0), 1.5)
        _balcon(B, t)
        _cam_balcon(B, lisse(max(0, (u - .16) / .84)))
        ob["braises"].etat(1.0 + (s * .8) % 1.0, (.6, -.2, GZ - 1.5), 9, (1.6, -.3))
        _lampe(B, "l_cave", (.4, -.6, GZ - 2.2), 260)
        ob["l_cave"].data.color = (1, .40, .10)
        ob["gerbe"].etat(s - 2.0, (6.5, -3, MER), 17, (-1.5, 0))
        eclair(.5)
        if u > .74:
            e.append(("LE FEU", (1.5, 0, NIV[2] + 1.2), "d"))
    elif plan == 1:                         # la lame de fond explose contre la tour
        _feu(B, t, 1.0, False)
        ob["fumee"].etat(t, (.2, -3.4, NIV[2] + 3.0), 13, (9, 2), 1.9)
        _pose(ob["francois"], (1.6, -2.75, GZ))
        _lampe(B, "l_haut", (2.4, -5.0, GZ + 2.4), 190)
        ob["gerbe"].etat(s - .55, (-6.5, -2.0, MER), 27, (2.0, -.5), 1.25)
        ob["gerbe2"].etat(s - 2.75, (4.5, -5, MER), 24, (-1.5, -.5), 1.25)
        B.camera((entre(-13, -8, k), -entre(32, 37, k), entre(.8, 3.0, k)), (entre(-.6, 0, k), 0, entre(11.2, 12.6, k)), 25, flou=.10)
        eclair(.22, .30)
        if u > .35:
            e.append(("AR-MEN, 13 DÉCEMBRE 1923", (0, -1.9, GZ + 5.4), "h"))
    elif plan == 2:                         # il descend l'escalier, les flammes le renvoient
        _feu(B, t, 1.25, True, entre(.3, 1.6, u))
        f = entre(.92, .40, part(u, 0, .45)) + .50 * part(u, .55, 1)
        a = pi * (.98 - .93 * f)
        z = NIV[4] + 4.2 * f + .30
        _pose(ob["francois"], (1.12 * math.cos(a), 1.12 * math.sin(a) - .12, z + _saut(u, 7)), (0, .10 * math.sin(u * 30), 0))
        ob["fumee"].etat(t, (-.8, .5, NIV[3] + 2.0), 5.0, (.5, 0), .50)
        ob["braises"].etat(.6 + (s * .8) % 1.0, (-.5, .4, NIV[3]), 8, (.2, 0), .28)
        _lampe(B, "l_heros", (.6, -1.6, z + 1.9), 90)
        ob["l_cave"].data.color = (1, .40, .10)
        _lampe(B, "l_cave", (-.5, -.3, NIV[3] + 1.8), 110 + 260 * u)
        B.camera((entre(2.4, 1.5, k), -entre(10.4, 8.8, k), entre(19.4, 19.9, k)), (.05, .2, entre(17.9, 18.8, k)), 30, flou=.20)
    elif plan == 3:                         # penché sur la rambarde : tout en bas, la mer
        _feu(B, t, 1.0, False)
        ob["fumee"].etat(t, (-.4, -3.6, NIV[2] + 3.2), 14, (-7, 1), 1.5)
        _pose(ob["francois"], (KX - .28, KY + .52, GZ), (.10 + .10 * k, .05 * math.sin(u * 9), 0))
        _lampe(B, "l_haut", (KX + 1.4, KY - 1.0, GZ + 3.4), 120)
        ob["gerbe"].etat(s - .9, (5.0, -7.5, MER), 13, (0, 0))
        B.camera((KX + entre(1.2, 2.2, k), KY + entre(1.0, 1.4, k), GZ + entre(4.2, 7.0, k)), (KX + entre(-.55, -.15, k), KY - entre(.6, 1.1, k), GZ - entre(1.0, 2.5, k)), entre(26, 24, k), flou=.08)
        if u > .35:
            e.append(("30 MÈTRES", (KX + 2.5, KY - 3.5, 1), "d"))
    elif plan == 4:                         # la jambe de bois passe la rambarde
        _feu(B, t, 1.0, False)
        q = part(u, .28, .72)
        x, y = entre(KX - .32, KX + .02, q), entre(KY + .62, KY - .22, q)
        z = GZ + 1.15 * math.sin(pi * min(1, q * .86)) - .45 * part(u, .76, 1)
        _pose(ob["francois"], (x, y, z), (.42 * math.sin(pi * q), .10 * math.sin(u * 8), .55))
        _pose(ob["henri"], (KX - 1.25, KY + .62, GZ), (0, 0, 0))
        _pose(ob["herve"], (KX - 2.15, KY + .34, GZ), (0, 0, 0))
        _lampe(B, "l_haut", (KX + 1.6, KY - 2.6, GZ + 2.2), 150)
        _lampe(B, "l_cave", (KX - 1.6, KY - 1.6, GZ - 2.0), 90)
        B.camera((KX + entre(1.6, .9, k), KY - entre(4.2, 5.6, k), GZ + entre(.75, .9, k)), (KX - entre(.25, .45, k), KY + .5, GZ + entre(.75, 1.0, k)), entre(33, 30, k), flou=.28)
        eclair(.85)
        if u > .45:
            e.append(("JAMBE DE BOIS", (x - .14 * math.cos(.55), y - .1, z + .25), "d"))
    elif plan == 5:                         # la glissade, devant les fenêtres en feu
        _feu(B, t, 1.15, False)
        z = entre(GZ - 1.2, 3.4, part(u, 0, 1.04) * .55 + .45 * u)
        _pose(ob["francois"], (KX + .02, KY - .30, z), (.12, .16 * math.sin(u * 17), .5 + .5 * math.sin(u * 6)))
        for i, (n, d) in enumerate((("henri", 6.0), ("herve", 9.0))):
            sx = .45 if i else -.45
            _pose(ob[n], (FX + sx * math.sin(AF), FY - sx * math.cos(AF) - .28, min(GZ + .2, z + d)), (.10, .10 * math.sin(u * 13 + i), 0))
        ob["fumee"].etat(t, (.3, -3.6, NIV[2] + 3.2), 12, (-6, -.5), 1.0)
        _lampe(B, "l_heros", (KX + 1.6, KY - 2.8, z + 2.0), 150)
        B.camera((KX + entre(3.4, 2.6, k), KY - entre(8.0, 9.5, k), z + entre(4.6, 2.2, k)), (KX - .9, KY + .5, z + entre(.2, 1.3, k)), entre(29, 28, k), flou=.18)
        cible_pluie = (0, -12, z - 20)
        if .15 < u < .7:
            e.append(("LE PARATONNERRE", (KX, KY, z + 3.0), "h"))
    elif plan == 6:                         # la lame balaye la plate-forme
        _feu(B, t, 1.0, False)
        q = part(u, .34, .60)
        g = .55 * q * (1 - .35 * part(u, .7, 1))
        _pose(ob["francois"], (1.2 + 1.2 * q, -4.7 - .15 * q, .02 + .15 * math.sin(pi * q)), (.10, g * 1.3, .3))
        _pose(ob["henri"], (-.6 + 1.1 * q, -4.9, .02), (0, g, 0))
        _pose(ob["herve"], (-2.1 + 1.2 * q, -4.6, .02), (0, g * 1.2, 0))
        ob["gerbe"].etat(s - .55, (-5.6, -6.2, -3.0), 13, (7.5, 1.2))
        ob["gerbe2"].etat(s - .70, (-2.5, -7.0, -3.0), 11, (5.5, .8))
        _lampe(B, "l_heros", (1.8, -8.4, 3.4), 260)
        force = 1.15
        B.camera((entre(4.6, 5.2, k), -entre(12.8, 11.8, k), entre(2.8, 2.2, k)), (entre(-.6, .4, k), -4.2, entre(1.5, 1.35, k)), 27, flou=.16)
        eclair(.36)
    elif plan == 7:                         # en coupe : le feu au-dessus, le pétrole au-dessous
        _feu(B, t, 1.3, True, 1.0)
        ob["fumee"].etat(t, (-.6, .3, NIV[3] + 2), 9, (-1, 0), .6)
        _pose(ob["francois"], (4.55 + .08 * math.sin(s * 9), .9, 0), (0, -.08, 0))
        _lampe(B, "l_heros", (5.4, -2.0, 2.4), 90)
        _lampe(B, "l_cave", (0, -1.4, -1.6), 210 * part(u, .12, .5))
        f = part(u, .05, .72)
        B.camera((entre(2.0, 3.4, f), -entre(14.5, 13.0, f), entre(8.6, .6, f)), (entre(.4, 1.0, f), .3, entre(6.6, -.6, f)), entre(29, 30, f), flou=.16)
        if u > .48:
            e.append(("CAVE À PÉTROLE", (-1.2, .3, -1.6), "h"))
    elif plan == 8:                         # la porte cède
        _feu(B, t, 1.0, False)
        coups = [.16, .34]
        elan = max(max(0, 1 - abs(u - c) / .09) for c in coups)
        ouv = part(u, .40, .52)
        ent = part(u, .56, 1.0)
        ob["porte"].rotation_euler = (0, 0, -.05 * elan * (u < .4) + 1.75 * ouv)
        y = -5.35 + .95 * elan * (u < .4) + 1.40 * ent
        _pose(ob["francois"], (entre(-.10, 0, ent), y, .02 + _saut(u, 9)), (-.30 * elan * (u < .4) - .12 * ent, 0, .15))
        _pose(ob["henri"], (-1.15 + .10 * ent, y - .35 - .7 * ent, .02 + _saut(u + .1, 9)), (-.25 * elan * (u < .4), 0, 0))
        _pose(ob["herve"], (1.05 + .10 * ent, y - .45 - .9 * ent, .02 + _saut(u + .2, 9)), (-.25 * elan * (u < .4), 0, 0))
        if ouv > .1:
            ob["feu_porte"].etat(t, 1.0 * ouv)
        ob["l_cave"].data.color = (1, .42, .12)
        _lampe(B, "l_cave", (0, -4.35, 2.0), 150 * ouv)
        ob["fumee2"].etat(t, (0, -3.9, 2.2), 5, (.6, -1.4), .7 * ouv + .001)
        _lampe(B, "l_heros", (2.4, -8.6, 3.0), 230)
        B.camera((entre(3.2, 1.6, k), -entre(13.0, 11.2, k), entre(3.0, 2.3, k)), (0, -4, entre(1.7, 1.5, k)), 30, flou=.18)
    elif plan == 9:                         # la chaîne de seaux, étage après étage
        f = 1 - .80 * part(u, .15, .95)
        _feu(B, t, max(.05, f), True, 0)
        ob["feu1"].etat(t, max(.05, f * .85 - .1))
        jet = (s * 1.25) % 1
        _pose(ob["francois"], (.98, -.05 + .1, NIV[1]), (0, -.24 * math.sin(pi * jet), 0))
        _pose(ob["henri"], (.75, .15, NIV[0]), (0, .10 * math.sin(s * 7), 0))
        _pose(ob["herve"], (4.6, .5, 0), (.10 * math.sin(s * 7), 0, 0))
        _pose(ob["seaux"][0], (.48, -.12, NIV[1] + .85 + .3 * math.sin(pi * jet)), (0, -1.3 * math.sin(pi * jet), 0), 1.15)
        q = (s * 1.25 + .4) % 1
        _pose(ob["seaux"][1], (.33, -.05, .75 + .25 * math.sin(pi * q)), (0, .15 * math.sin(s * 7), 0), 1.15)
        _pose(ob["seaux"][2], (5.0, -.05, .02), (0, 0, 0), 1.15)
        ob["eau_seau"].etat(jet * .75, (.2, .25, NIV[1] + 1.25), 3.4, (-2.3, .2), .16)
        ob["fumee"].etat(t, (-.6, .4, NIV[2] + 2), 13, (-2.5, 0), .75)
        _lampe(B, "l_heros", (1.2, -2.6, NIV[1] + 2.2), 120)
        _lampe(B, "l_cave", (2.8, -2.6, 2.4), 110)
        B.camera((entre(4.2, 3.2, k), -entre(15.0, 13.2, k), entre(4.4, 5.8, k)), (entre(1.3, .9, k), .2, entre(3.7, 4.9, k)), entre(30, 31, k), flou=.16)
        if u > .2:
            e.append(("17 HEURES", (.98, 0, NIV[1] + 1.9), "d"))
    else:                                   # l'aube, la mer s'apaise : retour au balcon
        ob["_nuage"].default_value = (.42, .32, .32, 1)
        B.soleil.data.color = AUBE
        B.soleil_vers((66, 0, -42), 3.6)
        force = .45
        ob["fumee"].etat(t, (-.6, .2, GZ + 1.2), 9, (-5, 1), .9)
        _balcon(B, t)
        _pose(ob["henri"], (.35, -2.75, GZ), (0, 0, 0))
        _pose(ob["herve"], (-.75, -2.7, GZ), (0, 0, 0))
        _cam_balcon(B, (1 - lisse(min(1, u / .80))) * .72)
    ob["mer"].etat(t, force, coupe)
    if plan not in (2, 7, 9, 10):
        ob["pluie"].location = (cible_pluie[0], cible_pluie[1], cible_pluie[2] - (s * 26) % 5 + 0)
    ob["pluie"].hide_render = plan in (2, 7, 9, 10)
    return e


MER = D.MER


def _saut(u, n):
    return abs(math.sin(u * pi * n)) * .08
