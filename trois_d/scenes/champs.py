"""Et si le porte-avions Charles-de-Gaulle se garait sur les Champs-Élysées ? Comparaison de tailles à la vraie échelle."""
import math
import random

from ..base import entre, lisse, part, pi
from .. import decor_paris as P

EPISODE = {
    "titre": "Et si un porte-avions se garait sur les Champs-Élysées ?",
    "accroche": [("UN PORTE-AVIONS", 1), ("SUR LES CHAMPS-ÉLYSÉES", 0)],
    "phrases": [
        {"voix": "Et si le porte-avions Charles-de-Gaulle se garait sur les Champs-Élysées ?", "plan": 0, "rouge": ["porte-avions", "champs-élysées"]},
        {"voix": "L'avenue fait 70 mètres de large. Lui, 64. Ça rentre !", "plan": 1, "rouge": ["70", "64", "rentre"]},
        {"voix": "Depuis ton toit, tu pourrais presque toucher les avions.", "plan": 2, "rouge": ["toit", "toucher"]},
        {"voix": "Mais il pèse plus que quatre tours Eiffel… et dessous, il y a le métro.", "plan": 3, "rouge": ["quatre", "eiffel", "métro"]},
        {"voix": "Et au bout, l'Arc de Triomphe est 25 mètres trop bas. Bloqué !", "plan": 4, "rouge": ["25", "bloqué"]},
        {"voix": "Sauf que son avion de chasse, lui…", "plan": 5, "rouge": ["avion"]},
        {"voix": "passe sous l'arche ! Moins de 2 mètres de chaque côté.", "plan": 6, "rouge": ["passe", "2", "mètres"]},
        {"voix": "Impossible ? En 1919, Charles Godefroy l'a vraiment fait.", "plan": 7, "rouge": ["1919", "vraiment"]},
        {"voix": "Et toi, tu le garerais où ?", "plan": 8, "rouge": ["où"]},
    ],
    "description": "Le porte-avions Charles-de-Gaulle mesure 261,5 m de long, 64,36 m de large et 75 m de haut, pour 42 000 tonnes. "
                   "L'avenue des Champs-Élysées fait 70 m de large : à la vraie échelle, il y tiendrait. L'Arc de Triomphe, lui, culmine à 49,54 m, "
                   "et sa grande arche fait environ 14,5 m de large. Un avion de chasse embarqué a 10,90 m d'envergure. "
                   "Le 7 août 1919, Charles Godefroy est réellement passé sous l'arche en biplan. Et toi, tu le garerais où ?\n\n"
                   "Animation 3D, situation imaginaire : le navire, les avions, les immeubles et la station de métro sont schématiques, "
                   "les grandes dimensions sont réelles.",
    "hashtags": ["#PorteAvions", "#ChampsÉlysées", "#Paris", "#ArcDeTriomphe", "#3D"],
    "sources": ["Porte-avions Charles-de-Gaulle, 261,5 x 64,36 x 75 m, 42 000 t : fiche du ministère des Armées ; Sénat, rapport 559 (2019-2020)",
                "Avenue des Champs-Élysées, 70 m de large, 1 910 m : Archives nationales, référentiel des lieux de Paris",
                "Arc de triomphe, 49,54 m, grande arche : Centre des monuments nationaux ; Chemins de mémoire (ministère des Armées)",
                "Tour Eiffel, 10 100 tonnes : toureiffel.paris, chiffres clés",
                "Avion de chasse embarqué, 10,90 m d'envergure : ministère des Armées, fiche technique",
                "Charles Godefroy, 7 août 1919 : ministère des Armées, archives.defense.gouv.fr"],
    "musique": "filature.mp3",
}

L, PONT = 261.5, 27.0                 # longueur, hauteur du pont au-dessus de la quille (schématique)
XC = 48                               # plan de coupe du métro
XA = 420                              # Arc de triomphe
TOIT = 26.0
NUIT, JOUR = (.55, .68, 1), (1, .77, .53)
BABORD = [(0, 13), (12, 21), (45, 30), (150, 32.18), (196, 32.18), (205, 15), (240, 12), (261.5, 10.5)]
TRIBORD = [(0, 15), (50, 21), (72, 31), (190, 32.18), (206, 21), (226, 14), (261.5, 10.5)]
STATIONS = [0, 4, 12, 20, 32, 45, 50, 60, 72, 90, 110, 130, 150, 170, 190, 196, 205, 206, 215, 226, 234, 240, 247, 253, 258, 261.5]
LAMPES = ("lampe_quai", "lampe_toi", "lampe_arc")


def _bord(t, x):
    for (a, ya), (b, yb) in zip(t, t[1:]):
        if a <= x <= b:
            return entre(ya, yb, (x - a) / (b - a))
    return t[-1][1]


def _coque(x, long, demi, arriere):
    """Demi-largeur de la coque à une hauteur donnée."""
    if x >= long:
        return .05
    av = min(1, ((long - x) / 95) ** .72)
    ar = min(1, arriere + (1 - arriere) * (x / 40) ** .7)
    return max(.05, demi * av * ar)


def _navire(B):
    gris = B.matiere("coque_grise", (.30, .335, .38), .55)
    bas = B.matiere("carene", (.045, .05, .065), .6)
    pont = B.matiere("pont", (.075, .08, .09), .85)
    blanc = B.matiere("marquage", (.75, .75, .72), .7)
    jaune = B.matiere("marquage_jaune", (.75, .52, .08), .7)
    hublot = B.matiere("hublot", (1, .55, .2), lueur=5)
    o = B.mailles("navire")
    niveaux = [(.3, 238, 9.5, .45), (3.5, 243, 15.2, .55), (9.4, 247, 15.75, .75), (21.5, 256, 17.5, .85)]
    mats = [bas, bas, gris, gris, gris]
    for s, t in ((1, BABORD), (-1, TRIBORD)):
        an = [[(x * lo / L, s * _coque(x * lo / L, lo, w, ar), z) for x in STATIONS] for z, lo, w, ar in niveaux]
        an += [[(x, s * _bord(t, x), z) for x in STATIONS] for z in (PONT - 1.6, PONT)]
        for k in range(len(an) - 1):
            for i in range(len(STATIONS) - 1):
                f = [an[k][i], an[k][i + 1], an[k + 1][i + 1], an[k + 1][i]]
                o.face(f if s < 0 else f[::-1], None, mats[k])
            for i in (0, -1):            # poupe et étrave
                a, b = an[k][i], an[k + 1][i]
                o.face([(a[0], 0, a[2]), a, b, (b[0], 0, b[2])], None, mats[k])
    for a, b in zip(STATIONS, STATIONS[1:]):
        o.face([(a, -_bord(TRIBORD, a), PONT), (b, -_bord(TRIBORD, b), PONT), (b, _bord(BABORD, b), PONT), (a, _bord(BABORD, a), PONT)], None, pont)
    # marquages : piste oblique (8,5 degrés) et piste avant
    z = PONT + .04

    def trait(x0, y0, x1, y1, w, m):
        lo = math.hypot(x1 - x0, y1 - y0)
        nx, ny = -(y1 - y0) / lo * w / 2, (x1 - x0) / lo * w / 2
        o.face([(x0 - nx, y0 - ny, z), (x1 - nx, y1 - ny, z), (x1 + nx, y1 + ny, z), (x0 + nx, y0 + ny, z)], None, m)

    def ax(d, u):
        return 6 + 192 * u, -6 + 28.7 * u + d
    for d in (-11.5, 9.5):
        trait(*ax(d, .05), *ax(d, .98), .8, blanc)
    for k in range(16):
        trait(*ax(-1, .04 + k * .06), *ax(-1, .07 + k * .06), .7, blanc)
    trait(182, -4.5, 256, -1.5, .5, jaune)
    trait(178, -9, 254, -5.5, .6, blanc)
    for k in range(3):
        trait(*ax(-11, .13 + .05 * k), *ax(9, .13 + .05 * k), .3, jaune)
    # îlot : passerelles, radars, mât qui culmine à 75 m
    for x0, x1, y0, y1, a, b in ((146, 186, -30.5, -20.5, PONT, 35), (149, 183, -30, -21, 35, 41), (152, 178, -29.5, -21.5, 41, 46.5), (156, 170, -28.5, -22.5, 46.5, 52)):
        o.boite(x0, x1, y0, y1, a, b, gris)
        for yy in (y0 - .06, y1):
            o.boite(x0 + 1, x1 - 1, yy, yy + .06, b - 2.2, b - 1.1, hublot)
        o.boite(x1, x1 + .06, y0 + .6, y1 - .6, b - 2.2, b - 1.1, hublot)
        o.boite(x0 - .4, x1 + .4, y0 - .4, y1 + .4, b - .3, b, gris)
    o.anneau(163, -25.5, 0, 1.7, 52, 62, 0, 2 * pi, gris, ro1=1.0, seg=12)
    o.anneau(163, -25.5, 0, .7, 62, 71, 0, 2 * pi, gris, ro1=.35, seg=10)
    o.anneau(163, -25.5, 0, .18, 71, 75, 0, 2 * pi, blanc, seg=8)
    for zz, w in ((56, 4), (60, 5.5), (65, 3)):
        o.boite(162.6, 163.4, -25.5 - w, -25.5 + w, zz, zz + .5, gris)
    o.boite(160.5, 161.3, -29.5, -21.5, 57, 59.6, gris)
    for x, zz, r in ((177, 46.5, 2.6), (150.5, 41, 2.0)):
        for i in range(6):
            t0, t1 = -pi / 2 + pi * i / 6, -pi / 2 + pi * (i + 1) / 6
            o.anneau(x, -25.5, 0, r * math.cos(t0) + 1e-3, zz + r + r * math.sin(t0), zz + r + r * math.sin(t1), 0, 2 * pi, blanc,
                     ro1=r * math.cos(t1) + 1e-3, seg=16)
    # pavillon à la poupe
    o.boite(1, 1.2, -.1, .1, PONT, PONT + 9, blanc)
    for k, m in enumerate((B.MARINE, B.IVOIRE, B.ROUGE)):
        o.boite(-.9 - 1.9 * k, .95 - 1.9 * k, -.05, .05, PONT + 5.2, PONT + 8.9, m)
    # hublots éclairés
    for k in range(26):
        x = 14 + 7 * k
        for s in (1, -1):
            y = s * (_coque(x, 256, 17.5, .85) + .1)
            o.boite(x, x + 1.1, min(y, y - s * .4), max(y, y - s * .4), 19.2, 20.1, hublot)
    return o.fin()


def _sol(B):
    chaussee = B.matiere("chaussee", (.10, .105, .12), .8)
    trottoir = B.matiere("trottoir", (.33, .30, .26), .85)
    terre = B.matiere("sous_sol", (.13, .10, .08), .95)
    faience = B.matiere("faience", (.62, .60, .55), .3)
    blanc = B.mats["marquage"]
    lum = B.matiere("neon", (1, .82, .58), lueur=9)
    voute = [(-7.2, -10), (-7.2, -6.6)] + [(-7.2 * math.cos(pi * i / 18), -6.6 + 3.5 * math.sin(pi * i / 18)) for i in range(1, 18)] \
        + [(7.2, -6.6), (7.2, -10)]
    res = []
    for nom, x0, x1 in (("sol1", -300, XC), ("sol2", XC, 640)):
        o = B.mailles(nom)
        o.boite(x0, x1, -150, 150, -30.2, -30, B.SOCLE)
        for y0, y1, m, z in ((-150, -35, trottoir, 0), (-35, -15, trottoir, .12), (-15, 15, chaussee, 0), (15, 35, trottoir, .12), (35, 150, trottoir, 0)):
            o.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], None, m)
        for y in (-150, 150):
            f = [(x0, y, -30), (x1, y, -30), (x1, y, 0), (x0, y, 0)]
            o.face(f if y < 0 else f[::-1], None, terre)
        for x in range(int(x0) + 4, int(min(x1, 290)) - 4, 12):
            for y in (-7.5, 0, 7.5):
                o.boite(x, x + 5, y - .12, y + .12, .01, .03, blanc)
        if nom == "sol1":            # tranche rouge du sous-sol, percée par la station
            for a, b in ((-150, -7.2), (7.2, 150)):
                o.face([(x1, a, -30), (x1, b, -30), (x1, b, .12), (x1, a, .12)], None, B.ROUGE)
            for (ya, za), (yb, zb) in zip(voute[1:-1], voute[2:-1]):
                o.face([(x1, ya, za), (x1, yb, zb), (x1, yb, .05), (x1, ya, .05)], None, B.ROUGE)
            o.face([(x1, -7.2, -30), (x1, 7.2, -30), (x1, 7.2, -10), (x1, -7.2, -10)], None, B.ROUGE)
        res.append(o.fin())
    o = B.mailles("station")
    x0, x1 = XC - 75, XC
    for (ya, za), (yb, zb) in zip(voute, voute[1:]):
        o.face([(x0, yb, zb), (x1, yb, zb), (x1, ya, za), (x0, ya, za)], None, faience)
    o.boite(x0, x1, -7.2, 7.2, -10.05, -9.95, terre)
    o.boite(x0 - .2, x0, -7.2, 7.2, -10, -3, B.NOIR)
    for s in (-1, 1):
        a, b = sorted((s * 3.1, s * 7.2))
        o.boite(x0, x1, a, b, -10, -8.85, B.QUAI, B.DALLE)
        a, b = sorted((s * 3.1, s * 3.4))
        o.boite(x0, x1, a, b, -8.85, -8.82, blanc)
        for y in (.75, 2.15):
            o.boite(x0, x1, s * y - .05, s * y + .05, -9.95, -9.8, B.ACIER)
        for k in range(7):
            a, b = sorted((s * 4.3, s * 4.55))
            o.boite(x1 - 9 - 10 * k, x1 - 4 - 10 * k, a, b, -4.4, -4.25, lum)
            a, b = sorted((s * 6.3, s * 6.9))
            o.boite(x1 - 12.5 - 10 * k, x1 - 9.5 - 10 * k, a, b, -8.85, -8.35, B.BOIS)
    B.obj["station"] = [o.fin()]
    # rame schématique, sans marque : avant vers +x
    ivoire, vert = B.matiere("rame", (.60, .62, .58), .35), B.matiere("rame_bas", (.03, .17, .14), .4)
    o = B.mailles("rame")
    for k in range(3):
        a, b = -15.4 * (k + 1) + .4, -15.4 * k
        o.boite(a, b, .25, 2.65, -9.4, -8.3, vert)
        o.boite(a, b, .25, 2.65, -8.3, -6.6, ivoire)
        o.boite(a, b, .45, 2.45, -6.6, -6.35, ivoire)
        for j in range(5):
            for y in (2.65, .21):
                o.boite(a + .9 + 2.9 * j, a + 2.9 + 2.9 * j, y, y + .04, -8.1, -7.0, lum)
    o.boite(0, .05, .5, 2.4, -8.05, -6.9, B.NOIR)
    for y in (.65, 2.0):
        o.boite(0, .08, y, y + .3, -8.9, -8.65, lum)
    B.obj["rame"] = o.fin()
    return res


def construire(B):
    random.seed(1994)
    B.obj["navire"] = _navire(B)
    B.obj["sol1"], B.obj["sol2"] = _sol(B)
    modele = P.avion_de_chasse(B)
    modele.hide_render = True
    B.obj["avion"] = P.copie(B, modele, (0, 0, 0))
    B.obj["parc"] = [(P.copie(B, modele, (0, 0, 0), r), x, y) for x, y, r in
                     [(52 + 13 * k, 23.5 + .4 * k, 0) for k in range(6)] + [(82 + 12.5 * k, -24.5, pi / 2) for k in range(5)]
                     + [(196, -20, .5), (30, -13, pi / 2)]]
    # avenue bordée d'immeubles : même maillage recopié
    im = P.immeuble(B)
    im.hide_render = True
    for k in ("imm1", "imm2", "arbres1", "arbres2"):
        B.obj[k] = []
    for i in range(23):
        x = -264 + 24 * i + 12
        c = B.obj["imm1" if x < XC else "imm2"]
        c += [P.copie(B, im, (x, 35, 0)), P.copie(B, im, (x, -35, 0), pi)]
        for k in range(1, 4):        # la ville derrière
            for s in (1, -1):
                c.append(P.copie(B, im, (x, s * (35 + 25 * k), 0), 0 if s > 0 else pi, random.uniform(.84, .97)))
    ar = P.arbre(B)
    ar.hide_render = True
    for i in range(44):
        x = -258 + 12 * i
        for y in (20.5, 29, -20.5, -29):
            B.obj["arbres1" if x < XC else "arbres2"].append(P.copie(B, ar, (x, y, 0), random.uniform(0, 6), random.uniform(.8, 1.05)))
    # place de l'Étoile : couronne d'immeubles ouverte sur l'avenue
    B.obj["arc"], B.obj["etoile_sud"] = [P.arc_de_triomphe(B, XA)], []
    for i in range(30):
        a = 2 * pi * i / 30
        if abs(math.cos(a)) > .955 or i % 5 == 2:
            continue
        B.obj["etoile_sud" if math.sin(a) < 0 else "arc"].append(P.copie(B, im, (XA + 122 * math.cos(a), 122 * math.sin(a), 0), a - pi / 2))
    o = B.mailles("reverberes")
    globe = B.matiere("globe", (1, .62, .28), lueur=14)
    for i in range(22):
        for s in (-1, 1):
            x = -252 + 24 * i
            o.anneau(x, s * 16.2, 0, .1, 0, 6, 0, 2 * pi, B.NOIR, seg=8)
            o.anneau(x, s * 16.2, 0, .35, 6, 6.8, 0, 2 * pi, globe, ro1=.2, seg=8)
    B.obj["reverberes"] = [o.fin()]
    fo = P.foule(B, 26, 14)
    fo.hide_render = True
    B.obj["foule"] = [P.copie(B, fo, (-250 + 15 * i, s * 25, .12), random.uniform(0, 6)) for i in range(19) for s in (-1, 1)]
    B.obj["curieux"] = [P.copie(B, fo, (XA + dx, y, 0), random.uniform(0, 6)) for dx, y in
                        ((-22, 30), (-24, -32), (24, 30), (26, -30), (40, 42), (42, -40), (-44, 24), (-46, -26), (60, 28), (62, -29))]
    B.obj["bi"], B.obj["helice"] = P.biplan(B)
    B.obj["toi"] = B.pion(0, 0, 0, B.ROUGE)
    B.obj["pilote"] = B.pion(0, 0, 0, B.ROUGE, 1.35)
    B.obj["voisins"] = [B.pion(0, 0, 0, m) for m in (B.IVOIRE, B.NOIR)]
    o = B.mailles("flamme")
    fl = B.matiere("postcombustion", (.35, .5, 1), lueur=22)
    for s in (-1, 1):
        o.tube([(-10.8, .05), (-9, .5), (-7.2, .8)], .38, m=fl, y=s * .5, z=1.75, seg=12)
    B.obj["flamme"] = o.fin()
    mesure = B.matiere("mesure", (.9, .02, .03), lueur=1.6)
    for nom, d in (("cote70", 35), ("cote64", 32.18)):
        o = B.mailles(nom)
        o.boite(-.6, .6, -d, d, 0, .5, mesure)
        for s in (-1, 1):
            o.boite(-4, 4, s * d - .5, s * d + .5, 0, .5, mesure)
        B.obj[nom] = o.fin()
    for k in LAMPES:
        B.obj[k] = B.lampe((0, 0, 0), 0, (1, .66, .36), .8)
    B.obj["socle"] = [B.socle(-300, 640, -150, 150, -30.2)]


def _pose(ob, x, y, z, rot=(0, 0, 0)):
    ob.location, ob.rotation_euler, ob.hide_render = (x, y, z), rot, False


def _lampe(B, nom, pos, e):
    B.obj[nom].location, B.obj[nom].data.energy = pos, e


def _navire_en(B, dx, oui=True):
    B.obj["navire"].location.x = dx
    B.obj["navire"].hide_render = not oui
    for a, x, y in B.obj["parc"]:
        a.location = (dx + x, y, PONT + .05)
        a.hide_render = not oui


def etat(B, plan, u):
    ob = B.obj
    coupe = plan == 3
    for k in ("imm2", "arbres2", "arc", "reverberes"):
        B.montrer(ob[k], not coupe)
    B.montrer(ob["etoile_sud"], plan not in (3, 4))
    B.montrer(ob["sol2"], not coupe)
    B.montrer(ob["station"] + [ob["rame"]], coupe)
    B.montrer(ob["foule"], plan in (0, 1, 8))
    B.montrer(ob["curieux"], plan in (6, 7))
    B.montrer([ob["toi"], ob["pilote"], ob["avion"], ob["flamme"], ob["bi"], ob["helice"], ob["cote70"], ob["cote64"]] + ob["voisins"], False)
    for k in LAMPES:
        ob[k].data.energy = 0
    B.soleil.data.color = NUIT
    e = []
    k = lisse(u)
    toit_y = 36.9
    if plan in (0, 8):                 # sur ton toit, l'étrave passe ; à la fin elle recule : la vidéo reboucle
        px = 150
        q = k if plan == 0 else 1 - k
        _navire_en(B, px - L + (entre(-34, 26, u) if plan == 0 else entre(26, -34, u)))
        _pose(ob["toi"], px, toit_y, TOIT)
        _lampe(B, "lampe_toi", (px + 4, 34.5, TOIT + 4), 260)
        B.soleil_vers((48, 0, 60), 2.8)
        B.camera((px + entre(6.5, 14, q), entre(38.6, 39.5, q), TOIT + entre(2.9, 7, q)), (px - entre(12, 22, q), entre(29.5, 22.5, q), TOIT + entre(-1.2, -4, q)),
                 entre(30, 28, q), flou=.35)
    elif plan == 1:                    # vu du ciel : 64 dans 70
        dx = entre(-40, -25, u)
        _navire_en(B, dx)
        xm = dx + entre(165, 180, k)
        B.soleil_vers((38, 0, -50), 3.2)
        q = part(u, .55, 1)
        yc = entre(0, 27, q)
        B.camera((entre(xm - 70, dx + 150, q), yc, entre(entre(330, 290, k), 92, q)), (entre(xm, dx + 172, q), yc, 20), 40, flou=.3)
        _pose(ob["toi"], dx + 178, toit_y, TOIT)
        for nom, x, debut in (("cote70", 274, .06), ("cote64", 193, .34)):
            v = part(u, debut, debut + .16)
            _pose(ob[nom], dx + x, 0, PONT + 3)
            ob[nom].scale = (1, max(.01, v), 1)
            ob[nom].hide_render = v < .02 or u > .74
        if .12 < u < .56:
            e.append(("70 M", (dx + 274, 20, PONT + 3), "h"))
        if .42 < u < .62:
            e.append(("64 M", (dx + 193, 12, PONT + 3), "b"))
        if u > .84:
            e.append(("ÇA RENTRE", (dx + 172, 33.6, PONT), "b"))
    elif plan == 2:                    # à un pas des ailes
        dx = -20
        _navire_en(B, dx)
        px = dx + 91.5
        _pose(ob["toi"], px + 1, entre(38.6, 36.6, part(u, 0, .6)), TOIT, (entre(0, .16, part(u, .45, .8)), 0, 0))
        _lampe(B, "lampe_toi", (px + 3, 34, TOIT + 4.5), 420)
        B.soleil_vers((50, 0, 30), 2.6)
        B.camera((px + entre(12, 7, k), entre(45, 46, k), TOIT + entre(5, 6.6, k)), (px - 1, entre(32, 30, k), TOIT + entre(-2.4, -1.6, k)), entre(28, 27, k), flou=.35)
    elif plan == 3:                    # le métro, juste sous la quille
        tremble = abs(.05 * math.sin(u * 90) * part(u, .35, .6))
        _navire_en(B, XC - 3 - 238)
        _pose(ob["toi"], XC - 5, 4.6, -8.85 + tremble)
        for i, v in enumerate(ob["voisins"]):
            _pose(v, XC - 9 - 5 * i, 5.4 - .9 * i, -8.85 + tremble * .8)
        ob["rame"].location = (XC - entre(70, 12, part(u, 0, .75)), 0, 0)
        _lampe(B, "lampe_quai", (XC - 6, 0, -4.6), 420)
        q = part(u, .25, .95)
        B.soleil_vers((52, 0, 60), 3.0)
        B.camera((XC + entre(17, 84, q), entre(3, 16, q), entre(-6.8, 7, q)), (XC - 4, entre(2.8, 0, q), entre(-7.8, 2.6, q)), entre(38, 34, q), flou=.35)
        if .30 < u < .62:
            e.append(("42 000 TONNES", (XC - 4, 5, 5.5), "d"))
        elif u > .70:
            e.append(("LE MÉTRO", (XC, 6.4, -5), "d"))
    elif plan == 4:                    # 75 contre 50
        dx = XA - 14 - L + entre(-26, 0, part(u, 0, .45))
        _navire_en(B, dx)
        _pose(ob["toi"], dx + L - 3.5, 0, PONT)
        _lampe(B, "lampe_toi", (dx + L - 6, -3, PONT + 4), 400)
        _lampe(B, "lampe_arc", (XA - 26, -34, 14), 9000)
        q = part(u, .22, .85)
        B.soleil_vers((55, 0, -25), 3.4)
        B.camera((entre(dx + L - 21, XA - 45, q), entre(-9, -345, q), entre(PONT + 6, 62, q)), (entre(XA - 8, XA - 56, q), entre(2, 0, q), entre(PONT + 6, 31, q)),
                 entre(28, 41, q), flou=.3)
        if u > .55:
            e.append(("75 M", (dx + 163, -25.5, 75), "h"))
            e.append(("50 M", (XA, -22, 49.5), "h"))
    elif plan == 5:                    # catapultage
        dx = XA - 95 - L
        _navire_en(B, dx)
        q = max(0, (u - .30) / .70) ** 2.1
        x, y = dx + entre(196, 268, q), entre(-4, -1.2, q)
        _pose(ob["avion"], x, y, PONT + .05)
        _pose(ob["pilote"], x + 2.9, y, PONT + 2.3)
        if u > .16:
            _pose(ob["flamme"], x, y, PONT + .05)
        _lampe(B, "lampe_toi", (x - 11, y - 3, PONT + 2.5), 700 * part(u, .12, .3))
        _lampe(B, "lampe_arc", (XA - 26, -10, 12), 9000)
        B.soleil_vers((50, 0, -40), 2.6)
        B.camera((x + entre(10, -25, k), y - entre(16, 9, k), PONT + entre(4.5, 7.5, u)), (x + entre(.5, 14, k), y + 1, PONT + entre(1.2, 2.5, u)), entre(28, 32, u), flou=.3)
    elif plan == 6:                    # moins de deux mètres de chaque côté : ralenti sous l'arche
        _navire_en(B, XA - 95 - L)
        x = XA + (entre(-60, -6, u / .45) if u < .45 else entre(-6, 13, (u - .45) / .33) if u < .78 else entre(13, 34, ((u - .78) / .22) ** 1.3))
        z = entre(23, 13, part(u, 0, .42)) + entre(0, 5, part(u, .8, 1)) - 1.7
        _pose(ob["avion"], x, 0, z, (.05 * math.sin(u * 9), entre(.10, -.02, part(u, .2, .5)), 0))
        _pose(ob["pilote"], x + 2.9, 0, z + 2.25)
        _pose(ob["flamme"], x, 0, z)
        _lampe(B, "lampe_arc", (XA + 24, 0, 5), 7000)
        _lampe(B, "lampe_toi", (x + 13, 4, z + 7), 5000)
        B.soleil_vers((50, 0, 70), 3.2)
        B.camera((XA + entre(58, 62, k), entre(-7, 9, k), entre(5, 8, k)), (XA, 0, entre(15.5, 13, k)), entre(42, 44, k), flou=.25)
        if .42 < u < .8:
            e.append(("MOINS DE 2 M", (XA + 11, 6.4, z + 1.8), "h"))
    elif plan == 7:                    # 7 août 1919 : pas de navire, la lumière du jour
        _navire_en(B, 0, False)
        B.soleil.data.color = JOUR
        B.soleil_vers((58, 0, 62), 4.6)
        _lampe(B, "lampe_toi", (XA + entre(-14, 40, u), -5, 17), 1500)
        x = XA + entre(-24, 34, u)
        z = entre(15, 9.5, part(u, 0, .45)) + entre(0, 5, part(u, .7, 1))
        _pose(ob["bi"], x, 0, z, (.10 * math.sin(u * 7), 0, 0))
        _pose(ob["helice"], x + 1.4, 0, z, (u * 95, 0, 0))
        _pose(ob["pilote"], x - 1.5, 0, z + .15)
        B.camera((XA + entre(34, 58, k), entre(4, -13, k), entre(9, 13, k)), (entre(XA - 10, x, .2 + .7 * k), 0, z + entre(0, -1.5, k)), entre(38, 40, k), flou=.3)
        if .18 < u < .62:
            e.append(("7 AOÛT 1919", (x, 0, z + 1.4), "h"))
    return e
