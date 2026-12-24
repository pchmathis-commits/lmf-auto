"""La Bastille : montage par assises, tour ouverte, sept prisonniers, démolition, tracé au sol."""
import math
import random

from ..base import entre, lisse, part, pi

EPISODE = {
    "titre": "On a ouvert la Bastille",
    "accroche": [("ON A OUVERT", 0), ("LA BASTILLE", 1)],
    "phrases": [
        {"voix": "On a reconstruit la Bastille… et on a ouvert l'une de ses tours.", "plan": 0, "rouge": ["bastille", "ouvert"]},
        {"voix": "En 1789, elle se dresse en plein Paris.", "plan": 1, "rouge": ["1789", "paris"]},
        {"voix": "Huit tours, 24 mètres de haut, et un fossé large de 25 mètres.", "plan": 1, "rouge": ["huit", "tours", "24", "25"]},
        {"voix": "À la base, ses murs font 3 mètres d'épaisseur.", "plan": 2, "rouge": ["3", "mètres"]},
        {"voix": "Dans chaque tour, cinq étages… et tout en bas, le cachot.", "plan": 3, "rouge": ["cinq", "cachot"]},
        {"voix": "Pourtant, le 14 juillet, elle ne garde plus que sept prisonniers.", "plan": 4, "rouge": ["sept", "prisonniers"]},
        {"voix": "Quatre faussaires, deux fous, et un jeune noble.", "plan": 4, "rouge": ["quatre", "deux", "un"]},
        {"voix": "Juste après sa prise, on la démolit… pierre par pierre.", "plan": 5, "rouge": ["démolit", "pierre"]},
        {"voix": "Aujourd'hui, il en reste un tracé au sol… et un bout de mur, dans le métro.", "plan": 6, "rouge": ["tracé", "métro"]},
    ],
    "description": "La Bastille telle qu'elle était en 1789, reconstruite en 3D à partir de ses dimensions réelles : 66 m de long, "
                   "34 m de large, 24 m de haut. Le quartier et le mobilier sont schématiques.",
    "hashtags": ["#Bastille", "#HistoireDeFrance", "#Paris", "#RévolutionFrançaise", "#3D"],
    "sources": ["Ville de Paris : paris.fr/pages/petites-et-grandes-histoires-de-la-bastille-15995",
                "BnF : multimedia-ext.bnf.fr/pdf/Bastille1.pdf", "Larousse, « la Bastille »",
                "Structurae, « Bastille »", "Paris ZigZag, vestiges de la tour de la Liberté"],
    "musique": "medieval-calm.mp3",
}

R, RI, H, Z0 = 5.5, 3.1, 24, -8
CX, CY = [-27.5, -9.17, 9.17, 27.5], 11.5
NIV = [-7.2, -1.5, 3.2, 7.9, 12.6, 17.3, H - 1.6]
ASSISES = [-8, -4, 0, 4, 8, 12, 16, 20, H - 1.4, H + 3]
TX, TY = 9.17, -11.5                          # tour qui s'ouvre
OA, OB = math.radians(-144), math.radians(-24)     # secteur ouvert


def construire(B):
    random.seed(1789)
    n = len(ASSISES) - 1
    C = [B.mailles(f"assise{i}") for i in range(n)]
    PORTE = [B.mailles(f"porte{i}", (TX, TY, (ASSISES[i] + ASSISES[i + 1]) / 2)) for i in range(n)]

    def tranches(z0, z1):
        for i in range(n):
            a, b = max(z0, ASSISES[i]), min(z1, ASSISES[i + 1])
            if b - a > 1e-3:
                yield i, a, b

    def an(cible, cx, cy, ri, ro, z0, z1, a0, a1, m, ro1=None, **k):
        ro1 = ro if ro1 is None else ro1
        for i, a, b in tranches(z0, z1):
            f = lambda z: ro + (ro1 - ro) * (z - z0) / (z1 - z0)
            cible[i].anneau(cx, cy, ri, f(a), a, b, a0, a1, m, ro1=f(b), **k)

    def bo(x0, x1, y0, y1, z0, z1, m, dessus=None):
        for i, a, b in tranches(z0, z1):
            C[i].boite(x0, x1, y0, y1, a, b, m, dessus)

    def corps(cible, cx, cy, a0, a1, out):
        k = dict(coupe=B.ROUGE)
        an(cible, cx, cy, RI, R + 1.1, Z0, 1.5, a0, a1, B.PIERRE, ro1=R, **k)
        an(cible, cx, cy, RI, R, 1.5, H - 2.2, a0, a1, B.PIERRE, **k)
        an(cible, cx, cy, RI, R, H - 2.2, H - 1.4, a0, a1, B.PIERRE, ro1=R + .55, **k)
        an(cible, cx, cy, R - .35, R + .55, H - 1.4, H, a0, a1, B.PIERRE, **k)
        dedans = lambda q, e=0: any(a0 + e <= q + t <= a1 - e for t in (-2 * pi, 0, 2 * pi))
        for i in range(14):
            a = 2 * pi * i / 14
            b = a + 2 * pi / 14 * .6
            if a1 - a0 > 6.2 or dedans((a + b) / 2):
                an(cible, cx, cy, R - .35, R + .55, H, H + 1.3, a, b, B.PIERRE)
        for z in (4.5, 9.5, 14.5, 18.2):
            for da in (-.75, .05, .8):
                if a1 - a0 > 6.2 or dedans(out + da, .07):
                    an(cible, cx, cy, R - .3, R + .03, z, z + 1.7, out + da - .055, out + da + .055, B.NOIR, seg=200)

    for x in CX:
        for s in (-1, 1):
            cy = s * CY
            out = s * pi / 2 + (0 if abs(x) < 20 else -s * math.copysign(.55, x))
            if (x, cy) == (TX, TY):
                corps(C, x, cy, OB, OA + 2 * pi, out)
                corps(PORTE, x, cy, OA, OB, out)
            else:
                corps(C, x, cy, 0, 2 * pi, out)
            an(C, x, cy, 0, RI + .02, H - 2.2, H - 1.4, 0, 2 * pi, B.DALLE)

    def mur(x0, x1, y0, y1, axe, ext):
        if axe == "x" and ext < 0:
            x0 += .5 if abs(x0 - (TX + R - 1)) < .01 else 0
            x1 -= .5 if abs(x1 - (TX - R + 1)) < .01 else 0
        bo(x0, x1, y0, y1, Z0, H - 1.4, B.PIERRE, B.DALLE)
        e = .8
        if axe == "x":
            yy = (y0, y0 + e) if ext < 0 else (y1 - e, y1)
            bo(x0, x1, *yy, H - 1.4, H, B.PIERRE)
            x = x0 + .4
            while x + 1.4 < x1:
                bo(x, x + 1.4, *yy, H, H + 1.3, B.PIERRE)
                x += 2.4
        else:
            xx = (x0, x0 + e) if ext < 0 else (x1 - e, x1)
            bo(*xx, y0, y1, H - 1.4, H, B.PIERRE)
            y = y0 + .4
            while y + 1.4 < y1:
                bo(*xx, y, y + 1.4, H, H + 1.3, B.PIERRE)
                y += 2.4
    for i in range(3):
        a, b = CX[i] + R - 1, CX[i + 1] - R + 1
        mur(a, b, -13.4, -10.4, "x", -1)
        mur(a, b, 10.4, 13.4, "x", 1)
        for s in (-1, 1):
            for z in (8, 15):
                y, m_ = s * 13.42, (a + b) / 2
                bo(m_ - .3, m_ + .3, min(y, y - s * .3), max(y, y - s * .3), z, z + 1.5, B.NOIR)
    mur(-29, -26, -CY + R - 1, CY - R + 1, "y", -1)
    mur(26, 29, -CY + R - 1, CY - R + 1, "y", 1)
    bo(28.7, 29.08, -2, 2, 0, 4.6, B.NOIR)
    bo(28.9, 29.3, -2.5, -2, 0, 5.4, B.PIERRE)
    bo(28.9, 29.3, 2, 2.5, 0, 5.4, B.PIERRE)
    bo(28.9, 29.3, -2.5, 2.5, 4.9, 5.5, B.PIERRE)
    B.obj["assises"] = [c.fin() for c in C]
    B.obj["porte"] = [c.fin() for c in PORTE]

    # intérieur de la tour ouverte
    dedans = B.mailles("chambres")
    lampes = []
    for i, z in enumerate(NIV):
        dedans.anneau(TX, TY, 0, RI + .02, z - .55, z, OB, OA + 2 * pi, B.DALLE, coupe=B.ROUGE)
        if i < 6:
            dedans.boite(TX - 2.3, TX - .5, TY + 1.2, TY + 2.0, z, z + .5, B.BOIS)
            dedans.boite(TX + 1.0, TX + 1.8, TY + .9, TY + 1.6, z, z + .8, B.BOIS)
            lampes.append(B.lampe((TX - .4, TY + .9, z + 3.1), 0))
    B.obj["chambres"] = [dedans.fin()] + [B.pion(TX + .35, TY - .1, NIV[i], B.NOIR if i != 3 else B.ROUGE) for i in (1, 3, 4)]
    B.obj["lampes"] = lampes

    o = B.mailles("pont")
    o.boite(29, 37, -1.8, 1.8, -.35, 0, B.BOIS)
    o.boite(37, 58.5, -2.2, 2.2, -.6, 0, B.QUAI)
    for x in (38, 45, 52):
        o.boite(x, x + 1.6, -2.2, 2.2, Z0, -.6, B.QUAI)
    for s in (-1, 1):
        o.boite(37, 58.5, s * 2.2 - .2, s * 2.2 + .2, 0, .9, B.QUAI)
    B.obj["pont"] = o.fin()
    o = B.mailles("cour")
    o.boite(-26, 26, -8.3, 10.4, Z0, 0, B.SOL)
    o.boite(-26, TX - 5, -10.4, -8.3, Z0, 0, B.SOL)
    o.boite(TX + 5, 26, -10.4, -8.3, Z0, 0, B.SOL)
    B.obj["cour"] = o.fin()
    o = B.mailles("corps")
    o.boite(-10, -3, -10.4, 10.4, 0, 13, B.BLANC)
    o.face([(-10.4, -10.4, 13), (-6.5, -10.4, 17), (-6.5, 10.4, 17), (-10.4, 10.4, 13)], None, B.TOIT)
    o.face([(-6.5, -10.4, 17), (-2.6, -10.4, 13), (-2.6, 10.4, 13), (-6.5, 10.4, 17)], None, B.TOIT)
    B.obj["corps"] = o.fin()

    ex, ey, X, Y = 58, 42, 88, 70
    o = B.mailles("terrain")
    for a in [(-X, 70, -51, -ey), (-X, 70, ey, Y), (-X, -ex, -ey, ey), (ex, 70, -ey, ey)]:
        o.boite(*a, Z0 - 1, 0, B.QUAI, B.SOL)
    o.boite(-ex, ex, -ey, ey, Z0 - 1, Z0 - .2, B.SOL)
    o.fin()
    B.socle(-X, 70, -51, Y, Z0 - 1)
    o = B.mailles("eau", (0, 0, 0))
    o.face([(-ex, -ey, 0), (ex, -ey, 0), (ex, ey, 0), (-ex, ey, 0)], None, B.EAU)
    B.obj["eau"] = o.fin()
    o = B.mailles("ville")
    for y in (45, 57.5):
        x = -86
        while x < 62:
            w = random.uniform(6, 11)
            if not -6 < x < 6:
                B.maison(o, x, y, min(w, 69 - x), 11, random.uniform(9, 15), random.uniform(3.2, 4.7))
            x += w + (0 if random.random() < .8 else 3)
    for x0 in (-86, -73):
        y = -49
        while y < 34:
            w = random.uniform(6, 10)
            B.maison(o, x0, y, 11, w - .3, random.uniform(8, 13), random.uniform(3, 4.5))
            y += w
    o.fin()
    # sept prisonniers alignés sur le quai, face à la porte
    mats = [B.ROUGE] * 4 + [B.IVOIRE] * 2 + [B.LAITON]
    B.obj["sept"] = [B.pion(61.5, -3.9 + 1.3 * i, 0, m) for i, m in enumerate(mats)]
    B.obj["passants"] = [B.pion(x, y, 0) for x, y in [(41, .6), (42.2, -.5), (47, .3), (61, 1), (62, -1.6), (66, 3)]]
    # place d'aujourd'hui : fossé comblé et tracé rouge de la forteresse au sol
    o = B.mailles("place")
    o.boite(-ex, ex, -ey, ey, -.4, .02, B.SOL)
    B.obj["place"] = o.fin()
    trace = B.matiere("trace", (.8, .02, .035), .5, lueur=.25)
    o = B.mailles("trace")
    for x in CX:
        for s in (-1, 1):
            o.anneau(x, s * CY, R - .45, R + .2, .02, .14, 0, 2 * pi, trace)
    for i in range(3):
        a, b = CX[i] + 5.3, CX[i + 1] - 5.3
        for s in (-1, 1):
            o.boite(a, b, s * 13.1 - .33, s * 13.1 + .33, .02, .14, trace)
    for s in (-1, 1):
        o.boite(s * 28.7 - .33, s * 28.7 + .33, -6.2, 6.2, .02, .14, trace)
    B.obj["trace"] = o.fin()
    B.obj["aujourdhui"] = [B.pion(random.uniform(-45, 50), random.uniform(-34, 34), .02, random.choice([B.NOIR, B.IVOIRE, B.MARINE]))
                           for _ in range(46)]


def _assises(B, k, monter):
    """k : nombre d'assises en place (décimal). monter=True : elles tombent du ciel ; False : elles s'envolent."""
    for groupe in ("assises", "porte"):
        for i, ob in enumerate(B.obj[groupe]):
            if not ob:
                continue
            q = max(0, min(1, k - i))
            ob.hide_render = q <= 0
            base = (ASSISES[i] + ASSISES[i + 1]) / 2 if groupe == "porte" else 0
            ob.location.z = base + (1 - lisse(q)) * (38 if monter else 30)


def _lampes(B, f):
    for i, la in enumerate(B.obj["lampes"]):
        la.data.energy = (330 if i else 170) * f(i)


def etat(B, plan, u):
    """Place tous les objets pour l'avancement u (0 à 1) du plan. Renvoie les étiquettes [(texte, point 3D, côté)]."""
    ob = B.obj
    n = len(ASSISES) - 1
    _assises(B, n, True)
    for o in ob["porte"]:
        if o:
            o.location.x, o.location.y = TX, TY
            o.scale = (1, 1, 1)
    B.montrer(ob["chambres"], plan in (2, 3))
    B.montrer(ob["sept"], plan == 4)
    B.montrer(ob["passants"], plan in (0, 1))
    B.montrer([ob["place"], ob["trace"], *ob["aujourdhui"]], plan == 6)
    B.montrer([ob["eau"], ob["pont"], ob["cour"], ob["corps"]], plan != 6)
    ob["eau"].location.z = -4.6
    _lampes(B, lambda i: 0)
    B.soleil_vers((62, 0, -28), 4.2)
    e = []
    if plan == 0:                       # la forteresse se monte
        k = entre(1.2, n + .01, part(u, 0, .72))
        _assises(B, k, True)
        B.montrer(ob["corps"], k > 4)
        B.orbite((0, -2, 10), entre(268, 250, lisse(u)), entre(-52, -42, u), 122, 63)
    elif plan == 1:                     # tour d'horizon
        B.orbite((2, 0, 9), entre(215, 165, lisse(u)), entre(-42, -76, lisse(u)), entre(105, 48, lisse(u)), 60)
        if u > .36:
            e.append(("8 TOURS", (-9.17, -17, 20), "g"))
        if u > .52:
            e.append(("24 M DE HAUT", (27.5, -17, 24), "d"))
        if u > .74:
            e.append(("25 M DE FOSSÉ", (-20, -32, -4.6), "d"))
    elif plan == 2:                     # la tour s'ouvre, le fossé se vide
        ob["eau"].location.z = entre(-4.6, -7.75, part(u, 0, .5))
        for i, o in enumerate(ob["porte"]):
            if not o:
                continue
            q = part(u, .05 + .05 * (n - i), .30 + .05 * (n - i))
            o.location.y = TY - 15 * q
            o.location.z = (ASSISES[i] + ASSISES[i + 1]) / 2 + 5 * q
            s = 1 - q
            o.scale = (max(s, .001),) * 3
            o.hide_render = q > .985
        _lampes(B, lambda i: .55 * part(u, .3, .8))
        B.soleil_vers((entre(62, 50, u), 0, entre(-28, -40, u)), entre(4.2, 1.7, lisse(u)))
        B.camera(entre((22, -84, 24), (10, -39, 1.5), lisse(u)), entre((8, -11, 9), (9.6, -12, .5), lisse(u)), entre(58, 40, lisse(u)), avance=3)
        if u > .62:
            e.append(("3 M DE MUR", (TX + 4.6, TY - 2.0, -6.5), "d"))
    elif plan == 3:                     # du sommet au cachot, les chambres s'allument
        ob["eau"].location.z = -7.75
        B.montrer(ob["porte"], False)
        z = entre(16, -4.2, part(u, .05, .86))
        etage = [part(u, .02 + .11 * (5 - i), .12 + .11 * (5 - i)) for i in range(6)]
        _lampes(B, lambda i: .12 + 1.0 * etage[i])
        B.soleil_vers((50, 0, -40), 1.1)
        B.camera((TX + entre(4, -1, u), -39.5, max(z + 2.5, -3)), (TX, TY, z), entre(38, 52, lisse(u)), avance=2)
        if .2 < u < .6:
            e.append(("5 ÉTAGES", (TX + 2.2, TY, 9.2), "d"))
        if u > .72:
            e.append(("LE CACHOT", (TX + 1.4, TY + .6, -6.2), "d"))
    elif plan == 4:                     # les sept prisonniers
        for i, o in enumerate(ob["sept"]):
            q = part(u, .10 + .045 * i, .17 + .045 * i)
            o.scale = (max(q, .001),) * 3
            o.hide_render = q < .01
        B.soleil_vers((58, 0, 62), 3.4)
        B.camera((entre(80, 76.5, u), entre(-5, 2.5, lisse(u)), entre(2.6, 2.1, u)), (58, 0, entre(3.4, 2.6, u)), 31, avance=0)
        if .60 < u:
            e.append(("4 FAUSSAIRES", (61.5, -1.95, 1.9), "h"))
        if .74 < u:
            e.append(("2 FOUS", (61.5, 1.95, 1.9), "h"))
        if .86 < u:
            e.append(("1 NOBLE", (61.5, 3.9, .2), "b"))
    elif plan == 5:                     # démolition
        k = entre(n, .9, part(u, .12, .97))
        _assises(B, k, False)
        B.montrer(ob["corps"], k > 4.5)
        B.orbite((0, 0, entre(9, 3, u)), 185, entre(-58, -30, lisse(u)), entre(70, 95, u), 58)
    else:                               # aujourd'hui
        _assises(B, 0, True)
        B.soleil_vers((48, 0, -35), 4.6)
        B.orbite((0, 0, 0), entre(120, 60, lisse(u)), entre(-60, -88, lisse(u)), entre(95, 165, lisse(u)), 50, flou=.6)
        if u < .55:
            e.append(("TRACÉ AU SOL", (27.5, -17, 0), "d"))
    return e
