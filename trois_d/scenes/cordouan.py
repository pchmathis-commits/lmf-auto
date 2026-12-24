"""Le phare de Cordouan coupé en deux : appartement du roi, chapelle, surélévation, contrepoids, marée basse."""
import math
import random

from ..base import entre, lisse, part, pi

EPISODE = {
    "titre": "On a ouvert un phare… avec une chapelle dedans",
    "accroche": [("ON A OUVERT", 0), ("CE PHARE", 1)],
    "phrases": [
        {"voix": "On a ouvert un phare en pleine mer… et dedans, il y a une chapelle.", "plan": 0, "rouge": ["ouvert", "phare", "chapelle"]},
        {"voix": "C'est Cordouan, à 7 kilomètres au large de Royan : 67 mètres de haut.", "plan": 1, "rouge": ["cordouan", "7", "67"]},
        {"voix": "Au premier étage, l'appartement du roi. Sauf qu'aucun roi n'y est jamais venu.", "plan": 2, "rouge": ["roi", "aucun", "jamais"]},
        {"voix": "Juste au-dessus, la chapelle… où l'on dit encore la messe.", "plan": 3, "rouge": ["chapelle", "messe"]},
        {"voix": "En 1611, le phare s'arrêtait là : 37 mètres.", "plan": 4, "rouge": ["1611", "37"]},
        {"voix": "En 1788, on démolit son sommet… et on le fait grimper.", "plan": 4, "rouge": ["1788", "démolit", "grimper"]},
        {"voix": "Un contrepoids faisait clignoter la lumière. Un gardien le remontait toutes les trois heures.", "plan": 5,
         "rouge": ["contrepoids", "trois", "heures"]},
        {"voix": "Aujourd'hui, c'est le dernier phare habité de France. Et on y débarque à marée basse… à pied, sur le sable.", "plan": 6,
         "rouge": ["dernier", "habité", "pied", "sable"]},
    ],
    "description": "Le phare de Cordouan ouvert en deux en 3D : 67,50 m de haut, 301 marches, un appartement du roi, une chapelle et, au-dessus, "
                   "la partie ajoutée par Joseph Teulère entre 1788 et 1790. On y va en bateau depuis Royan ou Le Verdon-sur-Mer, puis on finit "
                   "à pied sur le sable, à marée basse. L'épaisseur des murs, le mobilier, le sommet de 1611 et le banc de sable sont schématiques.",
    "hashtags": ["#Cordouan", "#Phare", "#Royan", "#PatrimoineMondial", "#3D"],
    "sources": ["Phare de Cordouan (site officiel), livret de visite : phare-de-cordouan.fr/uploads/Livret-visite_gros-caracteres.pdf",
                "Ministère de la Culture, chantier de surélévation : cordouan.culture.gouv.fr/en/worksite-sea",
                "Ministère de la Culture, base Mérimée : pop.culture.gouv.fr/notice/merimee/IA33001224",
                "UNESCO, dossier d'inscription : whc.unesco.org/document/172284",
                "Royan Atlantique, le phare de Cordouan : royanatlantique.fr"],
    "musique": "historical-cultural.mp3",
}

HAUTE, BASSE = -5.2, -8.7                    # niveau de la mer
Z1, Z2, Z3 = 10.5, 18.5, 28.0                # sols : appartement du roi, chapelle, haut de la tour de 1611
ZG = 54.5                                    # galerie de la lanterne
NIV = [28.6, 35.4, 41.8, 48.2]               # Girondins, contrepoids, lampes, veille
FUT = [28 + 26.5 * i / 8 for i in range(9)]  # assises de la surélévation
BORD = 44


def _re(z):
    return 4.75 + (3.45 - 4.75) * (z - Z3) / (ZG - Z3)


def _ri(z):
    return 3.35 + (2.55 - 3.35) * (z - Z3) / (ZG - Z3)


def _fond(x, y):
    """Relief du banc de sable (découvert à marée basse)."""
    d = math.hypot(x * .8 - 6, y * 1.05 + 4)
    h = -6.1 - 3.4 * lisse((d - 20) / 24)
    return h + .35 * math.sin(x * .21 + 1.3) * math.cos(y * .17) + .16 * math.sin(x * .53 - y * .41) + .07 * math.sin(y * 1.1 + x * .3)


def construire(B):
    random.seed(1611)
    CAL = B.matiere("calcaire", (.62, .555, .45), .85, (1.25, .5))
    LISSE = B.matiere("moulure", (.60, .54, .44), .8)
    SABLE = B.matiere("sable", (.50, .39, .25), .95)
    MARBRE = B.matiere("marbre", (.72, .70, .66), .25)
    MNOIR = B.matiere("marbre_noir", (.03, .03, .035), .22)
    CREME = B.matiere("creme", (.66, .58, .46), .8)
    VELOURS = B.matiere("velours", (.02, .05, .22), .8)
    FLAMME = B.matiere("flamme", (1, .42, .08), lueur=14)
    B.obj["verre"] = VERRE = B.matiere("optique", (1, .80, .45), .2, lueur=5)
    NUIT = B.matiere("nuit", (.03, .06, .16), .3, lueur=.5)
    VITRAUX = [B.matiere(f"vitrail{i}", c, .3, lueur=1.1) for i, c in enumerate([(.03, .10, .75), (.75, .03, .05), (.95, .55, .06), (.04, .42, .22), (.10, .30, .85)])]

    def bloc(o, a, r0, r1, larg, z0, z1, m):
        """Pavé tourné vers l'axe de la tour, à l'angle a."""
        c, s, w = math.cos(a), math.sin(a), larg / 2
        P = [(r * c - k * s, r * s + k * c) for r, k in ((r0, -w), (r1, -w), (r1, w), (r0, w))]
        for i in range(4):
            p, q = P[i], P[(i + 1) % 4]
            lo = math.dist(p, q)
            o.face([(*p, z0), (*q, z0), (*q, z1), (*p, z1)], [(0, z0), (lo, z0), (lo, z1), (0, z1)], m)
        o.face([(*p, z1) for p in P], None, m)
        o.face([(*p, z0) for p in P[::-1]], None, m)

    def fronton(o, a, r0, r1, larg, z, h, m):
        c, s, w = math.cos(a), math.sin(a), larg / 2
        q = [[(r * c - k * s, r * s + k * c, zz) for k, zz in ((-w, z), (w, z), (0, z + h))] for r in (r0, r1)]
        o.face(q[1], None, m)
        o.face([q[0][0], q[1][0], q[1][2], q[0][2]], None, m)
        o.face([q[1][1], q[0][1], q[0][2], q[1][2]], None, m)

    def moities(nom, zc, y0=0):
        """Une moitié arrière (fixe) et une moitié avant (qui s'enlève)."""
        return [(B.mailles(nom + "_ar"), 0, pi), (B.mailles(nom + "_av", (0, -y0, zc)), pi, 2 * pi)]

    def moulure(o, a0, a1, r, z0, z1, ri, r1=None):
        o.anneau(0, 0, ri, r, z0, z1, a0, a1, LISSE, coupe=B.ROUGE, ro1=r1, seg=128)

    def balustrade(o, a0, a1, r, z, h=1.0, n=40, m=None):
        m = m or LISSE
        o.anneau(0, 0, r - .32, r, z, z + .16, a0, a1, m, coupe=B.ROUGE, seg=128)
        o.anneau(0, 0, r - .36, r + .04, z + h - .18, z + h, a0, a1, m, coupe=B.ROUGE, seg=128)
        for i in range(n):
            a = a0 + (a1 - a0) * (i + .5) / n
            bloc(o, a, r - .26, r - .08, .2, z + .16, z + h - .18, m)

    def dedans(a, a0, a1):
        return a0 < a % (2 * pi) < a1

    avant, arriere = [], []

    # --- massif et couronne de protection
    for o, a0, a1 in moities("massif", -3, 10):
        o.anneau(0, 0, 0, 21.8, -13, -5, a0, a1, CAL, coupe=B.ROUGE, seg=144)
        o.anneau(0, 0, 0, 17.2, -5, 0, a0, a1, CAL, coupe=B.ROUGE, dessus=B.DALLE, seg=144)
        o.anneau(0, 0, 17.2, 21.8, -5, -.2, a0, a1, CAL, coupe=B.ROUGE, ro1=20.2, seg=144)
        o.anneau(0, 0, 18.6, 20.2, -.2, 2.5, a0, a1, CAL, coupe=B.ROUGE, seg=144)
        moulure(o, a0, a1, 20.45, 2.5, 2.8, 18.4)
        o.anneau(0, 0, 17.2, 18.6, -.2, 1.0, a0, a1, CAL, coupe=B.ROUGE, dessus=B.DALLE, seg=144)
        if a0 == 0:             # logements adossés à la couronne
            o.anneau(0, 0, 14.2, 18.5, 0, 3.1, .5, 2.64, B.BLANC, seg=144)
            o.anneau(0, 0, 13.9, 18.8, 3.1, 3.9, .47, 2.67, B.TOIT, ro1=18.4, ri1=16.6, seg=144)
            for k in range(9):
                bloc(o, .62 + .238 * k, 14.1, 14.3, 1.0, .1 if k % 3 == 1 else 1, 2.3, B.NOIR)
            for s in (-1, 1):   # les deux citernes sous le sol
                o.boite(s * 5.2 - 2.3, s * 5.2 + 2.3, -.06, -.02, -4.2, -1.4, B.NOIR)
                o.boite(s * 5.2 - 2.3, s * 5.2 + 2.3, -.1, -.05, -4.2, -2.5, B.EAU)
        else:                   # poterne d'entrée
            a = 1.68 * pi
            bloc(o, a, 19, 21.6, 4.4, -5, 2.9, CAL)
            bloc(o, a, 21.5, 21.65, 1.9, -4.4, -.8, B.NOIR)
            fronton(o, a, 19, 21.75, 4.8, 2.9, 1.3, LISSE)
            for k in range(6):
                bloc(o, a, 21.5, 22.2 + .45 * k, 2.6, -5 - .4 * (k + 1), -4.4 - .4 * k, LISSE)
        (arriere if a0 == 0 else avant).append(o)

    # --- rez-de-chaussée, appartement du roi, chapelle (la tour de 1611)
    def etage(nom, z0, z1, re, ri, npil, lpil, balus):
        for o, a0, a1 in moities(nom, (z0 + z1) / 2, 4):
            o.anneau(0, 0, ri, re, z0, z1, a0, a1, CAL, coupe=B.ROUGE, dessus=B.DALLE, seg=144)
            moulure(o, a0, a1, re + .32, z0, z0 + .7, re)
            moulure(o, a0, a1, re + .28, z1 - 1.5, z1 - 1.05, re)
            moulure(o, a0, a1, re + .35, z1 - .55, z1, re, re + .75)
            for k in range(npil):
                a = 2 * pi * (k + .5) / npil
                if dedans(a, a0, a1):
                    for d in (-.075, .075):
                        bloc(o, a + d * 8 / re, re - .1, re + .24, lpil, z0 + .7, z1 - 1.9, LISSE)
                        bloc(o, a + d * 8 / re, re - .1, re + .36, lpil + .2, z1 - 1.95, z1 - 1.5, LISSE)
            yield o, a0, a1
            if balus:
                balustrade(o, a0, a1, re + .7, z1, 1.05, 34)
            (arriere if a0 == 0 else avant).append(o)

    def fenetre(o, a, re, z0, z1, larg, tympan=True):
        bloc(o, a, re - .2, re + .16, larg + .5, z0 - .25, z1 + .25, LISSE)
        bloc(o, a, re, re + .19, larg, z0, z1, B.NOIR)
        bloc(o, a, re, re + .22, .1, z0, z1, LISSE)
        if tympan:
            fronton(o, a, re - .1, re + .34, larg + .9, z1 + .25, .7, LISSE)

    for o, a0, a1 in etage("rdc", 0, Z1, 8, 4.5, 8, .75, True):
        for k in range(8):
            a = 2 * pi * k / 8
            if dedans(a, a0, a1) and a % pi > .01:
                if abs(a - 1.5 * pi) < .01:     # portail monumental
                    bloc(o, a, 7.6, 8.5, 3.9, 0, 6.6, LISSE)
                    bloc(o, a, 8.4, 8.55, 1.9, .5, 4.9, B.NOIR)
                    for d in (-1.5, 1.5):
                        o.anneau(d, -8.75, 0, .3, .6, 5.6, 0, 2 * pi, MARBRE, seg=20)
                        o.boite(d - .42, d + .42, -9.2, -8.4, 0, .6, LISSE)
                        o.boite(d - .42, d + .42, -9.2, -8.4, 5.6, 5.95, LISSE)
                    o.boite(-2.2, 2.2, -9.25, -8, 5.95, 6.6, LISSE)
                    fronton(o, a, 7.8, 9.35, 4.7, 6.6, 1.4, LISSE)
                else:
                    fenetre(o, a, 8, 2.6, 5.6, 1.3)
    for o, a0, a1 in etage("roi", Z1, Z2, 6.9, 4.6, 8, .6, True):
        for k in range(8):
            a = 2 * pi * k / 8
            if dedans(a, a0, a1) and a % pi > .01:
                fenetre(o, a, 6.9, Z1 + 1.9, Z1 + 4.9, 1.25)
        for i in range(5):      # plafond voûté
            t, t1 = pi / 2 * i / 5, pi / 2 * (i + 1) / 5
            o.anneau(0, 0, 4.6 * (.35 + .65 * math.cos(t)), 4.6, 15.6 + 2.3 * math.sin(t), 15.6 + 2.3 * math.sin(t1), a0, a1, CREME,
                     coupe=B.ROUGE, ri1=4.6 * (.35 + .65 * math.cos(t1)), seg=96)
    for o, a0, a1 in etage("chapelle", Z2, Z3, 5.9, 4.2, 8, .5, False):
        for k in range(8):
            a = 2 * pi * k / 8
            if dedans(a, a0, a1) and a % pi > .01:
                fenetre(o, a, 5.9, Z2 + 2.3, Z2 + 5.6, 1.15)
        for i in range(9):      # coupole
            t, t1 = pi / 2 * i / 9, pi / 2 * (i + 1) / 9
            o.anneau(0, 0, 4.2 * math.cos(t), 4.2, 23.6 + 3.9 * math.sin(t), 23.6 + 3.9 * math.sin(t1), a0, a1, CREME, coupe=B.ROUGE,
                     ri1=max(.001, 4.2 * math.cos(t1)), seg=96)
        o.anneau(0, 0, 0, 4.2, 27.5, 28.0, a0, a1, CREME, coupe=B.ROUGE, seg=96)
    B.obj["arriere"] = [o.fin() for o in arriere]
    B.obj["avant"] = [o.fin() for o in avant]

    # --- surélévation de 1788-1790 : huit assises en deux moitiés
    B.obj["fut"], B.obj["fut_av"] = [], []
    for i in range(8):
        z0, z1 = FUT[i], FUT[i + 1]
        for o, a0, a1 in moities(f"fut{i}", (z0 + z1) / 2, 2):
            o.anneau(0, 0, _ri(z0), _re(z0), z0, z1, a0, a1, CAL, coupe=B.ROUGE, ro1=_re(z1), ri1=_ri(z1), seg=128)
            if i == 0:
                moulure(o, a0, a1, 5.9, z0, z0 + .5, _re(z0), 5.5)
                moulure(o, a0, a1, 5.3, z0 + .5, z0 + 1.1, _re(z0), 5.0)
            if i in (1, 3, 5):
                for a in (pi / 4, 3 * pi / 4, 1.5 * pi):
                    if dedans(a, a0, a1):
                        r = (_re(z0) + _re(z1)) / 2
                        bloc(o, a, r - .3, r + .14, 1.25, z0 + .5, z0 + 2.75, LISSE)
                        bloc(o, a, r, r + .17, .85, z0 + .7, z0 + 2.5, B.NOIR)
                        ri = (_ri(z0) + _ri(z1)) / 2
                        if a0 == 0:
                            bloc(o, a, ri - .1, ri + .1, .8, z0 + .7, z0 + 2.5, NUIT)
            if i == 7:
                moulure(o, a0, a1, 3.75, z0 + 1.6, z0 + 2.0, _re(z0 + 1.6))
                moulure(o, a0, a1, 3.6, z0 + 2.2, z1, _re(z0 + 2.2), 4.5)
            B.obj["fut" if a0 == 0 else "fut_av"].append(o.fin())
    # lanterne
    B.obj["lanterne"], B.obj["lanterne_av"] = [], []
    for o, a0, a1 in moities("lanterne", 58, 1):
        balustrade(o, a0, a1, 4.4, ZG, 1.1, 22, B.NOIR)
        o.anneau(0, 0, 1.55, 1.9, ZG, 56.2, a0, a1, CAL, coupe=B.ROUGE, seg=64)
        o.anneau(0, 0, 1.6, 2.0, 56.2, 56.4, a0, a1, B.NOIR, coupe=B.ROUGE, seg=64)
        o.anneau(0, 0, 1.6, 2.0, 60.0, 60.3, a0, a1, B.NOIR, coupe=B.ROUGE, seg=64)
        for k in range(6):
            bloc(o, a0 + (k + .5) * pi / 6, 1.68, 1.8, .11, 56.4, 60, B.NOIR)
        for z in (57.6, 58.8):
            o.anneau(0, 0, 1.7, 1.78, z, z + .07, a0, a1, B.NOIR, seg=64)
        for k in range(6):
            t, t1 = pi / 2 * k / 6, pi / 2 * (k + 1) / 6
            r, r1 = 2.05 * math.cos(t), max(.02, 2.05 * math.cos(t1))
            o.anneau(0, 0, max(0, r - .18), r, 60.3 + 1.5 * math.sin(t), 60.3 + 1.5 * math.sin(t1), a0, a1, B.TOIT, coupe=B.ROUGE,
                     ro1=r1, ri1=max(0, r1 - .18), seg=64)
        if a0 == 0:
            o.anneau(0, 0, 0, .26, 61.7, 62.2, 0, 2 * pi, B.LAITON, seg=20)
            o.anneau(0, 0, 0, .06, 62.2, 63.6, 0, 2 * pi, B.LAITON, seg=10)
        B.obj["lanterne" if a0 == 0 else "lanterne_av"].append(o.fin())
    o = B.mailles("optique")            # lentille à échelons
    for k in range(9):
        h = abs(k - 4) / 4
        o.anneau(0, 0, 0, .95 - .42 * h * h, 56.9 + .3 * k, 57.15 + .3 * k, 0, 2 * pi, VERRE, seg=36)
    o.anneau(0, 0, 0, .3, 55.2, 56.9, 0, 2 * pi, B.LAITON, seg=20)
    B.obj["optique"] = o.fin()
    o = B.mailles("volets", (0, 0, 0))  # volets tournants qui cachent la lumière
    for k in range(3):
        o.anneau(0, 0, 1.15, 1.2, 56.8, 59.7, 2 * pi * k / 3, 2 * pi * k / 3 + .75, B.LAITON, seg=60)
    B.obj["volets"] = o.fin()

    # --- sommet de 1611 (schématique)
    o = B.mailles("vieux", (0, 0, 32))
    for k in range(7):
        t, t1 = pi / 2 * k / 9, pi / 2 * (k + 1) / 9
        o.anneau(0, 0, 0, 5.7 * math.cos(t), 28 + 3.6 * math.sin(t), 28 + 3.6 * math.sin(t1), 0, 2 * pi, B.TOIT, ro1=5.7 * math.cos(t1), seg=96)
    for k in range(8):
        a = 2 * pi * (k + .5) / 8
        bloc(o, a, 3.2, 5.35, 1.1, 28.2, 30.0, LISSE)
        bloc(o, a, 5.3, 5.42, .6, 28.6, 29.7, B.NOIR)
        fronton(o, a, 3.4, 5.5, 1.4, 30.0, .6, LISSE)
    o.anneau(0, 0, 0, 2.7, 31.2, 33.3, 0, 2 * pi, CAL, seg=64)
    o.anneau(0, 0, 0, 3.0, 33.3, 33.6, 0, 2 * pi, LISSE, seg=64)
    o.anneau(0, 0, 0, 2.6, 33.6, 34.3, 0, 2 * pi, B.TOIT, ro1=1.0, seg=64)
    for k in range(8):
        a = 2 * pi * k / 8
        bloc(o, a, 2.6, 2.75, .7, 31.6, 32.9, B.NOIR)
        bloc(o, a + pi / 8, .55, .75, .2, 34.3, 35.5, LISSE)
    o.anneau(0, 0, 0, .3, 34.3, 35.3, 0, 2 * pi, VERRE, seg=16)
    o.anneau(0, 0, 0, .85, 35.5, 35.7, 0, 2 * pi, LISSE, seg=32)
    o.anneau(0, 0, 0, .6, 35.7, 37, 0, 2 * pi, LISSE, ro1=.05, seg=24)
    B.obj["vieux"] = o.fin()

    # --- intérieurs (moitié arrière)
    def damier(o, z, r, pas, clair, sombre):
        n = int(r / pas) + 1
        for i in range(-n, n):
            for j in range(0, n):
                x0, y0 = i * pas, j * pas
                if max(math.hypot(x, y) for x in (x0, x0 + pas) for y in (y0, y0 + pas)) < r + .45:
                    o.boite(x0, x0 + pas, y0 + .01, y0 + pas, z, z + .03, clair if (i + j) % 2 else sombre)

    def cierge(o, x, y, z):
        o.anneau(x, y, 0, .05, z, z + .42, 0, 2 * pi, B.IVOIRE, seg=10)
        o.anneau(x, y, 0, .055, z + .42, z + .6, 0, 2 * pi, FLAMME, ro1=.01, seg=10)

    lampes = []
    base = B.mailles("bas")
    # rez-de-chaussée
    for z, q in ((Z1, 4.5), (Z2, 4.6)):
        base.anneau(0, 0, 0, q, z - .6, z, 0, pi, B.DALLE, coupe=B.ROUGE, seg=96)
    for i in range(5):
        t, t1 = pi / 2 * i / 5, pi / 2 * (i + 1) / 5
        base.anneau(0, 0, 4.5 * (.25 + .75 * math.cos(t)), 4.5, 6.6 + 3.3 * math.sin(t), 6.6 + 3.3 * math.sin(t1), 0, pi, CREME, coupe=B.ROUGE,
                    ri1=4.5 * (.25 + .75 * math.cos(t1)), seg=96)
    for a in (.5, 1.18, pi - 1.18, pi - .5):
        bloc(base, a, 4.25, 4.55, 1.5, 0, 3.4, LISSE)
        bloc(base, a, 4.2, 4.4, 1.05, 0, 2.9, B.BOIS)
    # appartement du roi : marbre, pilastres, deux cheminées, un fauteuil vide
    damier(base, Z1, 4.6, .7, MARBRE, MNOIR)
    for a in (.13, .95, 1.27, pi - 1.27, pi - .95, pi - .13):
        bloc(base, a, 4.2, 4.65, .5, Z1, 15.0, MARBRE)
        bloc(base, a, 4.1, 4.65, .72, 15.0, 15.3, B.LAITON)
        bloc(base, a, 4.12, 4.65, .66, Z1, Z1 + .35, MARBRE)
    base.anneau(0, 0, 4.15, 4.6, 15.3, 15.6, 0, pi, LISSE, coupe=B.ROUGE, seg=96)
    for a in (.54, pi - .54):
        bloc(base, a, 3.75, 4.6, 1.9, Z1, Z1 + 1.75, MARBRE)
        bloc(base, a, 3.6, 4.6, 2.15, Z1 + 1.75, Z1 + 1.95, MARBRE)
        bloc(base, a, 3.72, 3.8, 1.15, Z1 + .03, Z1 + 1.25, B.NOIR)
        bloc(base, a, 4.3, 4.55, 1.3, Z1 + 2.2, Z1 + 4.0, B.LAITON)
        bloc(base, a, 4.27, 4.4, 1.05, Z1 + 2.33, Z1 + 3.87, VELOURS)
    for d in (-.25, 0, .25):
        c, s = math.cos(.54), math.sin(.54)
        x, y = 3.66 * c - d * s, 3.66 * s + d * c
        base.anneau(x, y, 0, .11, Z1 + .08, Z1 + .6, 0, 2 * pi, FLAMME, ro1=.01, seg=10)
    yb = 2.75                           # fauteuil sur son estrade
    base.boite(-1.35, 1.35, 1.9, 4.2, Z1, Z1 + .22, B.BOIS)
    base.boite(-.5, .5, yb - .5, yb + .45, Z1 + .22, Z1 + .72, VELOURS)
    base.boite(-.5, .5, yb + .3, yb + .5, Z1 + .72, Z1 + 2.05, VELOURS)
    for s in (-1, 1):
        base.boite(s * .56 - .07, s * .56 + .07, yb - .52, yb + .52, Z1 + .22, Z1 + 1.05, B.LAITON)
        base.boite(s * .56 - .07, s * .56 + .07, yb + .32, yb + .52, Z1 + .22, Z1 + 2.25, B.LAITON)
    base.boite(-.56, .56, yb + .32, yb + .52, Z1 + 2.05, Z1 + 2.25, B.LAITON)
    base.anneau(0, 1.7, .62, .7, 15.2, 15.3, 0, 2 * pi, B.LAITON, seg=40)       # lustre
    base.boite(-.02, .02, 1.68, 1.72, 15.3, 17.8, B.LAITON)
    for k in range(10):
        cierge(base, .66 * math.cos(.628 * k), 1.7 + .66 * math.sin(.628 * k), 15.28)
    # chapelle : autel, vitraux, pilastres à chapiteaux dorés
    damier(base, Z2, 4.2, .6, B.QUAI, MNOIR)
    for a in (.12, .46, 1.10, pi - 1.10, pi - .46, pi - .12):
        bloc(base, a, 3.85, 4.25, .42, Z2, 22.75, MARBRE)
        bloc(base, a, 3.74, 4.25, .62, 22.75, 23.2, B.LAITON)
    base.anneau(0, 0, 3.78, 4.2, 23.2, 23.6, 0, pi, LISSE, coupe=B.ROUGE, seg=96)
    base.anneau(0, 0, 3.74, 3.78, 23.5, 23.6, 0, pi, B.LAITON, seg=96)
    for k in range(7):                  # nervures de la coupole
        a = pi * (k + .5) / 7
        c, si = math.cos(a), math.sin(a)
        for i in range(24):
            q = []
            for t in (pi / 2 * i / 26, pi / 2 * (i + 1) / 26):
                for r in (4.06, 4.3):
                    for w in (-.11, .11):
                        q.append((r * math.cos(t) * c - w * si, r * math.cos(t) * si + w * c, 23.6 + (r - .3) * math.sin(t)))
            base.face([q[1], q[0], q[4], q[5]], None, LISSE)
            base.face([q[0], q[2], q[6], q[4]], None, LISSE)
            base.face([q[3], q[1], q[5], q[7]], None, LISSE)
    alea = random.Random(1855)
    for a in (.78, pi - .78):           # vitraux
        bloc(base, a, 4.0, 4.25, 1.5, Z2 + 1.2, Z2 + 4.55, LISSE)
        for i in range(4):
            for j in range(10):
                k = (i - 1.5) * .29
                c, s = math.cos(a), math.sin(a)
                z = Z2 + 1.35 + .305 * j
                q = [(3.97 * c - w * s, 3.97 * s + w * c) for w in (k - .13, k + .13)]
                base.face([(*q[0], z), (*q[1], z), (*q[1], z + .28), (*q[0], z + .28)][::-1], None, alea.choice(VITRAUX))
    base.boite(-1.7, 1.7, 2.2, 4.1, Z2, Z2 + .2, MARBRE)
    base.boite(-1.0, 1.0, 2.9, 3.7, Z2 + .2, Z2 + 1.2, MARBRE)
    base.boite(-1.15, 1.15, 2.8, 3.75, Z2 + 1.2, Z2 + 1.32, B.IVOIRE)
    base.boite(-.95, .95, 3.8, 4.15, Z2 + 1.3, Z2 + 4.3, LISSE)
    base.boite(-.72, .72, 3.76, 3.82, Z2 + 1.6, Z2 + 4.05, VELOURS)
    fronton(base, pi / 2, 3.75, 4.2, 2.3, Z2 + 4.3, .55, B.LAITON)
    base.boite(-.06, .06, 3.66, 3.74, Z2 + 1.9, Z2 + 3.6, B.LAITON)
    base.boite(-.45, .45, 3.66, 3.74, Z2 + 2.95, Z2 + 3.07, B.LAITON)
    for x in (-.85, -.55, .55, .85):
        cierge(base, x, 3.2, Z2 + 1.32)
    for x, y, z, e in [(0, 1.2, 5.6, 330), (0, 1.7, 14.9, 330), (0, 1.4, 22.9, 300), (0, 2.2, Z2 + 2.6, 60)]:
        lampes.append((B.lampe((x, y, z), 0), e))
    B.obj["bas"] = [base.fin()]

    haut = B.mailles("haut")
    for i, z in enumerate(NIV):
        haut.anneau(0, 0, .62 if i else 0, _ri(z), z - (.42 if i else .6), z, 0, pi, B.DALLE, coupe=B.ROUGE, seg=96)
        top = (NIV + [ZG])[i + 1]
        n = 24
        for k in range(n):              # escalier contre le mur
            a = .10 + (pi - .2) * k / n
            zz = z + (top - z) * (k + 1) / n
            bloc(haut, a if i % 2 else pi - a, _ri(z) - .85, _ri(z) + .02, .52, zz - .17, zz, LISSE)
        lampes.append((B.lampe((0, .9, top - 1.0), 0), 130))
    haut.anneau(0, 0, 0, 2.55, ZG - .35, ZG, 0, pi, B.DALLE, coupe=B.ROUGE, seg=96)
    haut.boite(1.0, 2.5, .3, 1.1, NIV[0] + .75, NIV[0] + .85, B.BOIS)
    haut.boite(1.1, 1.2, .4, 1.0, NIV[0], NIV[0] + .75, B.BOIS)
    haut.boite(2.3, 2.4, .4, 1.0, NIV[0], NIV[0] + .75, B.BOIS)
    for x, y in [(-1.9, .5), (-1.4, 1.2), (1.5, 1.4), (1.9, .6)]:      # réserves d'huile
        haut.anneau(x, y, 0, .3, NIV[2], NIV[2] + .9, 0, 2 * pi, B.LAITON, seg=20)
    haut.boite(1.0, 2.3, .4, 1.1, NIV[3], NIV[3] + .5, B.BOIS)
    haut.boite(1.0, 2.3, .4, 1.1, NIV[3] + .5, NIV[3] + .65, B.IVOIRE)
    haut.boite(-.9, .9, .3, .42, ZG - .62, ZG - .42, B.ACIER)
    haut.anneau(0, .36, 0, .24, ZG - .75, ZG - .42, 0, 2 * pi, B.ACIER, seg=20)
    B.obj["haut"] = [haut.fin()]
    o = B.mailles("poids", (0, .3, 0))  # contrepoids et sa corde
    o.anneau(0, .3, 0, .42, 0, 1.5, 0, 2 * pi, B.LAITON, seg=28)
    o.anneau(0, .3, 0, .43, .3, .45, 0, 2 * pi, B.NOIR, seg=28)
    o.anneau(0, .3, 0, .43, 1.05, 1.2, 0, 2 * pi, B.NOIR, seg=28)
    o.anneau(0, .3, 0, .42, 1.5, 1.8, 0, 2 * pi, B.LAITON, ro1=.08, seg=28)
    B.obj["poids"] = o.fin()
    o = B.mailles("corde", (0, .3, ZG - .5))
    o.boite(-.035, .035, .265, .335, ZG - 1.5, ZG - .5, B.IVOIRE)
    B.obj["corde"] = o.fin()
    B.obj["bas"] += [B.pion(-1.6, 1.4, 0, B.NOIR), B.pion(1.5, 1.9, 0, B.ROUGE)]
    B.obj["haut"] += [B.pion(.2, 1.3, NIV[0], B.ROUGE), B.pion(1.6, 1.2, NIV[1], B.MARINE), B.pion(-1.2, .9, NIV[3], B.NOIR)]
    B.obj["cuisinier"] = B.pion(2.35, 1.0, Z1, B.NOIR)
    B.obj["fideles"] = [B.pion(x, y, Z2 + .03, m, 1.6) for x, y, m in [
        (-2.6, .55, B.NOIR), (-1.75, 1.0, B.ROUGE), (-2.75, 1.5, B.IVOIRE), (2.6, .55, B.IVOIRE), (1.75, 1.0, B.NOIR), (2.75, 1.5, B.ROUGE)]]
    B.obj["pretre"] = B.pion(0, 2.5, Z2 + .2, B.IVOIRE, 1.75)
    # le roi : une pièce d'échecs couronnée
    o = B.mailles("roi", (0, 1.15, Z1 + .03))
    p, z = (0, 1.15), Z1 + .03
    for r0, r1, a, b in [(.42, .42, 0, .16), (.37, .2, .16, 1.5), (.33, .33, 1.5, 1.6), (.2, .33, 1.6, 2.0), (.33, .06, 2.0, 2.15)]:
        o.anneau(*p, 0, r0, z + a, z + b, 0, 2 * pi, B.LAITON, ro1=r1, seg=28)
    o.boite(-.035, .035, 1.115, 1.185, z + 2.1, z + 2.5, B.LAITON)
    o.boite(-.13, .13, 1.115, 1.185, z + 2.27, z + 2.34, B.LAITON)
    B.obj["roi"] = o.fin()
    B.obj["lampes"] = lampes
    B.obj["feu"] = B.lampe((2.6, 1.3, Z1 + .9), 0, (1, .4, .1))
    B.obj["phare"] = B.lampe((0, 0, 58.2), 0, (1, .78, .45), .8)

    # --- faisceaux de lumière
    f = B.matiere("faisceau", (1, .8, .45))
    n, li = f.node_tree.nodes, f.node_tree.links
    sortie = next(x for x in n if x.type == "OUTPUT_MATERIAL")
    em, tr, ad = n.new("ShaderNodeEmission"), n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeMixShader")
    em.inputs[0].default_value = (1, .55, .16, 1)
    co, se, ml, pu = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeMapRange"), n.new("ShaderNodeMath")
    li.new(co.outputs["Object"], se.inputs[0])
    va = n.new("ShaderNodeMath")
    va.operation = "ABSOLUTE"
    li.new(se.outputs[0], va.inputs[0])
    li.new(va.outputs[0], ml.inputs["Value"])
    for k, v in {"From Min": 1, "From Max": 40, "To Min": .42, "To Max": 0}.items():
        ml.inputs[k].default_value = v
    fa, un, mu = n.new("ShaderNodeLayerWeight"), n.new("ShaderNodeMath"), n.new("ShaderNodeMath")
    fa.inputs[0].default_value = .5
    un.operation, mu.operation, pu.operation = "SUBTRACT", "MULTIPLY", "MULTIPLY"     # bords fondus
    un.inputs[0].default_value = 1
    li.new(fa.outputs["Facing"], un.inputs[1])
    li.new(un.outputs[0], mu.inputs[0])
    li.new(ml.outputs[0], mu.inputs[1])
    li.new(mu.outputs[0], pu.inputs[0])
    li.new(pu.outputs[0], ad.inputs[0])
    li.new(tr.outputs[0], ad.inputs[1])
    li.new(em.outputs[0], ad.inputs[2])
    li.new(ad.outputs[0], sortie.inputs["Surface"])
    B.obj["force"] = pu.inputs[1]
    o = B.mailles("faisceau", (0, 0, 58.2))
    for s in (-1, 1):
        for i in range(120):
            a, b = 2 * pi * i / 120, 2 * pi * (i + 1) / 120
            o.face([(s * x, r * math.cos(t), 58.2 + r * math.sin(t)) for x, r, t in ((1, 1.0, a), (1, 1.0, b), (40, 4.2, b), (40, 4.2, a))], None, f)
    B.obj["faisceau"] = o.fin(lisser=True)
    B.obj["faisceau"].visible_shadow = False

    # --- mer, banc de sable, chaussée d'accès, socle
    o = B.mailles("mer", (0, 0, 0))
    o.boite(-BORD, BORD, -BORD, BORD, -9, 0, B.EAU)
    B.obj["mer"] = o.fin()
    o = B.mailles("sable")
    n, e = 110, BORD - .12
    g = [[(-e + 2 * e * i / n, -e + 2 * e * j / n) for j in range(n + 1)] for i in range(n + 1)]
    for i in range(n):
        for j in range(n):
            o.face([(*q, _fond(*q)) for q in (g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1])], None, SABLE)
    for k in range(n):
        for p, q in ((g[k][0], g[k + 1][0]), (g[n][k], g[n][k + 1]), (g[k + 1][n], g[k][n]), (g[0][k + 1], g[0][k])):
            o.face([(*p, -14), (*q, -14), (*q, _fond(*q)), (*p, _fond(*p))], None, SABLE)
    B.obj["sable"] = o.fin(lisser=True)
    B.socle(-BORD, BORD, -BORD, BORD, -14)

    def bateau(nom, x, y, z, k=1.0):
        """Vedette à passagers schématique, étrave vers +x."""
        o = B.mailles(nom, (x, y, z))
        pr = [(-6, 1.5), (-2, 1.9), (2, 1.8), (4.8, 1.0), (6.6, .05)]
        for (xa, wa), (xb, wb) in zip(pr, pr[1:]):
            for s in (-1, 1):
                q = [(x + xa * k, y + s * wa * .7 * k, z - .5), (x + xb * k, y + s * wb * .7 * k, z - .5), (x + xb * k, y + s * wb * k, z + 1.1), (x + xa * k, y + s * wa * k, z + 1.1)]
                o.face(q if s < 0 else q[::-1], None, B.MARINE)
            o.face([(x + xa * k, y - wa * k, z + .75), (x + xb * k, y - wb * k, z + .75), (x + xb * k, y + wb * k, z + .75), (x + xa * k, y + wa * k, z + .75)], None, B.BOIS)
        o.face([(x - 6 * k, y - 1.05 * k, z - .5), (x - 6 * k, y - 1.5 * k, z + 1.1), (x - 6 * k, y + 1.5 * k, z + 1.1), (x - 6 * k, y + 1.05 * k, z - .5)], None, B.MARINE)
        o.boite(x + .2, x + 2.6, y - 1.0, y + 1.0, z + .75, z + 2.7, B.IVOIRE)
        o.boite(x + .1, x + 2.8, y - 1.15, y + 1.15, z + 2.7, z + 2.85, B.IVOIRE)
        o.boite(x + .6, x + 2.62, y - 1.02, y + 1.02, z + 1.7, z + 2.4, B.NOIR)
        ob = o.fin()
        for i, m in enumerate([B.ROUGE, B.NOIR, B.IVOIRE, B.ROUGE]):
            q = B.pion(x - 1 - 1.2 * i, y + (.5 if i % 2 else -.5), z + .75, m)
            q.parent = ob
            q.location = (-1 - 1.2 * i, .5 if i % 2 else -.5, .75)
        return ob
    B.obj["bateau"] = bateau("bateau", 0, 0, 0)
    B.obj["bateaux"] = [B.obj["bateau"], *B.obj["bateau"].children]
    B.obj["marcheurs"] = []
    for i in range(22):
        B.obj["marcheurs"].append((B.pion(0, 0, 0, random.choice([B.ROUGE, B.ROUGE, B.NOIR, B.IVOIRE, B.LAITON])), i * .041 + random.uniform(0, .012), random.uniform(-.9, .9)))


def _ouvrir(B, f):
    """f(z) : ouverture (0 fermé, 1 disparu) de la moitié avant, selon la hauteur."""
    zs = [-3, Z1 / 2, (Z1 + Z2) / 2, (Z2 + Z3) / 2]
    for i, o in enumerate(B.obj["avant"]):
        _enleve(o, f(zs[i]), (0, -10 if i == 0 else -4, zs[i]))
    for i, o in enumerate(B.obj["fut_av"]):
        z = (FUT[i] + FUT[i + 1]) / 2
        _enleve(o, f(z), (0, -2, z))
    _enleve(B.obj["lanterne_av"][0], f(58), (0, -1, 58))


def _enleve(o, q, o0):
    o.location = (o0[0], o0[1] - 16 * q, o0[2] + 1.5 * q)
    o.scale = (max(1 - q, .001),) * 3
    o.hide_render = q > .985


def _chemin(t):
    """Du bateau échoué à la poterne, en longeant la couronne."""
    return entre((29, -37.5), (15.5, -25.5), t) if t < 1 else (15.5, -25.5)


def etat(B, plan, u):
    ob = B.obj
    coupe = plan in (0, 2, 3, 5)
    _ouvrir(B, lambda z: 1 if coupe else 0)
    for i, o in enumerate(ob["fut"]):
        o.location, o.hide_render = (0, 0, 0), False
    for g in ("lanterne", "optique", "volets"):
        o = ob[g][0] if g == "lanterne" else ob[g]
        o.location, o.hide_render = (0, 0, 0), False
    ob["volets"].rotation_euler = (0, 0, 2.2 * u * pi)
    B.montrer(ob["bas"] + ob["fideles"] + [ob["pretre"], ob["cuisinier"]], coupe)
    B.montrer(ob["haut"] + [ob["poids"], ob["corde"]], coupe)
    B.montrer([ob["vieux"], ob["roi"]], False)
    B.montrer(ob["bateaux"], plan in (1, 6))
    B.montrer([m[0] for m in ob["marcheurs"]], plan == 6)
    ob["mer"].location.z = HAUTE

    def poids(z):
        ob["poids"].location.z = z
        ob["corde"].scale.z = max(.01, ZG - .5 - z - 1.8)
    poids(44)
    lum, feu, phare = 1.0 if coupe else 0, 0, 1.0
    B.soleil_vers((58, 0, -34), 3.4)
    e = []
    if plan == 0:                       # le phare s'ouvre du haut vers le bas, on plonge vers la chapelle
        _ouvrir(B, lambda z: part(u, -.16 + .48 * (58 - z) / 61, .12 + .48 * (58 - z) / 61))
        lum = part(u, -.1, .4)
        v = part(u, .06, 1)
        B.soleil_vers((58, 0, -34), entre(3.4, 2.0, v))
        B.camera(entre((34, -134, 40), (6, -72, 27), v), entre((0, 0, 37), (0, 0, 24.5), v), entre(43, 50, v), flou=.8)
        feu = lum
        if u > .72:
            e.append(("LA CHAPELLE", (3.6, 0, 22), "d"))
    elif plan == 1:                     # survol en mer
        B.soleil_vers((60, 0, entre(-40, -20, u)), 3.9)
        B.orbite((0, 0, entre(21, 27, lisse(u))), entre(152, 128, lisse(u)), entre(-28, -66, u), entre(24, 40, u), 48, flou=.8)
        ob["bateau"].location = (entre(-14, 6, u), -33, HAUTE)
        ob["bateau"].rotation_euler = (.03 * math.sin(9 * u), .03 * math.sin(7 * u), 0)
        if .14 < u < .5:
            e.append(("7 KM AU LARGE", (-5.2, -3, 24), "g"))
        if u > .46:
            e.append(("67 M DE HAUT", (0, 0, 62), "d"))
        if u > .72:
            e.append(("301 MARCHES", (0, -4, 42), "g"))
    elif plan == 2:                     # l'appartement du roi : le roi s'évapore
        q = part(u, .10, .22) * (1 - part(u, .60, .74))
        ob["roi"].scale = (max(q, .001),) * 3
        ob["roi"].hide_render = q < .01
        feu = 1
        B.soleil_vers((58, 0, -34), .9)
        B.camera(entre((3.2, -25, 14.6), (-1.2, -19.5, 13.4), lisse(u)), entre((0, 1, 13.6), (0, 1, 13.1), lisse(u)), 40, flou=.5)
        if .14 < u < .56:
            e.append(("L'APPARTEMENT DU ROI", (0, 1.15, Z1 + 2.5), "h"))
        if u > .74:
            e.append(("AUCUN ROI", (0, 2.6, Z1 + 1.9), "h"))
    elif plan == 3:                     # la chapelle
        B.soleil_vers((58, 0, -34), .7)
        B.camera(entre((-3.6, -21.5, 21.6), (1.6, -17, 22.6), lisse(u)), entre((0, 1, 21.6), (0, 1.5, 21.1), lisse(u)), entre(40, 38, u), flou=.5)
        if u > .5:
            e.append(("VITRAUX", (2.85, 2.7, Z2 + 3.4), "d"))
    elif plan == 4:                     # 1611 puis 1788 : le sommet s'en va, la tour monte
        B.montrer(ob["vieux"], True)
        k = part(u, .63, .78)
        ob["vieux"].location = (0, 0, 32 + 34 * k)
        ob["vieux"].scale = (max(1 - k, .001),) * 3
        ob["vieux"].hide_render = k > .985
        phare = 0
        m = 9.0 * (u - .74) / .23
        for i in range(8):
            q = lisse(m - i)
            z = (FUT[i] + FUT[i + 1]) / 2
            ob["fut"][i].location.z = 30 * (1 - q)
            ob["fut_av"][i].location.z = z + 30 * (1 - q)
            B.montrer([ob["fut"][i], ob["fut_av"][i]], q > .02)
        q = lisse(m - 8)
        for g, z in ((ob["lanterne"][0], 0), (ob["lanterne_av"][0], 58), (ob["optique"], 0), (ob["volets"], 0)):
            g.location.z = z + 26 * (1 - q)
            g.hide_render = q < .02
        v = part(u, .52, .97)
        B.orbite((0, 0, entre(18, 27, v)), entre(106, 132, v), entre(-62, -108, lisse(u)), entre(33, 34, v), 48, flou=.8)
        if .12 < u < .6:
            e.append(("1611 : 37 M", (0, 0, 36.6), "d"))
    elif plan == 5:                     # la nuit, le contrepoids descend, le gardien le remonte
        z = entre(50.6, 42.2, lisse(u / .52)) if u < .52 else entre(42.2, 50.6, part(u, .60, .98))
        poids(z)
        B.soleil_vers((58, 0, -34), .5)
        feu = 1
        phare = .5 + .5 * math.sin(u * 2 * pi * 4.5 - .6)
        phare = lisse(phare * 1.5 - .2)
        v = part(u, 0, .9)
        B.camera(entre((-6, -52, 47), (9, -60, 48), v), entre((0, 0, 48.5), (0, 0, 48.5), v), entre(50, 48, v), flou=.5)
        if u > .10:
            e.append(("LE CONTREPOIDS", (.4, 0, z + .8), "d"))
    else:                               # aujourd'hui, la mer se retire
        ob["mer"].location.z = entre(HAUTE, BASSE, part(u, .02, .55))
        ob["bateau"].location = (32, -39.5, max(ob["mer"].location.z, _fond(32, -39.5) + .4))
        ob["bateau"].rotation_euler = (0, 0, math.radians(150))
        for p, d, k in ob["marcheurs"]:
            t = entre(-.55, 1.0, u) - d + .28
            q = part(t, 0, .06)
            x, y = _chemin(max(0, min(1, t)))
            x, y = x + k * .8, y + k
            p.location = (x, y, max(_fond(x, y), -20))
            p.scale = (max(q, .001),) * 3
            p.hide_render = q < .01 or t > 1
        B.soleil_vers((57, 0, entre(-20, -8, u)), 4.4)
        v = lisse(u)
        B.camera(entre((52, -104, 20), (66, -112, 38), v), entre((6, 0, 16), (6, -2, 17), v), entre(42, 42, v), flou=.8)
        if .1 < u < .5:
            e.append(("DERNIER PHARE HABITÉ", (0, 0, 58), "d"))
        if u > .7:
            e.append(("À PIED", (21, -29.5, _fond(21, -29.5) + .3), "b"))
    for la, en in ob["lampes"]:
        la.data.energy = en * lum
    ob["feu"].data.energy = 45 * feu
    ob["phare"].data.energy = 2500 * phare
    next(x for x in ob["verre"].node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = .4 + 6 * phare
    ob["faisceau"].hide_render = plan != 5 or phare < .02
    ob["force"].default_value = phare
    return e
