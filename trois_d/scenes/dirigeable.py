"""Santos-Dumont contourne la tour Eiffel en dirigeable, 1901 (ville et tour : appartement.py ; appareil : decor_dirigeable.py)."""
import math
import random

from . import appartement as V
from .. import decor_ciel as C
from .. import decor_dirigeable as D
from .. import decor_eiffel as T
from .. import decor_paris as P
from ..base import entre, lisse, part, pi

EPISODE = {
    "titre": "30 minutes pour contourner la tour Eiffel : il y arrive ?",
    "accroche": [("30 MINUTES", 1), ("POUR CONTOURNER LA TOUR", 0)],
    "phrases": [
        {"voix": "Contourner la tour Eiffel en ballon, en 30 minutes ?", "plan": 0, "rouge": ["eiffel", "30", "minutes"]},
        {"voix": "En 1901, une fortune est promise.", "plan": 1, "rouge": ["1901", "fortune"]},
        {"voix": "Santos-Dumont essaie… et finit dans un arbre !", "plan": 2, "rouge": ["arbre"]},
        {"voix": "Puis son ballon éclate sur un toit !", "plan": 3, "rouge": ["éclate", "toit"]},
        {"voix": "Il pend dans le vide ! Les pompiers le hissent.", "plan": 4, "rouge": ["vide", "pompiers"]},
        {"voix": "22 jours plus tard, il repart.", "plan": 5, "rouge": ["22", "jours", "repart"]},
        {"voix": "Il frôle la tour, à 50 mètres…", "plan": 6, "rouge": ["frôle", "50", "mètres"]},
        {"voix": "Mais son moteur faiblit ! Il le relance.", "plan": 7, "rouge": ["moteur", "faiblit"]},
        {"voix": "29 minutes 31 : ligne franchie !", "plan": 8, "rouge": ["29", "31", "ligne"]},
        {"voix": "Sauf qu'on attrape sa corde trop tard. Refusé !", "plan": 9, "rouge": ["trop", "tard", "refusé"]},
        {"voix": "Il gagne enfin… et donne tout, aux pauvres et à ses ouvriers.", "plan": 10, "rouge": ["donne", "tout", "pauvres"]},
        {"voix": "Toi, tu aurais tout donné ?", "plan": 11, "rouge": ["tout"]},
    ],
    "description": "En 1901, un prix de 100 000 francs attend le premier qui ira de Saint-Cloud à la tour Eiffel et retour en 30 minutes, en dirigeable. "
                   "Le 13 juillet, Alberto Santos-Dumont, Brésilien installé à Paris, finit dans un marronnier. Le 8 août, son ballon se vide et éclate sur un toit "
                   "du Trocadéro : les pompiers le remontent avec une corde. Il fait construire un nouvel appareil en 22 jours. Le 19 octobre, il contourne la tour, relance son moteur "
                   "qui faiblit et passe au-dessus des chronométreurs après 29 minutes et 31 secondes. Mais sa corde n'est saisie qu'à 30 minutes 40 : le prix est contesté. "
                   "Le 4 novembre, le jury vote en sa faveur, 13 voix contre 9. D'après ses mémoires, il a reçu 125 000 francs : 75 000 pour les pauvres de Paris, le reste pour ses employés. "
                   "Et toi, tu aurais tout donné ?\n\n"
                   "Animation 3D : la tour, l'enveloppe (33 mètres) et la quille (18 mètres) suivent leurs grandes dimensions ; les quartiers, l'hôtel, l'arbre, le terrain, la montre géante, "
                   "les distances et les altitudes sont schématiques.",
    "hashtags": ["#TourEiffel", "#SantosDumont", "#Paris", "#HistoireDeFrance", "#3D"],
    "sources": ["A. Santos-Dumont, My Airships (1904), chapitres XIII à XV : arbre du 13 juillet, accident du 8 août, 22 jours, moteur, temps, partage du prix : gutenberg.org/ebooks/42344",
                "Air Journal, « Le 4 novembre 1901 dans le ciel » (100 000 francs, 30 minutes, vote 13 contre 9) : air-journal.fr",
                "Smithsonian, Air & Space Magazine, « Alberto's Big Race » (refus puis vote du 4 novembre) : smithsonianmag.com",
                "The Spectator, 26 octobre 1901 (prix refusé, colère du public) : archive.spectator.co.uk"],
    "musique": "academia.mp3",
}

SX = 3000.0                             # Saint-Cloud : le terrain, loin de Paris
AX, AY = SX + 170, 40.0                 # le marronnier
HX, HY = 0.0, 505.0                     # la cour du Trocadéro, face à la tour
PMAX = 18.4                             # hauteur de la couronne de l'arbre
JOUR, SOIR = (1, .80, .58), (1, .66, .42)


def _marronnier(B):
    v = [B.mats["feuillage"], B.matiere("feuillage2", (.085, .19, .06), .95), B.matiere("feuillage3", (.17, .22, .05), .95)]
    rnd = random.Random(13)
    o = B.mailles("marronnier")
    o.anneau(AX, AY, 0, 1.0, 0, 8, 0, 2 * pi, B.BOIS, ro1=.6, seg=14)
    o.anneau(AX, AY, 0, .6, 8, 15, 0, 2 * pi, B.BOIS, ro1=.25, seg=12)
    for i in range(46):
        a, f = 2.4 * i, (i + .5) / 46
        z = entre(7.2, 16.0, f)
        d = 7.4 * math.sin(pi * (.22 + .70 * f)) * (.75 + .25 * (i % 3) / 2)
        x, y, t = AX + d * math.cos(a), AY + d * math.sin(a), rnd.uniform(1.9, 2.9) * (1 - .25 * f)
        T.poutre(o, (AX, AY, z - 2.5), (x, y, z), .13, B.BOIS)
        m = rnd.choice(v)
        pts = [[(x + t * math.cos(b) * math.cos(c) * q, y + t * math.cos(b) * math.sin(c) * q, z + .8 * t * math.sin(b) * q)
                for c in [2 * pi * j / 11 for j in range(11)] for q in [rnd.uniform(.82, 1.14)]] for b in [-pi / 2 + pi * i2 / 7 for i2 in range(8)]]
        for i2 in range(7):
            for j in range(11):
                o.face([pts[i2][j], pts[i2][(j + 1) % 11], pts[i2 + 1][(j + 1) % 11], pts[i2 + 1][j]], None, m)
    return o.fin()


def _hangar(B, x, y, l, p, h):
    """Grand hangar de toile et de bois, ouvert vers -y, tranché en rouge."""
    bois, toile = B.matiere("planches", (.27, .17, .09), .8, (.35, 40)), B.matiere("bache", (.55, .50, .42), .9)
    o = B.mailles("hangar")
    o.boite(x - l / 2, x + l / 2, y - p / 2 - 14, y + p / 2, .02, .065, bois)
    y0, y1 = y - p / 2, y + p / 2
    o.boite(x - l / 2, x + l / 2, y1 - .3, y1, 0, h, bois)
    for s in (-1, 1):
        a, b = sorted((x + s * l / 2, x + s * (l / 2 - .5)))
        o.boite(a, b, y0, y1, 0, h, bois)
        o.boite(a, b, y0 - .05, y0, 0, h, B.ROUGE)
        q = [(x + s * (l / 2 + .4), h - .2), (x, h + 4), (x, h + 4.6), (x + s * (l / 2 + .4), h + .4)]
        for (xa, za), (xb, zb), m in ((q[0], q[1], bois), (q[2], q[3], toile)):
            o.face([(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)], None, m)
        o.face([(a2, y0 - .03, z2) for a2, z2 in q], None, B.ROUGE)
    o.face([(x - l / 2, y1 - .2, h), (x + l / 2, y1 - .2, h), (x, y1 - .2, h + 4)], None, bois)
    for k in range(6):
        yy = y0 + .4 + k * (p - .8) / 5
        T.poutre(o, (x - l / 2, yy, h), (x + l / 2, yy, h), .14, B.BOIS)
        T.poutre(o, (x, yy, h), (x, yy, h + 4), .1, B.BOIS)
        for s in (-1, 1):
            T.poutre(o, (x + s * l / 4, yy, h), (x, yy, h + 3.2), .08, B.BOIS)
            T.poutre(o, (x + s * (l / 2 - .6), yy, 0), (x + s * (l / 2 - .6), yy, h), .14, B.BOIS)
    return o.fin()


def construire(B):
    random.seed(1901)
    B.cam.data.clip_end = 9000
    B.obj["bois_clair"] = B.matiere("bois_clair", (.50, .27, .11), .7)
    B.obj["ville"] = [o for o in V._ville(B) if not (abs(o.location.x) < 60 and 430 < o.location.y < 620)]
    for o in list(B.S.collection.objects):   # la place de l'hôtel : pas d'îlot
        if o.name.startswith("bloc") and abs(o.location.x) < 60 and 430 < o.location.y < 620:
            o.hide_render = True
    B.obj["tour"] = T.tour(B) + [T.sommet(B), T.cabine(B)]
    B.obj["nuages"] = C.nuages(B, [(-260, 420, 330, 46), (240, 330, 390, 52), (-420, -300, 360, 60), (420, -260, 300, 48), (60, -640, 400, 70), (-80, 700, 420, 60)])
    B.obj["nuages_sc"] = C.nuages(B, [(SX - 90, 190, 92, 24), (SX + 80, 230, 112, 30), (SX + 210, 150, 80, 20), (SX - 210, 120, 104, 26), (SX + 10, 300, 74, 24)], 5)
    for n in B.obj["nuages"] + B.obj["nuages_sc"]:
        n.visible_shadow = False
    # Saint-Cloud
    libre = lambda x, y: abs(x - SX) < 75 and -110 < y < 75 or math.hypot(x - AX, y - AY) < 14 or (abs(x - AX) < 26 and -70 < y < AY)
    foret = lambda x, y: y > 78 or x > SX + 95 or x < SX - 120
    B.obj["terrain"] = C.campagne(B, SX - 330, SX + 330, -200, 330, libre, foret, 1901)
    o = B.mailles("pelouse")
    herbe = B.matiere("herbe_sc", (.09, .17, .05), .95)
    o.boite(SX - 75, SX + 75, -110, 75, 0, .06, herbe)
    B.obj["terrain"].append(o.fin())
    B.obj["marronnier"] = _marronnier(B)
    B.obj["hangar"] = _hangar(B, SX, 44, 21, 44, 15)
    # l'hôtel : grande façade à gauche, maison basse à droite, la cour entre les deux
    im = P.immeuble(B, 30, 16)
    im.hide_render = True
    B.obj["hotel"] = [P.copie(B, im, (HX - 7, HY, 0), pi / 2), P.copie(B, im, (HX + 7, HY, -16), -pi / 2)]
    # l'appareil et son pilote
    B.obj["racine"], B.obj["pieces"] = D.dirigeable(B)
    B.obj["pilote"] = B.pion(0, 0, 0, B.ROUGE)
    B.obj["canotier"] = D.canotier(B)
    B.obj["corde"] = P.cable(B, B.matiere("corde", (.62, .50, .32), .9), .045)
    B.obj["corde2"] = P.cable(B, B.mats["corde"], .05)
    B.obj["montre"], B.obj["aiguille"] = D.montre(B)
    # jury, ouvriers, pompiers, pauvres, public
    forme = D.haut_de_forme(B)
    forme.hide_render = True
    B.obj["jury"] = [B.pion(0, 0, 0, B.NOIR) for _ in range(4)]
    B.obj["formes"] = [P.copie(B, forme, (0, 0, 0)) for _ in range(4)]
    B.obj["ouvriers"] = [B.pion(0, 0, 0, m) for m in (B.MARINE, B.IVOIRE, B.MARINE, B.IVOIRE)]
    B.obj["pauvres"] = [B.pion(0, 0, 0, m, t) for m, t in ((B.BOIS, 1.65), (B.IVOIRE, 1.55), (B.BOIS, 1.2), (B.NOIR, 1.7))]
    B.obj["pompiers"] = [B.pion(0, 0, 0, B.MARINE) for _ in range(3)]
    casque = B.mailles("casque")
    casque.anneau(0, 0, 0, .25, -.06, .06, 0, 2 * pi, B.LAITON, seg=20)
    casque.anneau(0, 0, 0, .24, .06, .20, 0, 2 * pi, B.LAITON, ro1=.10, seg=20)
    casque.boite(-.22, .22, -.03, .03, .1, .27, B.LAITON)
    c = casque.fin()
    c.hide_render = True
    B.obj["casques"] = [P.copie(B, c, (0, 0, 0)) for _ in range(3)]
    f1, f2 = P.foule(B, 70, 14, 9), P.foule(B, 60, 13, 4)
    B.obj["foule"] = [f1, f2] + [P.copie(B, f, (0, 0, 0)) for f in (f1, f2, f1, f2)]
    # l'or du prix : dix piles
    or_ = B.matiere("piece_or", (.95, .62, .16), .3, metal=.8, lueur=.12)
    B.obj["or"] = []
    for i in range(10):
        o, r = B.mailles("or"), random.Random(i)
        for dx, dy in ((0, 0), (.3, .1), (.12, -.27), (-.22, -.2), (-.2, .2)):
            for j in range(r.randint(9, 17)):
                a, b = r.uniform(-.015, .015), r.uniform(-.015, .015)
                o.anneau(dx + a, dy + b, 0, .13, .05 * j, .05 * j + .042, 0, 2 * pi, or_, seg=16)
        B.obj["or"].append(o.fin())
    # lambeaux de soie, bouffées de fumée
    r = random.Random(8)
    B.obj["lambeaux"] = []
    for i in range(26):
        o = B.mailles("lambeau")
        k = r.uniform(.35, 1.0)
        o.face([(-k, -.5 * k, 0), (.8 * k, -.7 * k, .2 * k), (k, .6 * k, -.1), (-.5 * k, .8 * k, .25 * k)], None, B.ROUGE if i % 3 == 0 else B.mats["soie"])
        B.obj["lambeaux"].append((o.fin(), [r.uniform(-1, 1) for _ in range(6)]))
    fumee = B.matiere("fumee", (.16, .16, .18), 1)
    B.obj["fumee"] = []
    for i in range(26):
        o = B.mailles("fumee")
        for t in range(6):
            t0, t1 = -pi / 2 + pi * t / 6, -pi / 2 + pi * (t + 1) / 6
            o.anneau(0, 0, 0, math.cos(t0) + 1e-3, math.sin(t0), math.sin(t1), 0, 2 * pi, fumee, ro1=math.cos(t1) + 1e-3, seg=14)
        B.obj["fumee"].append(o.fin(lisser=True))
    B.obj["lampe"] = B.lampe((0, 0, 0), 0, (1, .70, .42), .6)


def _pose(ob, x, y, z, rot=(0, 0, 0), k=1):
    ob.location, ob.rotation_euler, ob.scale, ob.hide_render = (x, y, z), rot, (k, k, k), False


def _vole(B, pos, cap, tangage=0, roulis=0, helice=0, pilote=(0, 0, 0), penche=0, montrer=("env", "suspentes", "quille", "helice")):
    """Pose l'appareil (cap en degrés, tangage > 0 : nez en l'air) et le pilote. Rend la fonction repère local → monde."""
    from mathutils import Euler, Vector
    ra = B.obj["racine"]
    e = Euler((roulis, -tangage, math.radians(cap)))
    ra.location, ra.rotation_euler = pos, e
    for n, p in B.obj["pieces"].items():
        p.hide_render = n not in montrer
    B.obj["pieces"]["helice"].rotation_euler = (helice, 0, 0)
    M = e.to_matrix()

    def monde(x, y, z):
        return tuple(M @ Vector((x, y, z)) + Vector(pos))
    if pilote:
        _pilote(B, *monde(*pilote), (0, penche, math.radians(cap)))
    return monde


def _pilote(B, x, y, z, rot=(0, 0, 0)):
    from mathutils import Euler, Vector
    _pose(B.obj["pilote"], x, y, z, rot)
    t = Euler(rot).to_matrix() @ Vector((0, 0, 1.62))
    _pose(B.obj["canotier"], x + t.x, y + t.y, z + t.z, rot)


def _cercle(a, r=60, z=287):
    """Point du tour de la tour (degrés), et le cap qui va avec."""
    t = math.radians(a)
    return (r * math.cos(t), r * math.sin(t), z), a + 90


def _jury(B, x, y, non=0):
    for i, (p, f) in enumerate(zip(B.obj["jury"], B.obj["formes"])):
        a = non * math.sin(i * 1.3 + non * 9)
        _pose(p, x + 1.05 * i, y + .35 * (i % 2), .06, (0, .22 * a, 0))
        _pose(f, x + 1.05 * i + .36 * a, y + .35 * (i % 2), 1.70, (0, .22 * a, 0))


def _montre(B, x, y, minutes, k=1.0, z=None, tourne=0):
    _pose(B.obj["montre"], x, y, .06 + 2.55 * k if z is None else z, (0, 0, tourne), k)
    B.obj["aiguille"].rotation_euler = (0, 2 * pi * minutes / 30, 0)
    B.obj["aiguille"].hide_render = False


def _foule(B, places, saute=0):
    for i, (f, (x, y, rot)) in enumerate(zip(B.obj["foule"], places)):
        _pose(f, x, y, .06 + abs(math.sin(saute * 9 + i)) * .35 * (saute > 0), (0, 0, rot))


def etat(B, plan, u):
    ob = B.obj
    k = lisse(u)
    paris = plan in (0, 3, 4, 6, 7, 11)
    B.montrer(ob["ville"] + ob["tour"] + ob["nuages"], paris)
    B.montrer(ob["hotel"], plan in (3, 4))
    B.montrer(ob["terrain"] + ob["nuages_sc"], not paris)
    B.montrer([ob["marronnier"]], not paris)
    B.montrer([ob["hangar"]], plan in (5,))
    B.montrer([ob[c] for c in ("pilote", "canotier", "corde", "corde2", "montre", "aiguille")], False)
    B.montrer(ob["jury"] + ob["formes"] + ob["ouvriers"] + ob["pauvres"] + ob["pompiers"] + ob["casques"] + ob["foule"] + ob["or"] + ob["fumee"], False)
    B.montrer([x for x, _ in ob["lambeaux"]], False)
    ob["pieces"]["env"].scale = (1, 1, 1)
    ob["pieces"]["env"].location = ob["pieces"]["toile"].location = (D.EX, 0, D.EZ)
    ob["pieces"]["toile"].rotation_euler, ob["pieces"]["toile"].scale = (0, 0, 0), (1, 1, 1)
    ob["pieces"]["suspentes"].scale = (1, 1, 1)
    ob["lampe"].data.energy = 0
    B.soleil.data.color = SOIR if paris else JOUR
    B.soleil_vers((58, 0, -34), 3.4)
    if plan in (1, 8, 9, 10):            # le ventre du ballon, éclairé depuis la pelouse
        _pose(ob["lampe"], SX - 7, -24, 7)
        ob["lampe"].data.energy = 9000
    e = []
    if plan in (0, 11):                  # le pilote dans sa nacelle, puis l'appareil entier devant la tour ; à la fin, l'inverse
        q = u if plan == 0 else 1 - u
        a = math.radians(-62)            # la tour est derrière lui, dans l'axe du regard
        c = a + pi / 4
        av = entre(-6, 6, q)
        pos = (64 * math.cos(a) + av * math.cos(c), 64 * math.sin(a) + av * math.sin(c), 268 + .8 * math.sin(q * 5))
        m = _vole(B, pos, math.degrees(c), .03 * math.sin(q * 6), -.05, q * 70, penche=.05 * math.sin(q * 9))
        kk = lisse(q)
        B.camera(m(entre(4.0, 27, kk), entre(-4.4, -33, kk), entre(2.0, 1.5, kk)), m(entre(-.5, -3, kk), 0, entre(1.7, 6.2, kk)), entre(29, 29, kk), flou=.15 * (1 - kk))
    elif plan == 1:                      # le départ : la montre, le jury, l'or
        t = part(u, .15, 1)
        m = _vole(B, (SX + 3.4, 6 + 3 * t, .5 + 4.5 * t * t), -78, .05 * t, 0, u * 90, pilote=(0, 0, .2))
        _jury(B, SX - 3.3, -9.2)
        _montre(B, SX - 2.6, -6.6, 1.2 * u, .95)
        for i, o in enumerate(ob["or"][:7]):
            _pose(o, SX + 1.0 + .72 * (i % 4) + .3 * (i // 4), -10.2 + .62 * (i // 4), .06, (0, 0, i), 1.15)
        _foule(B, ((SX - 24, 22, 0), (SX - 9, 28, 1), (SX + 8, 30, 0), (SX + 23, 24, 2)))
        B.camera((SX + entre(.2, 1.6, k), entre(-19, -22.5, k), entre(1.5, 2.6, k)), (SX + .4, -4, entre(2.5, 4.2, k)), entre(33, 29, k), flou=.2)
        if u > .30:
            e.append(("100 000 FRANCS", (SX + 2.1, -10.0, 1.1), "h"))
    elif plan == 2:                      # le marronnier
        t = min(1, u / .42) ** 2
        z = entre(34, PMAX, t) + .5 * math.sin(max(0, u - .42) * 40) * math.exp(-max(0, u - .42) * 9)
        m = _vole(B, (AX + entre(5, 1.5, t), AY - 1.5, z), 200, entre(-.02, -.20, t), entre(0, .16, t), min(u, .3) * 60, penche=.10 * math.sin(u * 22) * (u > .4))
        B.camera((AX - entre(13, 7.5, k), AY - entre(27, 15.5, k), entre(15, 18.6, k)), (AX + entre(2.5, .9, k), AY - 1, entre(23.5, 20.0, k)), entre(25, 27, k), flou=.1)
        if u > .5:
            e.append(("13 JUILLET 1901", m(0, 0, 1.0), "b"))
    elif plan == 3:                      # le nez crève sur le toit de l'hôtel
        choc = .40
        t = min(1, u / choc)
        eclate = u > choc
        v = max(0, u - choc)
        pos = (HX + entre(19, 5.2, t), HY - 1, entre(30, 16.4, t * t) - 2.4 * part(u, choc, .8))
        m = _vole(B, pos, 180, entre(.02, .20, t) + .30 * part(u, choc, 1), 0, u * 40 * (u < .2) + 8, penche=.16 * math.sin(u * 24),
                  montrer=("toile", "quille", "helice") if eclate else ("env", "suspentes", "quille", "helice"))
        if eclate:
            ob["pieces"]["toile"].scale = (1, 1, entre(1.6, .8, part(u, choc, .8)))
            ob["pieces"]["toile"].location.z = D.EZ - 2.2 * part(u, choc, .9)
        else:                            # le ballon se vide déjà : il s'affaisse
            ob["pieces"]["env"].scale = (1, .92, .82)
        nez = (HX - 6.5, HY - 1, 27.5)
        for l, r in ob["lambeaux"]:
            if eclate:
                w = v * 1.9
                _pose(l, nez[0] + r[0] * 13 * w + r[3], nez[1] + r[1] * 11 * w + r[4], nez[2] + (6 + 7 * r[2]) * w - 9 * w * w, (r[3] * 9 * w, r[4] * 9 * w, r[5] * 6), 1)
        B.camera((HX + entre(9, 3, k), HY + entre(38, 27, k), entre(29, 30, k)), (HX + entre(5, -1.2, k), HY - 1, entre(26, 23.5, k)), 25, flou=.05)
        if u > .5:
            e.append(("AU TROCADÉRO", (HX - 7, HY + 6, 23), "b"))
    elif plan == 4:                      # suspendu dans la cour, puis hissé
        m = _vole(B, (HX - 3.0, HY + 1, 19.0), 180, math.radians(45), 0, .6, pilote=None, montrer=("toile", "quille", "helice"))
        ob["pieces"]["toile"].location = (D.EX + 5, 3.2, 5.2)
        ob["pieces"]["toile"].rotation_euler = (0, .30, 0)
        ob["pieces"]["toile"].scale = (.62, .75, .6)
        h = part(u, .52, 1)
        bal = .10 * math.sin(u * 13)
        x, y = entre(HX - 3.0, HX - 5.6, h), entre(HY + 1, HY + 3.5, h) + .6 * (h > 0)
        z = entre(19.0, 24.2, h)
        _pilote(B, x + bal, y, z, (0, bal, pi))
        for i, (p, c) in enumerate(zip(ob["pompiers"], ob["casques"])):
            px, py = HX - 8.7 - .25 * (i % 2), HY + 2.4 + 1.15 * i
            tire = .10 * math.sin(u * 26 + i) * (u > .5)
            _pose(p, px, py, 25.9, (0, tire, 0))
            _pose(c, px + 1.62 * math.sin(tire), py, 25.9 + 1.62 * math.cos(tire), (0, tire, 0))
        v = part(u, .10, .42)
        if v > .02:
            a = (HX - 8.4, HY + 3.5, 26.9)
            P.tendre(ob["corde2"], a, tuple(entre(p, q, v) for p, q in zip(a, (x + bal, y, z + 1.3))))
        _pose(ob["lampe"], HX + 3, HY + 12, 25)
        ob["lampe"].data.energy = 2600
        B.camera((HX + entre(1.0, 1.6, k), HY + entre(14, 14, k), entre(25.5, 28.5, k)), (HX + entre(-2.4, -6.0, k), HY + 1, entre(20.6, 24.4, k)), entre(27, 27, k), flou=.12)
        if u < .5:
            e.append(("8 AOÛT 1901", (x + bal, y, z + .6), "d"))
    elif plan == 5:                      # le nouvel appareil se gonfle dans son hangar
        g = part(u, 0, .72)
        ob["pieces"]["env"].scale = (entre(.80, 1, g), entre(.22, 1, g), entre(.12, 1, g))
        ob["pieces"]["env"].location.z = entre(5.4, D.EZ, g)
        ob["pieces"]["suspentes"].scale = (1, 1, max(.05, (ob["pieces"]["env"].location.z - 1.25 * ob["pieces"]["env"].scale[2] * .2 - 1) / (D.EZ - 1.25)))
        m = _vole(B, (SX, 33, .7), -90, 0, 0, max(0, u - .6) * 60, pilote=None)
        B.montrer(ob["pieces"]["suspentes"], g > .55)
        _pilote(B, SX + entre(4.2, 1.9, part(u, .1, .8)), 27.6, .06, (0, .05 * math.sin(u * 25), 0))
        for i, (p, (x, y)) in enumerate(zip(ob["ouvriers"], ((-2.2, 29.5), (2.3, 34), (-2.4, 35.5), (-4.4, 26.5)))):
            _pose(p, SX + x, y, .06, (.09 * math.sin(u * 22 + i), 0, 0))
        _pose(ob["lampe"], SX - 5, 24, 9)
        ob["lampe"].data.energy = 4200
        B.soleil_vers((50, 0, 24), 3.4)
        B.camera((SX + entre(5.2, 4.6, k), entre(18.5, 11.5, k), entre(2.2, 2.6, k)), (SX + .3, 32, entre(3.6, 5.6, k)), entre(27, 24, k), flou=.15)
        if u > .58:
            e.append(("33 MÈTRES DE LONG", (SX + .3, 26.5, 10.5), "h"))
    elif plan == 6:                      # il frôle la pointe
        a = entre(-108, -52, u)
        pos, cap = _cercle(a, 46, 291)
        m = _vole(B, pos, cap, .02, -.10, u * 60)
        B.camera((entre(22, 34, k), entre(-80, -86, k), entre(322, 315, k)), (entre(-5, 9, k), entre(-34, -26, k), entre(291, 292, k)), entre(30, 33, k), flou=.05)
        if u > .30:
            e.append(("À 50 MÈTRES", (0, 0, 306), "d"))
    elif plan == 7:                      # le moteur tousse, l'appareil pique, puis repart
        panne = part(u, .05, .22) * (1 - part(u, .62, .76))
        ang = 40 * min(u, .2) + 6 * u + 75 * max(0, u - .66)
        m = _vole(B, (-300 - 26 * u, -150 - 13 * u, 236 - 9 * part(u, .1, .62) + 8 * part(u, .7, 1)), 206.6,
                  -.14 * panne + .16 * part(u, .72, .95), .03 * math.sin(u * 20) * panne, ang,
                  pilote=(entre(.12, -.22, part(u, .28, .42)), 0, 0), penche=-.30 * part(u, .28, .45) * (1 - part(u, .74, .88)))
        for i, f in enumerate(ob["fumee"]):
            v = u * 2.4 - i * .055
            if 0 < v < 1.0 and u < .8:
                _pose(f, *m(-5.1 - 4.5 * v + .25 * math.sin(i * 5), (.15 + .5 * v) * math.sin(i * 2), 1.9 + 3.0 * v + .3 * math.cos(i * 3)), k=.13 + .55 * v)
        B.camera(m(entre(6.6, 5.0, k), entre(-3.9, -5.4, k), entre(2.7, 2.6, k)), m(entre(-2.4, -2.2, k), 0, entre(1.5, 1.6, k)), entre(29, 28, k), flou=.1)
        if .10 < u < .62:
            e.append(("LE MOTEUR", m(-5.1, 0, 1.8), "h"))
    elif plan == 8:                      # au-dessus des chronométreurs
        t = u
        m = _vole(B, (SX + entre(12.5, 4.0, t), entre(22, 3, t), entre(11.0, 9.0, t)), -122, .02, 0, u * 90, pilote=(0, 0, .3), penche=.08 * math.sin(u * 20))
        n = m(5.8, 0, 1)
        P.tendre(ob["corde"], n, (n[0] + 2.2, n[1] + 3.5, 2.6))
        _jury(B, SX - 3.4, -9.4)
        _montre(B, SX - .1, -8.2, entre(28.9, 29.52, min(1, u * 2)), .85)
        _foule(B, ((SX - 13, 5, 0), (SX + 14, 5, 1), (SX - 14, 20, 0), (SX + 15, 20, 2), (SX - 28, 12, 1), (SX + 29, 12, 0)), .01 + u)
        B.camera((SX + entre(1.4, .4, k), entre(-20.5, -19.5, k), entre(1.3, 1.6, k)), (SX + .3, -4, entre(6.2, 6.0, k)), 25, flou=.1)
        if u > .30:
            e.append(("29 MIN 31 S", (SX + .9, -8.4, 3.0), "d"))
    elif plan == 9:                      # la corde saisie trop tard
        t = part(u, 0, .7)
        m = _vole(B, (SX + entre(5.6, 3.9, t), entre(8, 4.4, t), entre(8.0, 4.4, t)), -122, .04, .03 * math.sin(u * 8), u * 30, pilote=(0, 0, .3), penche=.10 * math.sin(u * 14))
        y0 = -4.4
        P.tendre(ob["corde"], m(5.8, 0, 1), (SX + 2.0, y0, 1.15 + 1.6 * (1 - part(u, .1, .4))))
        for i, p in enumerate(ob["ouvriers"]):
            v = part(u, .0, .42)
            _pose(p, SX + entre(6 + i, 2.35 + .9 * (i // 2), v), y0 + .1 + .8 * (i % 2) - .1 * i, .06, (0, .16 * v, 0))
        mi = entre(29.6, 30.67, part(u, .05, .62))
        _montre(B, SX - 1.7, -7.6, mi, .95)
        _jury(B, SX - 3.9, -9.8, part(u, .62, .9))
        _foule(B, ((SX - 13, 16, 0), (SX + 16, 16, 1), (SX - 14, 31, 0), (SX + 15, 31, 2)))
        B.camera((SX + entre(1.6, -.6, k), entre(-20.5, -18.5, k), entre(2.2, 2.5, k)), (SX + entre(.4, -.3, k), -4, entre(5.2, 4.1, k)), entre(26, 28, k), flou=.12)
        if u > .55:
            e.append(("30 MIN 40 S", (SX - 1.3, -7.8, 4.1), "d"))
    else:                                # il partage tout
        m = _vole(B, (SX, 9, .7), -90, 0, 0, .5, pilote=None)
        _pilote(B, SX, -8.0, .06, (0, .07 * math.sin(u * 14), 0))
        for i, o in enumerate(ob["or"]):
            s = -1 if i < 6 else 1       # 6 piles pour les pauvres, 4 pour les ouvriers
            j = i if i < 6 else i - 6
            v = part(u, .30 + .035 * i, .55 + .035 * i)
            dep = (SX - 1.35 + .62 * (i % 5), -10.1 + .62 * (i // 5))
            arr = (SX + s * (1.35 + .60 * (j % 3)), -10.3 + .6 * (j // 3))
            _pose(o, entre(dep[0], arr[0], v), entre(dep[1], arr[1], v), .06 + .5 * math.sin(pi * v), (0, 0, i))
        for i, p in enumerate(ob["pauvres"]):
            v = part(u, .30 + .05 * i, .62 + .05 * i)
            _pose(p, SX - entre(6.5, 1.7, v) - .62 * i, -8.6 + .75 * (i % 2), .06, (0, .05 * math.sin(u * 30 + i), 0))
        for i, p in enumerate(ob["ouvriers"][:3]):
            v = part(u, .45 + .05 * i, .75 + .05 * i)
            _pose(p, SX + entre(6.5, 1.7, v) + .7 * i, -8.6 + .75 * (i % 2), .06, (0, .05 * math.sin(u * 28 + i), 0))
        _foule(B, ((SX - 15, 14, 0), (SX + 15, 14, 1), (SX - 14, 29, 0), (SX + 15, 29, 2)))
        B.camera((SX + entre(-2.2, .3, k), entre(-16.5, -19.2, k), entre(2.5, 3.3, k)), (SX, -7, entre(1.0, .9, k)), entre(33, 31, k), flou=.2)
        if u > .55:
            e.append(("LES PAUVRES", (SX - 2.35, -8.6, 1.9), "h"))
        if u > .72:
            e.append(("SES OUVRIERS", (SX + 2.6, -8.6, 1.75), "h"))
    return e
