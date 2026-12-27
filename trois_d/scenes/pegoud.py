"""Adolphe Pégoud abandonne son avion en plein vol, puis vole sur le dos (19 août et 1er septembre 1913)."""
import math
import random

from ..base import entre, lisse, part, pi
from .. import decor_ciel as C
from .. import decor_paris as P

EPISODE = {
    "titre": "Il abandonne son avion en plein vol : Pégoud, 1913",
    "accroche": [("IL ABANDONNE SON AVION", 1), ("EN PLEIN VOL", 0)],
    "phrases": [
        {"voix": "1913 : en plein vol, le pilote Pégoud abandonne son avion !", "plan": 0, "rouge": ["abandonne", "avion"]},
        {"voix": "Les gendarmes ont voulu l'en empêcher.", "plan": 1, "rouge": ["gendarmes"]},
        {"voix": "Son parachute ? Une toile, roulée sur l'avion.", "plan": 2, "rouge": ["parachute"]},
        {"voix": "Il pique… la toile s'ouvre, et l'arrache !", "plan": 3, "rouge": ["pique", "arrache"]},
        {"voix": "Il finit dans un arbre, à 15 mètres. Vivant !", "plan": 4, "rouge": ["arbre", "15", "vivant"]},
        {"voix": "Mais son avion, lui, vole encore… tout seul.", "plan": 5, "rouge": ["tout", "seul"]},
        {"voix": "Il plonge, remonte, glisse sur l'aile… et s'écrase.", "plan": 6, "rouge": ["remonte", "écrase"]},
        {"voix": "Alors Pégoud a une idée folle : voler à l'envers.", "plan": 7, "rouge": ["folle", "envers"]},
        {"voix": "Il s'entraîne dans un hangar, la tête en bas.", "plan": 8, "rouge": ["tête", "bas"]},
        {"voix": "Et 13 jours après son saut… il le fait !", "plan": 9, "rouge": ["13", "jours", "fait"]},
        {"voix": "Toi, tu serais monté avec lui ?", "plan": 10, "rouge": ["monté"]},
    ],
    "description": "Le 19 août 1913, à Châteaufort, près de Paris, Adolphe Pégoud devient le premier pilote à sauter de son avion en parachute. "
                   "Il finit dans un arbre d'une quinzaine de mètres, sain et sauf. Son avion, un vieux monoplan sacrifié pour l'essai, continue sans lui : "
                   "il pique, remonte, glisse sur l'aile et s'écrase dans un champ. Pégoud en tire une conviction : un avion peut se retourner sans tomber. "
                   "Il s'entraîne sur un avion renversé, dans un hangar de Buc, puis vole sur le dos le 1er septembre, sur environ 400 mètres. "
                   "Le 21 septembre, il boucle la boucle. Un pilote russe, Piotr Nesterov, l'avait réussie quelques jours plus tôt. Et toi, tu serais monté avec lui ?\n\n"
                   "Animation 3D : l'avion, le parachute, le paysage et la trajectoire sont schématiques.",
    "hashtags": ["#Aviation", "#Pégoud", "#Parachute", "#HistoireDeFrance", "#3D"],
    "sources": ["Saut du 19 août 1913, gendarmes, arbre de 15 m, notes de Pégoud sur l'avion vide, avion renversé sur tréteaux à Buc (27 août) : biographie documentée, asoublies1418.fr",
                "Parachute roulé sur le fuselage, avion voué à la casse, vol sur le dos de 400 m le 1er septembre : P. Bouchain, aeriapole.com (texte repris par la Fédération française de parachutisme)",
                "Saut, avion abandonné, dates des vols sur le dos et de la boucle : theatrum-belli.com, In memoriam Adolphe Pégoud",
                "Vol sur le dos, 1er septembre 1913 : Smithsonian, Air & Space Magazine",
                "Boucle de Nesterov, 9 septembre 1913 : Wikipédia, Adolphe Pégoud"],
    "musique": "academia.mp3",
}

JOUR = (1, .80, .58)
AX, AY, AH = 30.0, 40.0, 14.0            # l'arbre où il finit
ZP = 13.0                            # pieds de Pégoud, dans la fourche du haut
EX, EY = 21.0, 72.0                      # l'épave
HX, HY = -190.0, -30.0                   # l'aérodrome
SX, SY = -190.0, 60.0                    # le hangar de l'entraînement
VOL = [(-13, 47), (-5, 40), (4, 21), (12, 14), (19, 27), (19, 49), (13, 60), (3, 56), (-6, 48), (-12, 34), (-13, 16), (-13, 1)]   # trajectoire (x, z) de l'avion vide


def _route(t):
    """Point et direction sur la trajectoire de l'avion vide, t de 0 à 1 (courbe passant par les points de VOL)."""
    n = len(VOL) - 1
    s = min(n - 1e-6, max(0, t * n))
    i, f = int(s), s - int(s)
    p = [VOL[max(0, min(n, i + k))] for k in (-1, 0, 1, 2)]

    def c(k):
        a, b, d, e = (q[k] for q in p)
        v = .5 * (2 * b + (d - a) * f + (2 * a - 5 * b + 4 * d - e) * f * f + (3 * b - a - 3 * d + e) * f ** 3)
        w = .5 * ((d - a) + 2 * (2 * a - 5 * b + 4 * d - e) * f + 3 * (3 * b - a - 3 * d + e) * f * f)
        return v, w
    (x, dx), (z, dz) = c(0), c(1)
    return .62 * x + AX - 1, max(.9, .62 * z), math.atan2(dz, dx)


def _gendarme(B):
    p = B.pion(0, 0, 0, B.MARINE)
    o = B.mailles("bicorne")
    o.anneau(0, 0, 0, .23, 1.62, 1.80, 0, 2 * pi, B.NOIR, seg=20)
    o.anneau(0, 0, 0, .25, 1.62, 1.67, 0, 2 * pi, B.LAITON, seg=20)
    o.boite(.16, .36, -.17, .17, 1.62, 1.65, B.NOIR)
    o.boite(-.32, .32, -.05, .05, .92, .99, B.LAITON)
    c = o.fin()
    c.parent = p
    return p, c


def _camera_film(B):
    o = B.mailles("cinema")
    for a in (0, 2.1, 4.2):
        C.poutre(o, (.5 * math.cos(a), .5 * math.sin(a), 0), (0, 0, 1.25), .025, B.mats["bois_clair"])
    o.boite(-.28, .28, -.14, .14, 1.25, 1.75, B.BOIS)
    o.boite(.28, .42, -.07, .07, 1.42, 1.58, B.LAITON)
    return o.fin()


def _hangar(B, x, y, l=18, p=14, h=6.5, avance=0):
    bois = B.matiere("planches", (.27, .17, .09), .8, (.35, 40))
    o = B.mailles("hangar")
    o.boite(x - l / 2, x + l / 2, y - p / 2 - avance, y + p / 2, 0, .06, B.DALLE)
    o.face([(x - l / 2, y + p / 2 - .2, h), (x + l / 2, y + p / 2 - .2, h), (x, y + p / 2 - .2, h + 3)], None, bois)
    o.boite(x - l / 2, x + l / 2, y + p / 2 - .2, y + p / 2, 0, h, bois)
    for s in (-1, 1):
        a, b = sorted((x + s * l / 2, x + s * (l / 2 - .2)))
        o.boite(a, b, y - p / 2, y + p / 2, 0, h, bois)
        o.boite(a, b, y - p / 2 - .04, y - p / 2, 0, h, B.ROUGE)
    for s in (-1, 1):                    # toit à deux pentes, coupé en rouge devant
        q = [(x + s * (l / 2 + .5), h - .2), (x, h + 3), (x, h + 3.25), (x + s * (l / 2 + .5), h + .05)]
        f = [(q[0][0], y - p / 2, q[0][1]), (q[1][0], y - p / 2, q[1][1]), (q[1][0], y + p / 2, q[1][1]), (q[0][0], y + p / 2, q[0][1])]
        o.face(f, None, bois)
        f = [(a, b, c + .25) for a, b, c in f]
        o.face(f, None, B.TOIT)
        o.face([(a, y - p / 2 - .02, b) for a, b in q], None, B.ROUGE)
    for k in range(4):
        yy = y - p / 2 + .3 + k * (p - .6) / 3
        C.poutre(o, (x - l / 2, yy, h), (x + l / 2, yy, h), .10, B.BOIS)
        C.poutre(o, (x, yy, h), (x, yy, h + 3), .08, B.BOIS)
        for s in (-1, 1):
            C.poutre(o, (x + s * l / 4, yy, h), (x, yy, h + 2), .06, B.BOIS)
    return o.fin()


def _grand_arbre(B):
    """L'arbre où il finit : tronc, branches, et une fourche dégagée tout en haut."""
    vert, vert2 = B.mats["feuillage"], B.matiere("feuillage2", (.085, .19, .06), .95)
    rnd = random.Random(15)
    o = B.mailles("grand_arbre")
    o.anneau(AX, AY, 0, .55, 0, 9, 0, 2 * pi, B.BOIS, ro1=.3, seg=12)
    o.anneau(AX, AY, 0, .3, 9, ZP - .05, 0, 2 * pi, B.BOIS, ro1=.2, seg=10)
    paquets = []
    for i in range(20):
        a, et = 2.4 * i, i % 4
        d, z, t = (3.6, 6.6, 2.0) if et == 0 else (3.0, 8.6, 1.9) if et == 1 else (2.3, 10.4, 1.5) if et == 2 else (1.7, 11.6, 1.05)
        paquets.append((AX + d * math.cos(a), AY + d * math.sin(a), z + rnd.uniform(-.5, .5), t * rnd.uniform(.85, 1.15)))
    for x, y, z, t in paquets:
        C.poutre(o, (AX, AY, z - 1.6), (x, y, z), .10, B.BOIS)
        m = rnd.choice((vert, vert2))
        pts = [[(x + t * math.cos(b) * math.cos(c) * q, y + t * math.cos(b) * math.sin(c) * q, z + .8 * t * math.sin(b) * q)
                for c in [2 * pi * j / 11 for j in range(11)] for q in [rnd.uniform(.84, 1.12)]] for b in [-pi / 2 + pi * i / 7 for i in range(8)]]
        for i in range(7):
            for j in range(11):
                o.face([pts[i][j], pts[i][(j + 1) % 11], pts[i + 1][(j + 1) % 11], pts[i + 1][j]], None, m)
    for a in (.3, 2.5, 4.4):
        C.poutre(o, (AX, AY, ZP - .7), (AX + 1.1 * math.cos(a), AY + 1.1 * math.sin(a), ZP + .9), .08, B.BOIS)
    return o.fin()


def construire(B):
    random.seed(1913)
    B.cam.data.clip_end = 3000
    B.matiere("bois_clair", (.50, .27, .11), .7)

    def libre(x, y):
        return (HX - 60 < x < HX + 90 and HY - 45 < y < HY + 120) or math.hypot(x - AX, y - AY) < 7 or (abs(x - AX) < 34 and -60 < y < AY - 2) \
            or (abs(x - EX) < 48 and AY + 9 < y < 150)

    def foret(x, y):
        return (-60 < x < 150 and 0 < y < 60) or (170 < x < 330 and -220 < y < -90) or (-380 < x < -290 and 90 < y < 260) or math.hypot(x + 120, y + 230) < 45
    B.obj["sol"] = C.campagne(B, libre=libre, foret=foret) + [C.village(B, 150, 190), C.village(B, -60, -190, 9, 12), C.village(B, 250, -20, 4, 14)]
    B.obj["nuages"] = C.nuages(B, [(60, 120, 92, 22), (-80, 170, 105, 26), (150, 60, 84, 18), (-120, -60, 100, 20), (10, 240, 120, 30), (230, 180, 110, 30), (-220, 120, 92, 22)])
    for n in B.obj["nuages"]:
        n.visible_shadow = False
    B.obj["avion"], B.obj["helice"] = C.monoplan(B)
    av = B.obj["avion"]
    B.obj["assis"] = B.pion(0, 0, 0, B.ROUGE, 1.5)
    B.obj["assis"].parent = av
    B.obj["assis"].location = (-.32, 0, -.42)
    o = B.mailles("rouleau")                     # parachute roulé, sanglé derrière le siège
    voile = B.matiere("voile_roulee", (.80, .77, .70), .8)
    o.tube([(-2.75, .55), (-2.65, .95), (-1.95, 1), (-1.2, .95), (-1.1, .55)], .25, m=voile, z=.55, seg=18)
    for x in (-2.4, -1.9, -1.4):
        o.tube([(x - .04, 1), (x + .04, 1)], .262, m=B.ROUGE, z=.55, seg=18)
    B.obj["rouleau"] = o.fin()
    B.obj["rouleau"].parent = av
    B.obj["voile"] = C.parachute(B)
    B.obj["pegoud"] = B.pion(0, 0, 0, B.ROUGE)
    # l'arbre
    B.obj["arbre"] = [_grand_arbre(B)]
    # épave : même avion, plus une poussière
    poussiere = B.matiere("poussiere", (.42, .34, .24), 1)
    B.obj["poussiere"] = []
    for i in range(9):
        o = B.mailles("bouffee")
        for k in range(6):
            t0, t1 = -pi / 2 + pi * k / 6, -pi / 2 + pi * (k + 1) / 6
            o.anneau(0, 0, 0, math.cos(t0) + 1e-3, math.sin(t0), math.sin(t1), 0, 2 * pi, poussiere, ro1=math.cos(t1) + 1e-3, seg=16)
        B.obj["poussiere"].append((o.fin(lisser=True), 2 * pi * i / 9, random.uniform(.6, 1.2)))
    trace = B.matiere("trace", (.85, .02, .03), lueur=.7)
    B.obj["trace"] = []
    for i in range(110):
        c = P.cable(B, trace, .10)
        (xa, za, _), (xb, zb, _) = _route(i / 110), _route((i + 1) / 110)
        P.tendre(c, (xa, EY, za), (xb, EY, zb))
        B.obj["trace"].append(c)
    # aérodrome : hangars, public, caméras, gendarmes
    B.obj["hangars"] = [_hangar(B, HX - 6 + 21 * i, HY + 30) for i in range(3)]
    B.obj["gendarmes"] = [_gendarme(B) for _ in range(3)]
    B.obj["cinema"] = [_camera_film(B) for _ in range(3)]
    for c, (x, y, r) in zip(B.obj["cinema"], ((HX - 6, HY + 11, -.9), (HX + 3.5, HY + 12.5, -1.6), (HX + 9, HY + 10.5, -2.2))):
        c.location, c.rotation_euler = (x, y, 0), (0, 0, r)
    fo = P.foule(B, 40, 9)
    fo.hide_render = True
    B.obj["foule"] = [P.copie(B, fo, (HX - 26 + 9.5 * i, HY + 17 + (i % 2), 0), random.uniform(0, 6)) for i in range(8)]
    B.obj["foule2"] = [P.copie(B, fo, (HX - 26 + 9.5 * i, HY + 8, 0), random.uniform(0, 6)) for i in range(8)]
    # hangar de Buc : avion retourné sur tréteaux
    B.obj["buc"] = [_hangar(B, SX, SY, 15, 13, 5.6, 14)]
    o = B.mailles("treteaux")
    for y in (-2.7, 2.7):
        for x in (-.1, 1.5):
            for s in (-1, 1):
                C.poutre(o, (SX + x, SY + y + s * .55, .05), (SX + x, SY + y, 1.85), .06, B.mats["bois_clair"])
        C.poutre(o, (SX - .5, SY + y, 1.87), (SX + 1.9, SY + y, 1.87), .09, B.mats["bois_clair"])
    for s in (-1, 1):
        C.poutre(o, (SX - 4.4, SY + s * .6, .05), (SX - 4.4, SY, 2.35), .06, B.mats["bois_clair"])
    for i in range(3):                   # caisses, bidons
        o.boite(SX - 6.6 + .2 * i, SX - 5.4 + .1 * i, SY + 3.6, SY + 5.2, .06 + .8 * i, .06 + .8 * (i + 1) - .04, B.BOIS)
        o.anneau(SX + 5.9, SY + 2.4 + 1.1 * i, 0, .42, .06, 1.15, 0, 2 * pi, B.ACIER if i % 2 else B.MARINE, seg=20)
    B.obj["buc"].append(o.fin())
    B.obj["mecanos"] = [B.pion(0, 0, 0, m) for m in (B.IVOIRE, B.NOIR)]
    B.obj["mecanos"][0].location, B.obj["mecanos"][1].location = (SX + 3.3, SY - 2.6, .06), (SX - 3.4, SY - .9, .06)
    for k in ("lampe1", "lampe2"):
        B.obj[k] = B.lampe((0, 0, 0), 0, (1, .72, .45), .4)


def _pose(ob, pos, rot=(0, 0, 0), k=1):
    ob.location, ob.rotation_euler, ob.hide_render = pos, rot, False
    ob.scale = (k, k, k) if isinstance(k, (int, float)) else k


def _avion(B, pos, cabre=0, roulis=0, cap=0, u=0, pilote=True, rouleau=True, moteur=True):
    """cabre > 0 : nez vers le haut."""
    ob = B.obj
    _pose(ob["avion"], pos, (roulis, -cabre, cap))
    ob["helice"].hide_render = False
    ob["helice"].rotation_euler = (u * 83 if moteur else .7, 0, 0)
    ob["assis"].hide_render = not pilote
    ob["rouleau"].hide_render = not rouleau


def _lampe(B, nom, pos, e):
    B.obj[nom].location, B.obj[nom].data.energy = pos, e


def _tranche(B, x, y, z, u, sens):
    """Image commune au premier et au dernier plan : l'avion de trois quarts avant."""
    B.camera((x + entre(8.6, 7.2, u), y - entre(6.4, 9.5, u), z + entre(2.6, 1.6, u)), (x - entre(.6, 2.6, u), y, z + entre(.9, 4.0, u)), entre(30, 25, u), flou=.4)


def etat(B, plan, u):
    ob = B.obj
    B.montrer(ob["nuages"], plan in (0, 3, 9, 10))
    B.montrer(ob["sol"] + ob["arbre"], plan != 8)
    B.montrer(ob["hangars"], plan != 8)
    B.montrer(ob["cinema"], plan == 1)
    B.montrer(ob["foule"], plan in (1, 2))
    B.montrer(ob["foule2"], plan == 9)
    B.montrer(ob["buc"] + ob["mecanos"], plan == 8)
    for g, c in ob["gendarmes"]:
        B.montrer([g, c], plan == 1)
    B.montrer([p for p, _, _ in ob["poussiere"]] + ob["trace"], False)
    B.montrer([ob[k] for k in ("avion", "helice", "assis", "rouleau", "voile", "pegoud")], False)
    for k in ("lampe1", "lampe2"):
        ob[k].data.energy = 0
    B.soleil.data.color = JOUR
    B.soleil_vers((52, 0, 25), 4.0)
    B.contre.data.energy = .5
    e = []
    k = lisse(u)
    if plan in (0, 10):
        x, y, z = entre(-20, 30, u), -20, 100
        if plan == 0:                       # il est déjà à moitié sorti, la toile se gonfle
            _avion(B, (x, y, z), cabre=-.10 - .16 * k, roulis=.10 * math.sin(u * 5), u=u, pilote=False, rouleau=False)
            q = u ** 1.25
            px, pz = x - .45 - 3.6 * q, z + .25 + 2.6 * q
            _pose(ob["pegoud"], (px, y, pz), (.15 * math.sin(u * 9), -.35 - .25 * q, 0))
            g = entre(.36, 1, part(u, 0, .75))
            _pose(ob["voile"], (px - .5, y, pz + 1.0), (.05 * math.sin(u * 7), -.62 + .22 * q, 0), (g * .8, g * .8, entre(.62, .8, q)))
            _tranche(B, x, y, z, k, 1)
        else:                               # sur le dos, puis il se redresse : la vidéo reboucle
            r = pi * (1 - part(u, .22, .85))
            _avion(B, (x, y, z), cabre=-.10 * k, roulis=r, u=u)
            v = part(u, .1, .8)
            B.camera((x + 8.6, y - entre(7.6, 6.4, v), z + entre(-1.6, 2.6, v)), (x - .6, y, z + entre(-.1, .9, v)), 30, flou=.4)
    elif plan == 1:                         # il écarte les gendarmes
        _avion(B, (HX + 5.2, HY + 2.5, 1.83), cap=pi, u=0, pilote=False, moteur=False)
        xx = entre(HX - 5.9, HX + 1.6, part(u, 0, .95))
        _pose(ob["pegoud"], (xx, HY - .2 - .9 * math.sin(pi * part(u, .15, .85)), abs(math.sin(u * 17)) * .10))
        for i, (g, _) in enumerate(ob["gendarmes"]):
            gx = HX - 4.6 + 1.5 * i
            rec = part(u, .12 + .16 * i, .45 + .16 * i)
            _pose(g, (gx + .5 * rec, HY + entre(-.3, 1.9, rec) + .25 * i, 0), (entre(0, .16, math.sin(pi * rec)), 0, pi))
        B.soleil_vers((55, 0, -30), 4.2)
        B.camera((HX + entre(-7.0, -3.2, k), HY - entre(7.6, 7.4, k), entre(2.5, 2.1, k)), (HX + entre(-4.3, .9, k), HY + .5, entre(1.0, 1.15, k)), entre(33, 34, k), flou=.45)
        if u < .5:
            e.append(("LES GENDARMES", tuple(ob["gendarmes"][1][0].location[i] + (0, 0, 1.8)[i] for i in range(3)), "h"))
    elif plan == 2:                         # la toile roulée, juste derrière lui : l'avion roule et décolle
        x = HX - 20 + 34 * u ** 1.5
        z = 1.83 + 2.2 * part(u, .6, 1) + .04 * math.sin(u * 60) * (u < .6)
        _avion(B, (x, HY, z), cabre=.13 * part(u, .5, .9), u=u)
        B.soleil_vers((50, 0, -35), 4.2)
        B.camera((x - entre(5.0, 4.4, k), HY - entre(2.6, 5.4, k), z + entre(2.7, 1.9, k)), (x - entre(1.5, .6, k), HY, z + entre(.5, .4, k)), entre(34, 32, k), flou=.45)
        if u > .10:
            e.append(("LE PARACHUTE", (x - 1.9, HY, z + .8), "h"))
    elif plan == 3:                         # le piqué, la toile claque, il part à la verticale
        x, y = entre(-30, 8, u), 0
        z = 100 - 16 * u ** 1.6
        inc = -entre(.05, .55, part(u, 0, .45))
        parti = u > .46
        _avion(B, (x, y, z), cabre=inc, u=u, pilote=not parti, rouleau=u < .30)
        s = part(u, .30, .52)
        c, d = math.cos(inc), math.sin(inc)
        if u >= .30:
            if parti:
                q = (u - .46) / .54
                px, pz = x - .4 - 7.0 * q, z + .3 + 7.5 * q ** 1.1
                _pose(ob["pegoud"], (px, y, pz), (0, -.7 + .5 * q, 0))
                _pose(ob["voile"], (px - .4, y, pz + 1.2), (0, entre(-.75, -.25, q), 0), (entre(.75, .95, q), entre(.75, .95, q), entre(.75, .9, q)))
            else:
                _pose(ob["voile"], (x - 1.6 * c, y, z + .6 - 1.6 * d), (0, -1.0, 0), (entre(.10, .75, s), entre(.10, .75, s), entre(.35, .75, s)))
        f = part(u, .25, .95)
        B.camera((x + entre(3.5, 4.5, f), y - entre(8.5, 21, f), z + entre(1.6, 5.5, f)), (x - entre(.6, 4.4, f), y, z + entre(.4, 4.4, f)), entre(32, 27, f), flou=.4)
    elif plan == 4:                         # la chute s'arrête dans l'arbre
        q = part(u, 0, .48)
        z = entre(27, ZP, q)
        sec = part(u, .45, .60)
        _pose(ob["pegoud"], (AX, AY - .1, z), (0, .25 * math.sin(u * 11) * (1 - sec) + .10 * math.sin(u * 40) * sec * (1 - part(u, .6, .9)), 0))
        aff = part(u, .50, .85)             # la voile retombe sur l'arbre d'à côté
        _pose(ob["voile"], (AX + entre(0, 3.0, aff), AY + entre(-.1, 1.8, aff), z + 1.2 - 4.4 * aff), (0, .22 * math.sin(u * 9) * (1 - aff) + .75 * aff, 0),
              (.9, .9, entre(.9, .72, aff)))
        B.soleil_vers((52, 0, -25), 4.2)
        B.camera((AX - entre(6, 3, k), AY - entre(25, 14.5, k), entre(19, 14.5, k)), (AX + entre(0, .5, k), AY, entre(25.5, 12.2, part(u, 0, .55))), entre(27, 33, k), flou=.4)
        if u > .52:
            e.append(("15 M DE HAUT", (AX - .1, AY - .1, ZP + .9), "g"))
    elif plan in (5, 6):                    # du haut de l'arbre, il regarde son avion voler sans lui
        B.contre.data.energy = 2.2
        _pose(ob["pegoud"], (AX, AY - .1, ZP), (0, entre(0, .12, k) if plan == 5 else .12 * math.sin(u * 4), 0))
        B.soleil_vers((55, 0, -20), 4.0)
        if plan == 5:
            _avion(B, (entre(AX - 5.5, AX + 5, u), entre(AY + 13, AY + 26, u), entre(18, 23.5, k)), cabre=.20 * math.sin(u * 5), roulis=.55 * math.sin(u * 6 + .5), cap=entre(.35, .9, u), u=u, pilote=False, rouleau=False)
            B.camera((AX + entre(1.6, 1.2, k), AY - entre(6.4, 7.6, k), ZP + 1.6), (AX + entre(-1.2, .2, k), AY + 4, ZP + entre(1.0, 1.9, k)), 28, flou=.25)
            if .2 < u:
                e.append(("PERSONNE À BORD", tuple(ob["avion"].location), "h"))
        else:
            t = min(1, u / .80) ** 1.05
            x, z, a = _route(t)
            chute = t >= 1
            _avion(B, (x, EY, z), cabre=0, roulis=.5 * math.sin(t * 8) * (t > .55), u=u, pilote=False, rouleau=False, moteur=not chute)
            ob["avion"].rotation_euler = (.55 * math.sin(pi * part(t, .55, .85)), -a, 0)
            for i, c in enumerate(ob["trace"]):
                c.hide_render = (i + 1) / 110 > t
            if chute:
                p = (u - .80) / .20
                for b, an, g in ob["poussiere"]:
                    r = entre(1, 5.5, p ** .5) * g
                    _pose(b, (x + r * math.cos(an), EY + r * math.sin(an) * .6, .8 + 2.4 * p ** .6 * g), k=entre(.6, 2.3, p ** .5) * g)
            B.camera((AX + 1.0, AY - entre(7.2, 8.2, k), ZP + 2.8), (AX - .6, AY + 30, ZP + entre(2.4, .2, part(u, .5, .85))), 25, flou=.15)
    elif plan == 7:                         # devant l'épave, il se met lui-même à l'envers
        _pose(ob["avion"], (EX, EY + 1, 1.0), (pi - .22, -.12, .55))
        ob["helice"].hide_render = False
        ob["helice"].rotation_euler = (.9, 0, 0)
        q = part(u, .42, .74)
        saut = math.sin(pi * q)
        _pose(ob["pegoud"], (EX - 1.2 + 1.9 * u, EY - 5.2, 1.72 * lisse(q) + 1.1 * saut), (0, pi * q, 0))
        B.soleil_vers((52, 0, -30), 4.2)
        B.camera((EX + entre(-4.5, 1.5, k), EY - entre(14.5, 12.8, k), entre(2.6, 1.9, k)), (EX - .3, EY - 2, entre(.75, .95, k)), 36, flou=.4)
    elif plan == 8:                         # avion renversé sur tréteaux
        _pose(ob["avion"], (SX, SY, 2.22), (pi, 0, 0))
        ob["helice"].hide_render, ob["assis"].hide_render = False, False
        ob["helice"].rotation_euler = (.5, 0, 0)
        ob["avion"].rotation_euler = (pi + .035 * math.sin(u * 13), 0, 0)
        B.soleil_vers((50, 0, -20), 1.6)
        _lampe(B, "lampe1", (SX + .5, SY - 2.6, 4.9), 460)
        _lampe(B, "lampe2", (SX - 2.6, SY - 3.4, 1.7), 170)
        B.camera((SX - entre(5.2, 2.7, k), SY - entre(10.0, 5.6, k), entre(2.3, 1.45, k)), (SX - .2, SY, entre(2.0, 1.45, k)), entre(31, 34, k), flou=.4)
        if u > .25:
            e.append(("LA TÊTE EN BAS", (SX - .32, SY - .2, 1.5), "g"))
    else:                                   # plan 9 : le passage sur le dos, au-dessus de la foule
        x = entre(HX - 34, HX + 22, u)
        r = pi * part(u, .10, .52)
        z = 19 + 3 * math.sin(pi * part(u, .05, .55))
        _avion(B, (x, HY - 4, z), cabre=.10 * math.sin(u * 5), roulis=r, u=u)
        B.soleil_vers((52, 0, -30), 4.2)
        B.camera((x + entre(6.5, -5.4, k), HY - entre(15, 13.2, k), z + entre(.6, -1.1, k)), (x - entre(.4, .9, k), HY - 4, z - entre(.8, 1.1, k)), entre(30, 36, k), flou=.35)
        if u > .56:
            e.append(("SUR LE DOS : 400 M", (x + .4, HY - 4, z + .4), "h"))
    return e
