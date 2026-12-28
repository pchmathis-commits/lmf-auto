"""Et si tous les Français montaient les uns sur les autres ? 69,1 millions x 1,70 m : jusqu'où va la pile (décor spatial : decor_espace.py)."""
import math
import random

from ..base import entre, lisse, part, pi
from .. import decor_ciel as C
from .. import decor_eiffel as T
from .. import decor_espace as S
from .. import decor_paris as P

EPISODE = {
    "titre": "Et si les Français montaient les uns sur les autres ?",
    "accroche": [("TOUS LES FRANÇAIS", 1), ("LES UNS SUR LES AUTRES", 0)],
    "phrases": [
        {"voix": "Et si tous les Français montaient les uns sur les autres ?", "plan": 0, "rouge": ["tous", "français"]},
        {"voix": "À 30, tu dépasses l'Arc de triomphe.", "plan": 1, "rouge": ["30", "arc", "triomphe"]},
        {"voix": "À 195, la tour Eiffel.", "plan": 2, "rouge": ["195", "eiffel"]},
        {"voix": "À 2 830, le mont Blanc !", "plan": 3, "rouge": ["2", "830", "blanc"]},
        {"voix": "À 235 000, la Station spatiale te frôle.", "plan": 4, "rouge": ["235", "000", "station", "spatiale"]},
        {"voix": "Et il reste encore 68 millions de Français !", "plan": 5, "rouge": ["68", "millions"]},
        {"voix": "Alors on continue… jusqu'à la Lune ?", "plan": 6, "rouge": ["lune"]},
        {"voix": "Raté ! La pile s'arrête à 117 000 kilomètres : même pas un tiers du chemin.", "plan": 7, "rouge": ["raté", "117", "000", "tiers"]},
        {"voix": "Mais avec toute l'Union européenne, tu fais l'aller… et quasiment le retour !", "plan": 8, "rouge": ["union", "européenne", "retour"]},
        {"voix": "Toi, tu te mets tout en bas… ou tout en haut ?", "plan": 9, "rouge": ["bas", "haut"]},
    ],
    "description": "69,1 millions d'habitants en France, 1,70 m chacun : la pile monterait à environ 117 000 km. L'Arc de triomphe (50 m) est dépassé à 30 personnes, "
                   "la tour Eiffel (330 m) à 195, le mont Blanc (4 807 m) à 2 830, l'orbite de la Station spatiale (environ 400 km) vers 235 000. La Lune est à 384 400 km : "
                   "il en faudrait 226 millions. Avec les 452 millions d'habitants de l'Union européenne, on obtient environ 768 000 km : un aller-retour, à quelques centaines de kilomètres près. "
                   "Et toi, tu te mets où ?\n\n"
                   "Animation 3D, calcul pour rire : 1,70 m est une taille ronde (les enfants sont plus petits), et une vraie pile serait impossible. "
                   "Dans l'espace, la Terre, la Lune et les pions sont agrandis ; la distance entre les deux est respectée. Les décors sont schématiques.",
    "hashtags": ["#EtSi", "#France", "#Lune", "#TourEiffel", "#3D"],
    "sources": ["Insee, Bilan démographique 2025 : 69,1 millions d'habitants au 1er janvier 2026, insee.fr/fr/statistiques/8719824",
                "Eurostat, population de l'Union européenne au 1er janvier 2026 : 452,0 millions",
                "CNES, La Lune (384 400 km) et La Station spatiale internationale (400 km) : cnes.fr/dossiers/lune, cnes.fr/dossiers/iss",
                "Mont Blanc : 4 807,47 m, mesure des géomètres-experts, 2026 ; tour Eiffel : 330 m, toureiffel.paris ; Arc de triomphe : 49,54 m"],
    "musique": "explication.mp3",
}

NUIT, JOUR = (.55, .68, 1), (1, .77, .53)
H = 1.7
PX, PY = 0.0, -17.0                      # pied de la pile, devant l'Arc
EX, EY = -13.0, -13.0                    # pile à côté de la tour Eiffel
MY = -235.0                               # pile devant le sommet du mont Blanc
PILE, LUNE = 117.5, 384.4                # milliers de kilomètres
GROS = 6.0                               # agrandissement de la Terre et de la Lune dans la vue d'ensemble


def construire(B):
    random.seed(69)
    ob = B.obj
    B.cam.data.clip_end = 40000
    bleu, vert = B.matiere("pion_bleu", (.05, .16, .42), .45), B.matiere("pion_vert", (.05, .22, .15), .5)
    couleurs = [B.IVOIRE, bleu, B.NOIR, B.LAITON, vert]
    ob["toi"] = B.pion(0, 0, 0, B.ROUGE)
    mod = [B.pion(0, 0, 0, c) for c in couleurs]
    ob["seuls"] = mod + [P.copie(B, mod[i % 5], (0, 0, 0)) for i in range(5, 40)]
    ob["segments"] = []
    for g in range(3):                   # colonnes de dix, à empiler
        o = B.mailles("segment")
        for i in range(10):
            P.petit_pion(o, 0, 0, H * i, couleurs[(i * 2 + g + i // 5) % 5], 1, 14)
        ob["segments"].append(o.fin())
    ob["segments"] += [P.copie(B, ob["segments"][i % 3], (0, 0, 0)) for i in range(3, 30)]
    # --- place de l'Étoile
    o = B.mailles("place")
    pave, trottoir = B.matiere("pave", (.20, .185, .17), .9, (1.6, .8)), B.matiere("trottoir", (.36, .32, .27), .9)
    o.anneau(0, 0, 0, 60, -1, 0, 0, 2 * pi, pave, seg=90)
    o.anneau(0, 0, 60, 190, -1.2, -.05, 0, 2 * pi, B.matiere("chaussee", (.11, .105, .11), .9), seg=90)
    o.anneau(0, 0, 76, 118, -1, .15, 0, 2 * pi, trottoir, seg=90)
    ob["place"] = [o.fin(), P.arc_de_triomphe(B, 0)]
    ob["place"][1].rotation_euler = (0, 0, pi / 2)
    im = P.immeuble(B, 24, 14)
    im.hide_render = True
    ar = P.arbre(B, 11)
    ar.hide_render = True
    for i in range(24):
        a = 2 * pi * (i + .5) / 24
        for r in (92, 128, 164):
            n = round(r / 92)
            ob["place"].append(P.copie(B, im, (r * math.cos(a), r * math.sin(a), 0), a - pi / 2, 1 if n == 1 else 1.12))
        ob["place"].append(P.copie(B, ar, (72 * math.cos(a), 72 * math.sin(a), 0), a, random.uniform(.8, 1.05)))
    ob["attente"] = [P.copie(B, P.foule(B, 26, 7, 11 + i, couleurs), (x, y, 0), rot) for i, (x, y, rot) in
                     enumerate(((-7.2, -14.5, .3), (7.2, -13.5, 1.2), (-1.5, -8.5, 2.0), (10, -20.5, 2.6), (-10.5, -21, .8)))]
    for x in [o for o in B.S.collection.objects if o.name.startswith("foule")]:
        x.hide_render = True
    # --- tour Eiffel, avec la ville de l'appartement secret
    from .appartement import _ville
    ob["eiffel"] = _ville(B) + T.tour(B) + [T.sommet(B, moderne=True), T.cabine(B)]
    # --- mont Blanc, mer de nuages, alpinistes
    rnd = random.Random(4807)
    ob["blanc"] = [S.mont_blanc(B)]
    ob["blanc"] += C.nuages(B, [(x, y, rnd.uniform(4230, 4330), rnd.uniform(150, 260)) for x, y in ((rnd.uniform(-1500, 1500), rnd.uniform(-330, 2600)) for _ in range(150)) if math.hypot(x, y) > 420])
    ob["alpins"] = [P.copie(B, mod[i], (-1.8 + 1.7 * i, -4 + .6 * (i % 2), 4806.7)) for i in (1, 3, 4)]
    o = B.mailles("drapeau")
    o.boite(-3.6, -3.3, -4, -3.8, 4805, 4818, B.ACIER)
    for k, c in enumerate((B.MARINE, B.IVOIRE, B.ROUGE)):
        o.boite(-3.3 + 2.4 * k, -.9 + 2.4 * k, -3.95, -3.85, 4813, 4818, c)
    ob["alpins"].append(o.fin())
    # --- espace
    ob["etoiles"] = S.etoiles(B)
    ob["terre"] = S.terre(B, 6371)
    ob["station"] = S.station(B)
    ob["foule_terre"] = []
    f = P.foule(B, 60, 11, 21, couleurs + [B.IVOIRE, B.LAITON])
    f.hide_render = True
    for i in range(9):
        a = 2 * pi * i / 8
        r = 0 if i == 8 else 210
        ob["foule_terre"].append(P.copie(B, f, (r * math.cos(a), r * math.sin(a), -400 - r * r / 12742), a, 13))
    ob["petite_terre"] = S.terre(B, 6.371 * GROS, 35, 10)
    ob["lune"] = S.lune(B, 1.737 * GROS)
    trait = B.matiere("trait", (.70, .82, 1), lueur=2.5)
    o = B.mailles("trait")
    o.boite(-.012, .012, -.012, .012, -1.6, 1.6, trait)
    ob["traits"] = [o.fin()]
    ob["traits"] += [P.copie(B, ob["traits"][0], (0, 0, 0)) for _ in range(23)]
    o = B.mailles("tiret")
    o.boite(-.7, .7, -.2, .2, -3, 3, B.matiere("tiret", (1, .10, .10), lueur=1.8))
    ob["tirets"] = [o.fin()]
    ob["tirets"] += [P.copie(B, ob["tirets"][0], (0, 0, 0)) for _ in range(17)]
    eu = [bleu, B.LAITON, B.IVOIRE]
    m2 = [B.pion(0, 0, 0, c) for c in eu]
    ob["europe"] = m2 + [P.copie(B, m2[i % 3], (0, 0, 0)) for i in range(3, 80)]
    for k in ("l1", "l2"):
        ob[k] = B.lampe((0, 0, 0), 0, (1, .70, .42), .6)


def _pose(o, x, y, z, rot=(0, 0, 0), k=(1, 1, 1)):
    o.location, o.rotation_euler, o.scale, o.hide_render = (x, y, z), rot, k, False


def _lampe(B, nom, pos, e, c=(1, .70, .42)):
    B.obj[nom].location, B.obj[nom].data.energy, B.obj[nom].data.color = pos, e, c


def _colonne(B, x, y, haut, bas, vent=0.0, k=1.0, penche=0.0):
    """Colonne de dizaines sous le pion rouge (tête du rouge à z = haut). vent = balancement du sommet, en mètres."""
    ob = B.obj
    pas = 10 * H * k
    z = haut - H * k
    long_ = max(1.0, haut - bas)
    for s in ob["segments"]:
        z -= pas
        if z + pas < bas:
            break
        d0, d1 = (max(0, v - bas) / long_ for v in (z, z + pas))
        x0, x1 = vent * d0 * d0, vent * d1 * d1
        _pose(s, x + x0, y, z, (0, math.atan2(x1 - x0, pas), 0), (k, k, k))
    _pose(ob["toi"], x + vent, y, haut - H * k, (0, penche + 2 * vent / long_, 0), (k, k, k))


def _petits(B, haut, vent=0.0, ecrase=0.0):
    """Pile courte devant l'Arc, pion par pion. ecrase : tassement de celui du bas."""
    ob = B.obj
    n = haut / H
    for i, o in enumerate(ob["seuls"]):
        z = haut - H * (i + 2)
        if z < -H:
            break
        q = max(0, z) / max(1, haut)
        tasse = ecrase if abs(z) < .3 else 0
        _pose(o, PX + vent * q * q + .05 * math.sin(2.4 * i), PY, z, (0, 1.4 * vent * q / max(3, n), 0), (1 + .35 * tasse, 1 + .35 * tasse, 1 - .16 * tasse))
        o.location.z -= 0 if tasse else ecrase * .16 * H * (z > .3)
    _pose(ob["toi"], PX + vent, PY, haut - H - ecrase * .16 * H, (0, 1.6 * vent / max(3, n), 0))


def _trajet(d):
    """Position (x, z, angle) après une longueur d sur l'aller-retour Terre, Lune, Terre."""
    r = 26.0
    h = LUNE
    if d < h:
        return -r, d, 0
    a = (d - h) / r
    if a < pi:
        return -r * math.cos(a), h + r * math.sin(a), a
    return r, h - (d - h - pi * r), pi


def etat(B, plan, u):
    ob = B.obj
    k = lisse(u)
    B.montrer(ob["place"] + ob["attente"], plan in (0, 1, 9))
    B.montrer(ob["eiffel"], plan == 2)
    B.montrer(ob["blanc"] + ob["alpins"], plan == 3)
    B.montrer(ob["etoiles"], plan in (4, 5, 6, 7, 8))
    B.montrer(ob["terre"], plan in (4, 5))
    B.montrer(ob["foule_terre"], plan == 5)
    B.montrer(ob["petite_terre"], plan in (7, 8))
    B.montrer([ob["lune"], ob["station"], ob["toi"]], False)
    B.montrer(ob["seuls"] + ob["segments"] + ob["traits"] + ob["tirets"] + ob["europe"], False)
    ob["etoiles"].location = (0, 0, 0)
    for o in ob["terre"]:
        o.location = (0, 0, -6371 - 400)
    for o in ob["petite_terre"]:         # agrandies, mais les surfaces qui se font face restent à la bonne distance
        o.location = (0, 0, -6.371 * (GROS - 1))
    ob["l1"].data.energy = ob["l2"].data.energy = 0
    B.soleil.data.color = JOUR
    B.soleil_vers((58, 0, -38), 3.2)
    e = []
    if plan in (0, 9):                   # la pile grandit par le bas ; à la fin, celui d'en dessous souffre
        if plan == 0:
            q = u * 5.2
            pousse = int(q) + lisse(min(1, (q % 1) * 1.7))
            haut = H * (4 + pousse)
            vent = (.10 + .30 * u) * math.sin(u * 13)
            B.camera((entre(2.6, 4.6, k), PY - entre(9.6, 13.0, k), entre(3.2, 10.0, k)), (0, PY, haut - entre(2.5, 3.3, k)), 27, flou=.3)
            _petits(B, haut, vent)
        else:
            haut = H * 4
            _petits(B, haut, .12 * math.sin(u * 14), .5 + .5 * math.sin(u * 34))
            ob["seuls"][2].rotation_euler = (0, .07 * math.sin(u * 60), 0)
            B.camera((entre(1.6, 2.6, k), PY - entre(8.6, 10.8, k), entre(2.0, 3.2, k)), (0, PY, entre(1.9, 2.9, k)), 27, flou=.3)
            if u > .28:
                e.append(("EN BAS ?", (.3, PY, 1.3), "d"))
            if u > .62:
                e.append(("EN HAUT ?", (-.2, PY, haut - .3), "g"))
        for i, f in enumerate(ob["attente"]):
            f.location.z = .16 * abs(math.sin(u * 15 + 1.3 * i))
        _lampe(B, "l1", (3.5, PY - 5, 4), 700)
        B.soleil_vers((56, 0, -36), 3.0)
    elif plan == 1:                      # au-dessus de l'Arc de triomphe
        haut = entre(24, 30 * H + 1.2, part(u, 0, .72))
        _petits(B, haut, .75 * math.sin(u * 9))
        B.camera((entre(7.5, 6.0, k), PY - entre(15, 10.5, k), haut + entre(-1.5, -.9, k)), (entre(-.8, -1.6, k), PY + entre(3, 5, k), haut - entre(3.5, 3.0, k)), entre(27, 26, k), flou=.2)
        if u > .55:
            e.append(("L'ARC : 50 M", (-9, -11, 48.5), "b"))
    elif plan == 2:                      # à côté de l'antenne de la tour Eiffel
        haut = entre(276, 195 * H + 1, part(u, 0, .75))
        _colonne(B, EX, EY, haut, 0, 1.3 * math.sin(u * 7), penche=.05 * math.sin(u * 20))
        B.camera((EX - entre(3, 6.5, k), EY - entre(15, 9.5, k), haut + entre(2.5, 7.8, k)), (EX + entre(3.5, 4.6, k), EY + entre(6, 5, k), haut - entre(3.5, 6.5, k)), entre(27, 24, k), flou=0)
        B.soleil_vers((58, 0, -44), 3.0)
        if u > .5:
            e.append(("TOUR EIFFEL : 330 M", (0, 0, 322), "d"))
    elif plan == 3:                      # au-dessus des nuages
        haut = entre(4770, 4813, part(u, 0, .75))
        _colonne(B, 0, MY, haut, 4300, 1.6 * math.sin(u * 6), penche=.05 * math.sin(u * 20))
        B.camera((entre(-7, -4.8, k), MY - entre(12, 11, k), haut + entre(-.5, -1.5, k)), (entre(-.2, .6, k), MY + 6, haut - entre(1.0, 2.0, k)), entre(26, 25, k), flou=0)
        B.soleil.data.color = (1, .72, .50)
        B.soleil_vers((60, 0, -72), 4.0)
        if u > .45:
            e.append(("MONT BLANC : 4 807 M", (1, -4, 4818), "h"))
    elif plan == 4:                      # la Station spatiale passe au ras de la tête
        peur = part(u, .30, .55)
        _colonne(B, 0, 0, 0, -400, 0, penche=-.5 * peur)
        B.montrer(ob["station"], True)
        sx = entre(-22, 9, u)
        _pose(ob["station"], sx, entre(8.5, 6.5, u), 1.9, (.42, .05, .10), (.55,) * 3)
        B.camera((entre(-2.4, 1.6, k), -8.6, entre(.7, 1.1, k)), (entre(.4, .2, k), 0, entre(-1.0, -.7, k)), 25, flou=0)
        B.soleil_vers((52, 0, -40), 4.2)
        _lampe(B, "l1", (-2.5, -5, 1.5), 260)
        if u > .10:
            e.append(("400 KM D'ALTITUDE", (.2, 0, -1.9), "d"))
    elif plan == 5:                      # il regarde en bas : tous ceux qui attendent
        _colonne(B, 0, 0, 0, -400, 0, penche=.10 * math.sin(u * 9))
        for i, f in enumerate(ob["foule_terre"]):
            f.location.z = -400 - (0 if i == 8 else 3.5) + 7 * abs(math.sin(u * 13 + 1.7 * i))
        B.camera((entre(.9, 1.7, k), entre(-3.3, -4.4, k), entre(2.5, 5.2, k)), (entre(-.05, -.2, k), entre(.55, .3, k), entre(-5, -7, k)), entre(26, 25, k), flou=0)
        B.soleil_vers((40, 0, -40), 4.0)
        _lampe(B, "l1", (2, -3, 2.5), 160)
        if u > .35:
            e.append(("68 MILLIONS", (-190, 90, -380), "b"))
    elif plan == 6:                      # cap sur la Lune
        _colonne(B, 0, 0, 0, -400, .35 * math.sin(u * 8), penche=-.14)
        gr = entre(3.0, 4.2, k)
        _pose(ob["lune"], entre(68, 97, k), 150, entre(108, 190, k), (.3, .2, .5), (gr, gr, gr))
        rnd = random.Random(7)
        for i, t in enumerate(ob["traits"]):
            v, a, r = rnd.uniform(1.6, 3.2), rnd.uniform(0, 2 * pi), rnd.uniform(3.2, 9)
            z = 9 - ((u * v + rnd.random()) % 1) * 22
            _pose(t, r * math.cos(a), r * math.sin(a) + 2, z, k=(1, 1, v * .5))
        B.camera((entre(-1.6, -2.4, k), entre(-7.4, -6.2, k), entre(-3.2, -4.6, k)), (entre(.4, .5, k), 0, entre(-.4, .1, k)), 26, flou=0)
        B.soleil_vers((50, 0, -40), 4.2)
        _lampe(B, "l1", (-3, -5, -1), 260)
    elif plan == 7:                      # raté : la vue d'ensemble, distances exactes
        arret = part(u, .0, .20)
        haut = entre(104, PILE, arret)
        g = 11.0
        for i, o in enumerate(ob["seuls"]):
            z = haut - H * g * (i + 2)
            if z < -30:
                break
            _pose(o, 0, 0, z, k=(g, g, g))
        _pose(ob["toi"], 0, 0, haut - H * g, (0, .22 * math.sin(u * 60) * (.18 < u < .34), 0), (g, g, g))
        _pose(ob["lune"], 0, 0, LUNE + 1.737 * (GROS - 1), (.3, .2, .5))
        n = part(u, .42, .75) * len(ob["tirets"])
        for i, t in enumerate(ob["tirets"]):
            _pose(t, 0, 0, PILE + 12 + 15 * i, k=(1.6, 1, 1.2))
            t.hide_render = i >= n
        q = part(u, .16, .60)
        B.camera((entre(-26, -40, q), entre(-90, -770, q), entre(112, 110, q)), (0, 0, entre(98, 99, q)), entre(30, 34, q), flou=0)
        B.soleil_vers((60, 0, -50), 4.4)
        if .20 < u:
            e.append(("117 000 KM", (0, 0, PILE), "d"))
        if u > .62:
            e.append(("LA LUNE : 384 400 KM", (6, 0, LUNE + 4), "d"))
    else:                                # l'Union européenne : aller, demi-tour, presque le retour
        d, g = entre(PILE - 20, 814, part(u, .03, .93)), 9.0
        for i, o in enumerate(ob["europe"]):       # la file suit la tête, elle sort de la Terre
            q = d - 15.3 * (i + 1)
            if q < -25:
                break
            x, z, a = _trajet(max(q, 0))
            _pose(o, x, 0, z if q > 0 else q, (0, a, 0), (g, g, g))
        x, z, a = _trajet(d)
        _pose(ob["toi"], x, 0, z, (0, a, 0), (12.0,) * 3)
        _pose(ob["lune"], 0, 0, LUNE + 1.737 * (GROS - 1), (.3, .2, .5))
        pres = part(u, .02, .30) * (1 - part(u, .62, .92))          # la caméra suit la tête autour de la Lune, puis recule
        B.camera((entre(entre(-40, 40, k), .45 * x + 10, pres), entre(-770, -250, pres), entre(110, z - 40, pres)), (entre(0, .5 * x, pres), 0, entre(99, z - 28, pres)), 34, flou=0)
        B.soleil_vers((60, 0, -50), 4.4)
        if u < .45:
            e.append(("452 MILLIONS", (x, 0, z + 6), "g"))
        elif u > .86:
            e.append(("LE RETOUR", (26, 0, 230), "d"))
    return e
