"""L'appartement secret de Gustave Eiffel, en haut de la tour (285 m) : pourquoi personne n'y a dormi, et comment le sommet a sauvé la tour."""
import math
import random

from ..base import entre, lisse, part, pi
from .. import decor_eiffel as T
from .. import decor_paris as P

EPISODE = {
    "titre": "Tour Eiffel : l'appartement secret, tout en haut",
    "accroche": [("L'APPARTEMENT SECRET", 1), ("DE LA TOUR EIFFEL", 0)],
    "phrases": [
        {"voix": "En haut de la tour Eiffel, une porte cache… un appartement !", "plan": 0, "rouge": ["porte", "appartement"]},
        {"voix": "Celui de Gustave Eiffel, à 285 mètres.", "plan": 1, "rouge": ["285", "mètres"]},
        {"voix": "Un salon, un piano… et Edison en invité.", "plan": 2, "rouge": ["piano", "edison"]},
        {"voix": "On aurait offert une fortune à Eiffel pour y dormir. Refusé !", "plan": 3, "rouge": ["fortune", "refusé"]},
        {"voix": "Le plus fou ? Il n'y a pas de chambre !", "plan": 4, "rouge": ["pas", "chambre"]},
        {"voix": "Mais la tour peut être démolie au bout de 20 ans !", "plan": 5, "rouge": ["démolie", "20", "ans"]},
        {"voix": "Alors Eiffel propose de payer une antenne radio.", "plan": 6, "rouge": ["antenne", "radio"]},
        {"voix": "En 1908, elle porte jusqu'à 6 000 kilomètres. La tour est sauvée !", "plan": 7, "rouge": ["6", "000", "sauvée"]},
        {"voix": "Son bureau, reconstitué, est toujours là-haut.", "plan": 8, "rouge": ["toujours"]},
        {"voix": "Toi, tu paierais combien pour y dormir ?", "plan": 9, "rouge": ["combien"]},
    ],
    "description": "Au sommet de la tour Eiffel, à 285 mètres, Gustave Eiffel s'était réservé un appartement d'environ 100 m² : un salon avec piano, "
                   "une cuisine, des toilettes, mais pas de chambre. Il y recevait des savants et des célébrités, dont Thomas Edison, qui lui offrit un phonographe. "
                   "On raconte que de riches Parisiens lui ont proposé des fortunes pour y passer une nuit, et qu'il a toujours refusé. "
                   "La tour, autorisée pour 20 ans, a été sauvée par son utilité scientifique et par la radio : la concession est renouvelée le 1er janvier 1910. "
                   "Aujourd'hui, on peut voir une reconstitution de son bureau, avec des mannequins de cire. Et toi, tu paierais combien pour y dormir ?\n\n"
                   "Animation 3D : les grandes dimensions de la tour sont réelles ; le treillis, le plan de l'appartement, le mobilier, l'antenne et les quartiers sont schématiques. "
                   "La démolition montrée n'a jamais eu lieu.",
    "hashtags": ["#TourEiffel", "#GustaveEiffel", "#Paris", "#HistoireDeFrance", "#3D"],
    "sources": ["Société d'exploitation de la tour Eiffel, « Gustave Eiffel vivait-il à la tour ? » : toureiffel.paris/en/news/130-years/did-gustave-eiffel-live-tower",
                "Ville de Paris, « Dans les coulisses de la tour Eiffel » : paris.fr/pages/dans-les-coulisses-de-la-tour-eiffel-3917",
                "Société d'exploitation de la tour Eiffel, « Pourquoi la tour a-t-elle été conservée ? » : toureiffel.paris/en/news/130-years/how-did-radio-save-tower",
                "Offres refusées par Eiffel : ArchDaily et Atlas Obscura, d'après un récit de 1891"],
    "musique": "enquete.mp3",
}

Z = T.PLATEAU                          # plancher
H = Z + 3.6                            # plafond
X0, X1, YA, YR = -6.0, 6.0, -4.4, 4.6  # murs ; YA = façade tournée vers nous
C1, C2 = -2.9, 3.1                     # cloisons : cuisine | salon | toilettes et escalier
PX, PL = .15, 1.05                     # porte de la façade (gauche, largeur)
JOUR, NUIT = (1, .77, .53), (.55, .68, 1)


def _mur_y(o, x0, x1, y0, y1, m, trous, coupe=None):
    """Mur parallèle à X percé de trous (xa, xb, za, zb), hauteurs au-dessus du plancher."""
    xs = sorted({x0, x1, *[t[0] for t in trous], *[t[1] for t in trous]})
    for a, b in zip(xs, xs[1:]):
        ici = [t for t in trous if t[0] <= a and t[1] >= b]
        z = Z
        for t in ici:
            if t[2] > 0:
                o.boite(a, b, y0, y1, z, Z + t[2], m)
            z = Z + t[3]
        o.boite(a, b, y0, y1, z, H, m)


def _cloison(o, x, m, porte):
    for a, b, z0 in ((YA, porte[0], Z), (porte[0], porte[1], Z + 2.15), (porte[1], YR, Z)):
        o.boite(x - .1, x + .1, a, b, z0, H, m)


def _phono(B):
    o = B.mailles("phonographe")
    o.boite(-.28, .28, -.2, .2, 0, .22, B.BOIS)
    o.tube([(-.2, 1), (.1, 1)], .07, m=B.NOIR, z=.31, seg=14)
    pts = [(.05, .16, .3), (.2, .1, .42), (.38, 0, .58)]
    for (a, r0), (b, r1) in zip([((0, 0, .34), .03), ((.16, -.05, .46), .06), ((.34, -.12, .60), .15)], [((.16, -.05, .46), .06), ((.34, -.12, .60), .15), ((.48, -.18, .70), .34)]):
        n = 14
        for i in range(n):
            t0, t1 = 2 * pi * i / n, 2 * pi * (i + 1) / n
            p = lambda c, r, t: (c[0] - .45 * r * math.sin(t), c[1] + r * math.cos(t), c[2] + .85 * r * math.sin(t))
            f = [p(a, r0, t0), p(a, r0, t1), p(b, r1, t1), p(b, r1, t0)]
            o.face(f, None, B.LAITON)
    return o.fin()


def _meubles(B):
    clair = B.obj["bois_clair"]
    velours, tapis = B.matiere("velours", (.03, .10, .085), .85), B.matiere("tapis", (.30, .035, .04), .95)
    cuivre, email = B.matiere("cuivre", (.70, .27, .11), .3, metal=1), B.matiere("email", (.72, .72, .68), .25)
    flamme = B.matiere("flamme", (1, .55, .16), lueur=13)
    o = B.mailles("meubles")

    def b(x0, x1, y0, y1, z0, z1, m):
        o.boite(x0, x1, y0, y1, Z + z0, Z + z1, m)
    # salon : tapis, canapé, table ronde, piano droit, bureaux, tableaux, lustre
    b(-2.2, 2.4, -3.0, 2.6, .0, .025, tapis)
    b(-2.0, 2.2, -2.8, 2.4, .02, .035, B.LAITON)
    b(-1.9, 2.1, -2.7, 2.3, .03, .045, tapis)
    b(-2.65, -.55, 3.55, 4.4, .15, .5, velours)
    b(-2.65, -.55, 4.2, 4.45, .5, 1.15, velours)
    for x in (-2.75, -.6):
        b(x, x + .2, 3.55, 4.4, .15, .75, velours)
    b(.75, 2.75, 3.75, 4.45, 0, 1.38, B.BOIS)
    b(.7, 2.8, 3.7, 4.5, 1.38, 1.45, clair)
    b(.8, 2.7, 3.3, 3.78, .72, .82, B.BOIS)
    b(.86, 2.64, 3.32, 3.6, .82, .86, B.IVOIRE)
    for i in range(16):
        b(.93 + .108 * i, .97 + .108 * i, 3.42, 3.6, .86, .885, B.NOIR)
    for x in (.84, 2.58):
        b(x, x + .1, 3.32, 3.42, 0, .72, B.BOIS)
        b(x - .02, x + .1, 3.62, 3.7, 1.0, 1.05, B.LAITON)
        o.anneau(x + .04, 3.6, 0, .03, Z + 1.05, Z + 1.25, 0, 2 * pi, B.IVOIRE, seg=8)
        o.anneau(x + .04, 3.6, 0, .03, Z + 1.25, Z + 1.36, 0, 2 * pi, flamme, ro1=.004, seg=8)
    o.anneau(1.75, 2.75, 0, .28, Z + .5, Z + .58, 0, 2 * pi, velours, seg=18)
    o.anneau(1.75, 2.75, 0, .06, Z, Z + .5, 0, 2 * pi, B.BOIS, seg=8)
    o.anneau(-.9, .4, 0, .75, Z + .74, Z + .8, 0, 2 * pi, clair, seg=32)
    o.anneau(-.9, .4, 0, .08, Z, Z + .74, 0, 2 * pi, B.BOIS, ro1=.06, seg=10)
    o.anneau(-.9, .4, 0, .4, Z, Z + .06, 0, 2 * pi, B.BOIS, ro1=.2, seg=16)
    for x, y in ((-2.0, .9), (.25, .9)):
        b(x - .22, x + .22, y - .22, y + .22, .44, .5, velours)
        b(x - .22, x + .22, y + .17, y + .22, .5, 1.05, clair)
        for i in (-1, 1):
            for j in (-1, 1):
                b(x + i * .19 - .02, x + i * .19 + .02, y + j * .19 - .02, y + j * .19 + .02, 0, .44, clair)
    for x, z, w, h in ((-2.0, 1.55, .5, .7), (-.98, 1.65, .38, .55), (2.05, 1.8, .55, .75)):
        b(x - w / 2 - .06, x + w / 2 + .06, 4.42, 4.5, z - .06, z + h + .06, B.LAITON)
        b(x - w / 2, x + w / 2, 4.40, 4.43, z, z + h, B.MARINE)
        b(x - w / 4, x + w / 4, 4.38, 4.41, z + .08, z + h * .7, B.IVOIRE)
    o.anneau(0, .4, 0, .02, Z + 2.75, H, 0, 2 * pi, B.LAITON, seg=6)
    o.anneau(0, .4, .42, .47, Z + 2.68, Z + 2.74, 0, 2 * pi, B.LAITON, seg=30)
    for i in range(8):
        a = 2 * pi * i / 8
        x, y = .45 * math.cos(a), .4 + .45 * math.sin(a)
        T.poutre(o, (0, .4, Z + 2.95), (x, y, Z + 2.72), .012, B.LAITON)
        o.anneau(x, y, 0, .03, Z + 2.74, Z + 2.88, 0, 2 * pi, B.IVOIRE, seg=8)
        o.anneau(x, y, 0, .035, Z + 2.88, Z + 3.0, 0, 2 * pi, flamme, ro1=.004, seg=8)
    # cuisine : fourneau, évier, casseroles de cuivre, table
    b(-5.8, -4.3, 3.7, 4.5, 0, .9, B.NOIR)
    b(-5.85, -4.25, 3.65, 4.5, .9, .95, B.ACIER)
    b(-5.4, -4.7, 3.67, 3.71, .3, .7, flamme)
    b(-5.2, -4.9, 4.1, 4.4, .95, 3.6, B.NOIR)
    o.anneau(-4.6, 4.0, 0, .17, Z + .95, Z + 1.2, 0, 2 * pi, cuivre, seg=18)
    o.anneau(-5.5, 4.0, 0, .14, Z + .95, Z + 1.12, 0, 2 * pi, cuivre, seg=18)
    b(-4.1, -3.1, 3.8, 4.5, 0, .85, email)
    b(-3.95, -3.25, 3.9, 4.4, .84, .87, B.NOIR)
    b(-4.7, -3.1, 4.4, 4.46, 2.02, 2.08, B.BOIS)
    for i in range(5):
        o.tube([(-.03, 1), (.03, 1)], 0, m=cuivre) if False else None
        x, r = -4.55 + .33 * i, .15 - .015 * i
        for k in range(14):
            a0, a1 = 2 * pi * k / 14, 2 * pi * (k + 1) / 14
            o.face([(x, 4.36, Z + 1.75), (x + r * math.cos(a0), 4.36, Z + 1.75 + r * math.sin(a0)), (x + r * math.cos(a1), 4.36, Z + 1.75 + r * math.sin(a1))], None, cuivre)
        b(x - .015, x + .015, 4.37, 4.4, 1.85, 2.05, cuivre)
    b(-5.1, -3.8, .2, 1.1, .74, .8, clair)
    for x in (-5.05, -3.92):
        for y in (.25, .98):
            b(x, x + .07, y, y + .07, 0, .74, clair)
    o.anneau(-4.5, .65, 0, .2, Z + .8, Z + .9, 0, 2 * pi, email, ro1=.26, seg=18)
    for dx, dy in ((-.08, 0), (.08, .05), (0, -.09)):
        o.anneau(-4.5 + dx, .65 + dy, 0, .075, Z + .86, Z + 1.0, 0, 2 * pi, B.ROUGE, ro1=.05, seg=10)
    # toilettes : lavabo, cuvette, et l'escalier tournant du palier
    b(3.2, 5.9, 1.25, 1.35, 0, 3.6, B.obj["papier2"])
    b(4.0, 4.7, 1.24, 1.36, 0, 2.05, B.BOIS)
    o.anneau(3.8, 3.7, 0, .22, Z, Z + .42, 0, 2 * pi, email, ro1=.27, seg=20)
    o.anneau(3.8, 3.7, .12, .3, Z + .42, Z + .48, 0, 2 * pi, B.BOIS, seg=20)
    b(3.5, 4.1, 4.15, 4.45, 1.7, 2.15, email)
    b(5.0, 5.8, 3.95, 4.45, .78, .9, email)
    b(5.3, 5.5, 4.1, 4.4, 0, .78, email)
    b(5.05, 5.75, 4.4, 4.45, 1.25, 2.0, B.LAITON)
    b(5.1, 5.7, 4.38, 4.41, 1.3, 1.95, B.ACIER)
    o.anneau(4.6, -1.6, 0, .07, Z, H, 0, 2 * pi, B.LAITON, seg=10)
    for i in range(15):
        a = 2 * pi * i / 13 + .4
        o.anneau(4.6, -1.6, .06, 1.2, Z + .24 * i, Z + .24 * i + .05, a, a + .46, B.obj["fonce"], seg=30)
    return o.fin()


def _ville(B):
    """Quartiers schématiques vus d'en haut, Champ-de-Mars et Seine."""
    mur, toit = B.matiere("ville_mur", (.44, .38, .30), .9), B.matiere("ville_toit", (.13, .15, .19), .7)
    lum = B.matiere("ville_lum", (1, .56, .2), lueur=3.2)
    herbe, allee = B.matiere("herbe", (.05, .11, .04), .95), B.matiere("allee", (.36, .31, .24), .95)
    rue = B.matiere("rue", (.12, .115, .12), .9)
    o = B.mailles("sol")
    o.boite(-900, 900, -1100, 235, -3, 0, B.QUAI, rue)
    o.boite(-900, 900, 385, 1000, -3, 0, B.QUAI, rue)
    o.boite(-900, 900, 235, 385, -9, -7, B.QUAI, B.EAU)
    o.boite(-16, 16, 230, 390, -2, .5, B.PIERRE)
    for y in (262, 310, 358):
        o.boite(-16, 16, y - 4, y + 4, -8, -2, B.PIERRE)
    o.boite(-118, 118, -780, 190, 0, .15, allee)
    for y0, y1 in ((-770, -560), (-540, -330), (-310, -100)):
        o.boite(-34, 34, y0, y1, .15, .4, herbe)
        for s in (-1, 1):
            a, b = sorted((s * 48, s * 108))
            o.boite(a, b, y0, y1, .15, .4, herbe)
    res = [o.fin(), B.socle(-900, 900, -1100, 1000, -9)]
    modeles = []
    for g in range(4):
        rnd = random.Random(g)
        o = B.mailles("bloc")
        w, d, h = 33, 23, 19
        for x0, x1, y0, y1 in ((-w, w, -d, -d + 12), (-w, w, d - 12, d), (-w, -w + 12, -d + 12, d - 12), (w - 12, w, -d + 12, d - 12)):
            hh = h + rnd.uniform(-2, 3)
            o.boite(x0, x1, y0, y1, 0, hh, mur)
            i = 2.2
            o.face([(x0, y0, hh), (x1, y0, hh), (x1 - i, y0 + i, hh + 4), (x0 + i, y0 + i, hh + 4)], None, toit)
            o.face([(x1, y1, hh), (x0, y1, hh), (x0 + i, y1 - i, hh + 4), (x1 - i, y1 - i, hh + 4)], None, toit)
            o.face([(x0, y1, hh), (x0, y0, hh), (x0 + i, y0 + i, hh + 4), (x0 + i, y1 - i, hh + 4)], None, toit)
            o.face([(x1, y0, hh), (x1, y1, hh), (x1 - i, y1 - i, hh + 4), (x1 - i, y0 + i, hh + 4)], None, toit)
            o.face([(x0 + i, y0 + i, hh + 4), (x1 - i, y0 + i, hh + 4), (x1 - i, y1 - i, hh + 4), (x0 + i, y1 - i, hh + 4)], None, toit)
            for _ in range(3):
                x, y = rnd.uniform(x0 + 3, x1 - 3), rnd.uniform(y0 + 3, y1 - 3)
                o.boite(x - .8, x + .8, y - .5, y + .5, hh + 4, hh + 6.5, mur)
        for z in range(3, 18, 4):
            for x in range(-30, 31, 5):
                for s in (-1, 1):
                    if rnd.random() < .3:
                        o.boite(x - .8, x + .8, s * d - .1, s * d + .1, z, z + 2, lum)
            for y in range(-20, 21, 5):
                for s in (-1, 1):
                    if rnd.random() < .3:
                        o.boite(s * w - .1, s * w + .1, y - .8, y + .8, z, z + 2, lum)
        m = o.fin()
        m.hide_render = True
        modeles.append(m)
    for i in range(-11, 12):
        for j in range(-19, 18):
            x, y = 78 * i, 57 * j
            if (abs(x) < 155 and -810 < y < 225) or 200 < y < 420:
                continue
            res.append(P.copie(B, random.choice(modeles), (x, y, 0), random.choice((0, pi)), 1))
    ar = P.arbre(B, 12)
    ar.hide_render = True
    for y in range(-775, -90, 13):
        for x in (-41, 41, -112, 112):
            res.append(P.copie(B, ar, (x, y, .3), random.uniform(0, 6), random.uniform(.8, 1.1)))
    return res


def construire(B):
    random.seed(1889)
    B.cam.data.clip_end = 9000
    B.obj["bois_clair"] = B.matiere("bois_clair", (.50, .27, .11), .7)
    B.obj["fonce"] = B.matiere("fonte_escalier", (.10, .07, .05), .5)
    papier = B.obj["papier"] = B.matiere("papier", (.36, .40, .31), .9)
    B.obj["papier2"] = B.matiere("papier2", (.55, .52, .45), .9)
    lambris = B.matiere("lambris", (.22, .11, .05), .6)
    exterieur = B.matiere("tole_cabine", (.33, .19, .105), .55)
    parquet = B.matiere("parquet", (.26, .13, .055), .5, (1.4, .16))
    nuit = B.matiere("vitre_nuit", (.03, .06, .16), .2, lueur=.5)
    chaud = B.obj["chaud"] = B.matiere("vitre_chaude", (.95, .33, .07), .3, lueur=1.0)
    B.obj["ville"] = _ville(B)
    B.obj["tranches"] = T.tour(B)
    B.obj["sommet89"], B.obj["sommet26"] = T.sommet(B), T.sommet(B, moderne=True)
    # cabine : fond, côtés, cloisons ; tout ce que tranche la coupe est rouge
    o = B.mailles("cabine")
    o.boite(X0, X1, YA, YR, Z, Z + .02, parquet)
    _mur_y(o, X0, X1, YR, YR + .22, exterieur, [(-.35, .65, 1.0, 2.7)])
    o.boite(-.35, .65, YR + .1, YR + .14, Z + 1.0, Z + 2.7, nuit)
    for a, b, m in ((X0 + .22, C1 - .1, B.obj["papier2"]), (C1 + .1, C2 - .1, papier), (C2 + .1, X1 - .22, B.obj["papier2"])):
        for xa, xb, za, zb in ((a, b, 0, 3.6),) if m is not papier else ((a, -.4, 0, 3.6), (.7, b, 0, 3.6), (-.4, .7, 0, 1.0), (-.4, .7, 2.7, 3.6)):
            o.boite(xa, xb, YR - .06, YR, Z + za, Z + zb, m)
    o.boite(C1 + .1, C2 - .1, YR - .1, YR - .05, Z, Z + .95, lambris)
    for x in (-.42, .66):
        o.boite(x, x + .08, YR - .12, YR, Z + .95, Z + 2.75, lambris)
    o.boite(-.42, .74, YR - .14, YR, Z + 2.7, Z + 2.8, lambris)
    for x0, x1, m in ((X0, X0 + .2, exterieur), (X1 - .2, X1, exterieur)):
        o.boite(x0, x1, YA, YR, Z, H, m)
    _cloison(o, C1, papier, (-2.3, -1.2))
    _cloison(o, C2, papier, (-.6, .5))
    e = .03
    for x0, x1 in ((X0, X0 + .2), (X1 - .2, X1), (C1 - .1, C1 + .1), (C2 - .1, C2 + .1)):
        o.boite(x0, x1, YA - e, YA, Z, H, B.ROUGE)
        if x0 in (C1 - .1, C2 - .1):
            p = (-2.3, -1.2) if x0 == C1 - .1 else (-.6, .5)
            o.boite(x0, x1, YA, YR, H, H + e, B.ROUGE)
        else:
            o.boite(x0, x1, YA, YR + .2, H, H + e, B.ROUGE)
    o.boite(X0, X1, YR, YR + .22, H, H + e, B.ROUGE)
    B.obj["cabine"] = [o.fin(), _meubles(B)]
    o = B.mailles("toit")
    o.boite(X0 - .4, X1 + .4, YA - .02, YR + .6, H, H + .28, exterieur)
    o.boite(X0 - .4, X1 + .4, YA - .06, YA - .02, H, H + .28, B.ROUGE)
    B.obj["toit"] = o.fin()
    # façade amovible (s'abaisse comme un rideau), porte sur gonds
    o = B.mailles("facade", (0, YA - .1, Z))
    fen = [(-5.3, -3.6, 1.0, 2.6), (-2.3, -.6, 1.0, 2.6), (PX, PX + PL, 0, 2.2), (1.7, 3.2, 1.0, 2.6), (3.9, 5.4, 1.0, 2.6)]
    _mur_y(o, X0, X1, YA - .2, YA - .04, exterieur, fen)
    for i, (a, b, c, d) in enumerate(fen):
        for x0, x1, z0, z1 in ((a - .1, a, c, d + .1), (b, b + .1, c, d + .1), (a - .1, b + .1, d, d + .1)):
            o.boite(x0, x1, YA - .27, YA - .04, Z + z0, Z + z1, B.obj["fonce"])
        if i != 2:
            o.boite(a, b, YA - .12, YA - .1, Z + c, Z + d, chaud)
            o.boite((a + b) / 2 - .04, (a + b) / 2 + .04, YA - .17, YA - .1, Z + c, Z + d, B.obj["fonce"])
            o.boite(a, b, YA - .17, YA - .1, Z + c + 1.0, Z + c + 1.06, B.obj["fonce"])
    for i in range(41):                 # rivets
        x = X0 + .15 + (X1 - X0 - .3) * i / 40
        for z in (.35, 3.05):
            if not any(a - .12 < x < b + .12 and c - .1 < z < d + .12 for a, b, c, d in fen):
                o.boite(x - .035, x + .035, YA - .235, YA - .2, Z + z - .035, Z + z + .035, B.obj["fonce"])
    B.obj["facade"] = o.fin()
    o = B.mailles("porte", (PX, YA - .2, Z))
    o.boite(PX, PX + PL, YA - .2, YA - .13, Z + .02, Z + 2.18, B.BOIS)
    for z0, z1 in ((.25, .95), (1.15, 2.0)):
        o.boite(PX + .15, PX + PL - .15, YA - .225, YA - .2, Z + z0, Z + z1, B.obj["bois_clair"])
    o.boite(PX + PL - .14, PX + PL - .06, YA - .3, YA - .2, Z + 1.0, Z + 1.08, B.LAITON)
    B.obj["porte"] = o.fin()
    # vitrine d'aujourd'hui
    o = B.mailles("vitrine")
    for x in (-6, -2.9, -1.02, 2.1, 3.1, 5.9):
        o.boite(x, x + .08, YA - .2, YA - .1, Z, H, B.ACIER)
    for z in (0, 1.0, 3.5):
        o.boite(X0, X1, YA - .2, YA - .1, Z + z, Z + z + .07, B.ACIER)
    B.obj["vitrine"] = o.fin()
    # personnages
    B.obj["eiffel"] = B.pion(0, 0, 0, B.ROUGE)
    chapeau = B.mailles("chapeau")
    chapeau.anneau(0, 0, 0, .34, 0, .035, 0, 2 * pi, B.NOIR, seg=24)
    chapeau.anneau(0, 0, 0, .2, .035, .42, 0, 2 * pi, B.NOIR, ro1=.22, seg=24)
    chapeau.anneau(0, 0, 0, .206, .05, .12, 0, 2 * pi, B.ROUGE, seg=24)
    B.obj["chapeau"] = chapeau.fin()
    B.obj["edison"] = B.pion(0, 0, 0, B.IVOIRE)
    B.obj["phono"] = _phono(B)
    B.obj["claire"] = B.pion(0, 0, 0, B.MARINE, 1.6)
    B.obj["riches"] = [B.pion(0, 0, 0, m) for m in (B.NOIR, B.MARINE, B.IVOIRE, B.NOIR, B.MARINE)]
    B.obj["chapeaux"] = [P.copie(B, B.obj["chapeau"], (0, 0, 0)) for _ in range(5)]
    or_ = B.matiere("piece_or", (.95, .62, .16), .3, metal=.8, lueur=.12)
    B.obj["or"] = []
    for i in range(5):
        o = B.mailles("or")
        r = random.Random(i)
        for k in range(11):
            dx, dy = (((0, 0), (.3, .1), (.12, -.27), (-.22, -.2))[k % 4])
            for j in range(r.randint(8, 17)):
                if k < 4:
                    a, b = r.uniform(-.015, .015), r.uniform(-.015, .015)
                    o.anneau(dx + a, dy + b, 0, .13, .05 * j, .05 * j + .042, 0, 2 * pi, or_, seg=16)
        B.obj["or"].append(o.fin())
    B.obj["visiteurs"] = [B.pion(0, 0, 0, m, t) for m, t in ((B.NOIR, 1.7), (B.IVOIRE, 1.6), (B.MARINE, 1.75), (B.NOIR, 1.2))]
    # radio : opérateurs, poste, fils, ondes
    B.obj["radios"] = [B.pion(0, 0, 0, B.MARINE) for _ in range(2)]
    o = B.mailles("poste")
    o.boite(-.7, .7, -.35, .35, .72, .8, B.obj["bois_clair"])
    for x in (-.62, .54):
        o.boite(x, x + .08, -.3, .3, 0, .72, B.obj["bois_clair"])
    o.boite(-.5, .15, -.2, .25, .8, 1.25, B.BOIS)
    for x in (-.38, .02):
        o.anneau(x, 0, 0, .09, 1.25, 1.62, 0, 2 * pi, or_, seg=14)
        o.anneau(x, 0, 0, .13, 1.62, 1.66, 0, 2 * pi, B.LAITON, seg=14)
    o.anneau(.45, -.05, 0, .1, .8, .92, 0, 2 * pi, B.LAITON, seg=14)
    B.obj["poste"] = o.fin()
    o = B.mailles("anemo", (0, 0, 0))
    for i in range(4):
        a = pi / 2 * i
        c, s = math.cos(a), math.sin(a)
        T.poutre(o, (0, 0, 0), (.62 * c, .62 * s, 0), .022, B.LAITON)
        o.anneau(.66 * c, .66 * s, .1, .16, -.1, .1, 0, 2 * pi, B.LAITON, ro1=.12, seg=12)
    B.obj["anemo"] = o.fin()
    o = B.mailles("mat_anemo")
    o.anneau(0, 0, 0, .05, 0, 2.6, 0, 2 * pi, B.ACIER, seg=10)
    o.anneau(0, 0, 0, .3, 0, .08, 0, 2 * pi, B.ACIER, seg=14)
    B.obj["mat_anemo"] = o.fin()
    fil = B.matiere("fil", (.85, .60, .30), .4, lueur=.7)
    c = P.cable(B, fil, .07)
    c.hide_render = True
    B.obj["fils"] = [P.copie(B, c, (0, 0, 0)) for _ in range(6)]
    onde = B.matiere("onde", (1, .03, .03), lueur=1.6)
    B.obj["ondes"] = []
    for i in range(6):
        o = B.mailles("onde")
        o.anneau(0, 0, .985, 1, 0, .015, 0, 2 * pi, onde, seg=128)
        B.obj["ondes"].append(o.fin())
    B.obj["badauds"] = P.foule(B, 60, 26, 9)
    for k in ("l_salon", "l_cuisine", "l_bain", "l_porte", "l_tour"):
        B.obj[k] = B.lampe((0, 0, 0), 0, (1, .62, .32), .3)


def _pose(ob, x, y, z, rot=(0, 0, 0), k=(1, 1, 1)):
    ob.location, ob.rotation_euler, ob.scale, ob.hide_render = (x, y, z), rot, k, False


def _lampe(B, nom, pos, e):
    B.obj[nom].location, B.obj[nom].data.energy = pos, e


def _eiffel(B, x, y, z=Z, penche=0, salut=0):
    _pose(B.obj["eiffel"], x, y, z, (0, penche, 0))
    _pose(B.obj["chapeau"], x + 1.64 * math.sin(penche) + .3 * salut, y - .1 * salut, z + 1.64 * math.cos(penche) + .28 * salut, (0, penche + .5 * salut, 0))


def _facade(B, f, porte):
    """f = 1 façade entière, 0 disparue ; porte = ouverture en radians."""
    B.montrer(B.obj["facade"], f > .01)
    B.obj["facade"].scale = (1, 1, max(.01, f))
    _pose(B.obj["porte"], PX, YA - .2, Z, (0, 0, -porte), (1, 1, max(.01, f)))
    B.obj["porte"].hide_render = f <= .01


def etat(B, plan, u):
    ob = B.obj
    k = lisse(u)
    B.montrer(ob["ville"] + ob["tranches"] + ob["cabine"] + [ob["toit"], ob["sommet89"]], True)
    for t in ob["tranches"] + [ob["sommet89"]] + ob["cabine"] + [ob["toit"]]:
        t.location, t.rotation_euler = (0, 0, 0), (0, 0, 0)
    ob["facade"].location, ob["facade"].rotation_euler = (0, YA - .1, Z), (0, 0, 0)
    B.montrer([ob[c] for c in ("sommet26", "vitrine", "facade", "porte", "eiffel", "chapeau", "edison", "phono", "claire", "poste", "anemo", "mat_anemo", "badauds")], False)
    B.montrer(ob["riches"] + ob["chapeaux"] + ob["or"] + ob["visiteurs"] + ob["radios"] + ob["fils"] + ob["ondes"], False)
    for c in ("l_salon", "l_cuisine", "l_bain", "l_porte", "l_tour"):
        ob[c].data.energy = 0
    B.soleil.data.color = NUIT          # la nuit : les fenêtres et les lampes font la couleur
    B.soleil_vers((58, 0, -34), 1.9)
    e = []

    def interieur(f=1.0):
        _lampe(B, "l_salon", (0, -.6, Z + 2.9), 210 * f)
        _lampe(B, "l_cuisine", (-4.4, .2, Z + 3.0), 120 * f)
        _lampe(B, "l_bain", (4.6, .4, Z + 3.0), 90 * f)
    if plan in (0, 9):                  # la porte s'ouvre, la façade s'abaisse ; à la fin, l'inverse
        q = u if plan == 0 else 1 - u
        ouvre = part(q, .04, .34)
        f = 1 - part(q, .46, .80)
        _facade(B, f, 1.9 * ouvre)
        entre_ = part(q, .30, .62)
        _eiffel(B, entre(.35, .55, entre_), entre(-6.1, -2.6, entre_), penche=.05 * math.sin(q * 16) * (entre_ < 1))
        interieur()
        _lampe(B, "l_porte", (PX + .5, YA + .7, Z + 1.7), 160 * ouvre)
        _lampe(B, "l_tour", (-2.5, -10.5, Z + 3.5), 620)
        kk = lisse(q)
        B.camera((entre(-7.4, .3, kk), entre(-14.2, -15.2, kk), Z + entre(5.4, 2.9, kk)), (entre(-.5, 0, kk), entre(-5.6, -4, kk), Z + entre(.35, 1.15, kk)), 31, flou=.25)
    elif plan == 1:                     # le balcon, puis le vide
        _facade(B, 1, 1.9)
        _eiffel(B, 6.6, -7.2, salut=part(u, .05, .25) * (1 - part(u, .6, .8)))
        interieur()
        _lampe(B, "l_tour", (9.5, -11, Z + 3), 620)
        q = k
        B.soleil_vers((50, 0, 40), 2.6)
        B.camera((entre(11.5, 46, q), entre(-13.5, -58, q), Z + entre(4.2, 62, q)), (entre(5.5, -4, q), entre(-5, 6, q), Z + entre(-.4, -44, q)), entre(27, 25, q), flou=.3 * (1 - q))
        if u > .42:
            e.append(("285 MÈTRES", (6.6, -7.2, Z + 1.8), "d"))
    elif plan == 2:                     # le salon et l'invité
        _facade(B, 0, 0)
        interieur(1.2)
        ex = entre(-3.9, -.05, part(u, .30, .72))
        _pose(ob["edison"], ex, -1.7, Z, (0, .05 * math.sin(u * 30) * (.30 < u < .72), 0))
        q = part(u, .72, .86)
        _pose(ob["phono"], entre(ex + .5, -.9, q), entre(-1.8, .4, q), Z + entre(.95, .8, q) + .35 * math.sin(pi * q))
        _eiffel(B, entre(1.9, 1.35, part(u, .4, .8)), -1.4, salut=part(u, .6, .75) * (1 - part(u, .86, .97)))
        B.soleil_vers((58, 0, -34), 1.2)
        B.camera((entre(2.6, -.6, k), entre(-9.4, -10.4, k), Z + entre(1.9, 2.0, k)), (entre(1.5, -.05, k), 1, Z + entre(1.35, 1.2, k)), entre(33, 31, k), flou=.3)
        if .06 < u < .36:
            e.append(("LE PIANO", (1.75, 3.6, Z + 1.45), "h"))
        elif u > .52:
            e.append(("EDISON", (ex, -1.7, Z + 1.7), "g"))
    elif plan == 3:                     # la file des offres
        ferme = part(u, .86, .96)
        _facade(B, 1, 1.9 * (1 - ferme))
        interieur()
        for i, (r, c, o) in enumerate(zip(ob["riches"], ob["chapeaux"], ob["or"])):
            av = part(u, .02 + .05 * i, .22 + .05 * i)
            x = -1.25 - 1.25 * i - 1.2 * (1 - av)
            _pose(r, x, -6.3 + .25 * (i % 2), Z)
            _pose(c, x, -6.3 + .25 * (i % 2), Z + 1.64)
            v = part(u, .22 + .08 * i, .40 + .08 * i)
            _pose(o, x + .1, -7.25 + .1 * (i % 2), Z, k=(1, 1, max(.02, 1.6 * v)))
            o.hide_render = v < .02
        non = .32 * math.sin(max(0, u - .55) * 60) * (.55 < u < .86)
        _eiffel(B, .65 + non * .35, entre(-5.7, -3.4, part(u, .76, .9)), penche=non * .5)
        _lampe(B, "l_porte", (PX + .5, YA + .7, Z + 1.7), 160 * (1 - ferme))
        _lampe(B, "l_tour", (-2.6, -10.8, Z + 3.2), 700)
        B.camera((entre(-6.6, .2, k), entre(-12.9, -13.6, k), Z + entre(2.6, 2.8, k)), (entre(-2.2, -.9, k), -5.5, Z + entre(1.2, 1.25, k)), entre(30, 32, k), flou=.3)
        if .3 < u < .8:
            e.append(("UNE FORTUNE", (-1.2, -7.25, Z + .9), "b"))
    elif plan == 4:                     # le toit s'ouvre : on cherche la chambre
        _facade(B, 0, 0)
        B.montrer([ob["toit"], ob["sommet89"]], False)
        interieur(1.35)
        t = part(u, .02, .9)
        x = entre(-4.4, 4.0, t)
        _eiffel(B, x, -1.75 + (1.7 * part(u, .5, .62) if u > .5 else 0), penche=.06 * math.sin(u * 40))
        B.soleil_vers((30, 0, -30), 2.2)
        B.camera((entre(-2.6, 1.4, k), entre(-13.5, -11.5, k), Z + entre(17.5, 20.5, k)), (entre(-.8, .1, k), -.2, Z), 32, flou=.12)
        for a, nom, p, c in ((.06, "CUISINE", (-4.4, 2.2, Z + .9), "h"), (.30, "SALON", (0, 1.5, Z + .5), "b"), (.52, "TOILETTES", (4.7, 4.0, Z + .9), "h")):
            if u > a:
                e.append((nom, p, c))
    elif plan == 5:                     # la menace : la tour en morceaux
        _facade(B, 1, 0)
        fixes = [ob["tranches"][4], ob["sommet89"], ob["toit"], ob["facade"], ob["porte"]] + ob["cabine"]
        blocs = [(fixes, 285, 1), ([ob["tranches"][3]], 190, -1), ([ob["tranches"][2]], 140, 1), ([ob["tranches"][1]], 86, -1)]
        for i, (objs, zc, s) in enumerate(blocs):
            v = max(0, (u - .42 - .11 * i) / .5)
            for o in objs:
                dz = -560 * v * v
                o.location.x += s * 150 * v
                o.location.y += 60 * v
                o.location.z += dz
                if v > 0:               # la chute tourne autour du pied de la tranche
                    o.rotation_euler = (0, s * .75 * v, 0)
                o.hide_render = o.hide_render or zc + dz < 25
        if u > .41:                     # détails trop petits pour être suivis dans la chute
            B.montrer([ob["porte"], ob["facade"], ob["toit"]], False)
        x = entre(-8.7, -8.1, part(u, .4, .8))
        B.soleil.data.color = JOUR
        _eiffel(B, x, -414, .4, penche=-.10 * part(u, .45, .6))
        _lampe(B, "l_tour", (-12, -418.5, 3.6), 420)
        B.soleil_vers((55, 0, -40), 3.8)
        B.camera((-9.9, entre(-420, -421, k), 1.35), (entre(-9.1, -9.0, k), -413, entre(3.1, 3.0, k)), 24, flou=0)
        if .12 < u < .42:
            e.append(("20 ANS SEULEMENT", (0, 0, 200), "d"))
    elif plan == 6:                     # l'antenne
        _facade(B, 1, 1.9)
        interieur()
        _eiffel(B, -1.6, -6.6, penche=.03 * math.sin(u * 14))
        _pose(ob["poste"], -4.1, -6.5, Z)
        for r, x, y in zip(ob["radios"], (-4.6, -3.2), (-5.7, -5.6)):
            _pose(r, x, y, Z)
        _pose(ob["mat_anemo"], 3.4, -7.0, Z)
        _pose(ob["anemo"], 3.4, -7.0, Z + 2.6, (0, 0, u * 34))
        for i, f in enumerate(ob["fils"]):
            v = part(u, .16 + .07 * i, .50 + .07 * i)
            if v > .01:
                a, b = (0, 0, 306.5), (-75 + 30 * i, -430, 1)
                P.tendre(f, a, tuple(entre(p, q, v) for p, q in zip(a, b)))
        _lampe(B, "l_tour", (-3, -11, Z + 3.4), 760)
        B.camera((entre(-6.8, -17, k), entre(-13, -27, k), Z + entre(1.9, 13, k)), (entre(-2.4, 0, k), -4, Z + entre(1.5, 7.5, k)), entre(28, 27, k), flou=.25)
        if u > .55:
            e.append(("L'ANTENNE", (0, 0, 306.5), "d"))
    elif plan == 7:                     # les ondes partent, la tour reste debout
        _facade(B, 1, 0)
        _eiffel(B, -6.6, -7.2)
        for i, f in enumerate(ob["fils"]):
            P.tendre(f, (0, 0, 306.5), (-75 + 30 * i, -430, 1))
        for i, w in enumerate(ob["ondes"]):
            v = (u * 1.7 - .17 * i) % 1.02
            r = 12 + 780 * v
            _pose(w, 0, 0, 306.5, k=(r, r, max(20, 160 * (1 - v))))
            w.hide_render = u * 1.7 - .17 * i < 0
        B.soleil_vers((60, 0, entre(-55, -30, u)), entre(1.8, 4.4, k))
        B.soleil.data.color = entre(NUIT, JOUR, k)
        B.camera((entre(-95, -330, k), entre(-150, -560, k), entre(350, 480, k)), (0, 0, entre(258, 165, k)), entre(30, 32, k), flou=0)
        if .22 < u < .62:
            e.append(("6 000 KILOMÈTRES", (0, 0, 308), "h"))
        elif u > .66:
            e.append(("SAUVÉE", (0, 0, 150), "d"))
    else:                               # aujourd'hui : les mannequins derrière la vitre
        B.montrer(ob["sommet89"], False)
        B.montrer([ob["sommet26"], ob["vitrine"]], True)
        interieur(1.15)
        _eiffel(B, 1.25, -1.5)
        ob["chapeau"].hide_render = True
        _pose(ob["edison"], -.05, -1.7, Z)
        _pose(ob["claire"], -1.75, .1, Z)
        _pose(ob["phono"], -.9, .4, Z + .8)
        for i, (v, x) in enumerate(zip(ob["visiteurs"], (-2.35, -1.4, 2.15, 2.95))):
            _pose(v, x + entre(.5, 0, part(u, 0, .5)) * (1 if i < 2 else -1), -6.3 - .25 * (i % 2), Z, (0, .05 * math.sin(u * 9 + i), 0))
        B.soleil.data.color = NUIT
        B.soleil_vers((55, 0, -40), 1.6)
        _lampe(B, "l_tour", (1, -10.5, Z + 3.2), 170)
        B.camera((entre(-4.2, 1.2, k), entre(-14.2, -13.8, k), Z + entre(2.7, 2.4, k)), (entre(-.6, .1, k), -2, Z + entre(1.3, 1.35, k)), entre(33, 34, k), flou=.3)
        if u > .3:
            e.append(("MANNEQUINS DE CIRE", (-.05, -1.7, Z + 1.7), "h"))
    return e
