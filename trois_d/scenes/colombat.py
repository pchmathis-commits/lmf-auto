"""Enfermé au Mont-Saint-Michel : l'évasion d'Édouard Colombat, juin 1835 (cellule, souterrain et rempart schématiques)."""
import math
import random

from ..base import entre, lisse, part, pi
from .. import decor_mont as M
from .. import decor_paris as P
from ..decor_eiffel import poutre

EPISODE = {
    "titre": "Enfermé au Mont-Saint-Michel : comment tu sors ?",
    "accroche": [("TU ES ENFERMÉ", 1), ("AU MONT-SAINT-MICHEL", 0)],
    "phrases": [
        {"voix": "Tu es enfermé au Mont-Saint-Michel. Comment tu sors ?", "plan": 0, "rouge": ["enfermé", "sors"]},
        {"voix": "Oui, c'était une prison : 14 000 détenus.", "plan": 1, "rouge": ["prison", "14", "000"]},
        {"voix": "En 1834, après un incendie, Colombat ramasse… un clou.", "plan": 2, "rouge": ["incendie", "clou"]},
        {"voix": "Avec ce clou, il creuse sept mois sous sa cellule.", "plan": 3, "rouge": ["sept", "mois"]},
        {"voix": "À 6 mètres, un souterrain… et des ossements, raconte-t-il.", "plan": 4, "rouge": ["souterrain", "ossements"]},
        {"voix": "Au bout, il perce le mur. Derrière : le vide !", "plan": 5, "rouge": ["perce", "vide"]},
        {"voix": "Une nuit d'orage, il se laisse glisser sur une corde.", "plan": 6, "rouge": ["orage", "corde"]},
        {"voix": "Mais en bas : les sables mouvants, et la mer qui revient.", "plan": 7, "rouge": ["sables", "mouvants", "mer"]},
        {"voix": "Un coup de canon : l'alerte ! Trop tard, il est libre.", "plan": 8, "rouge": ["canon", "libre"]},
        {"voix": "Et toi, tu aurais creusé ?", "plan": 9, "rouge": ["creusé"]},
    ],
    "description": "De la Révolution à 1863, le Mont-Saint-Michel a été une prison : environ 14 000 détenus y sont passés. "
                   "Après l'incendie d'octobre 1834, Édouard Colombat, prisonnier d'État, ramasse un clou dans les décombres. Il gratte les joints d'une dalle, "
                   "creuse pendant environ sept mois et finit, selon son récit, par tomber sur un souterrain. En juin 1835, une nuit d'orage, il accroche une corde "
                   "à la poulie par laquelle on montait les vivres et rejoint la côte à travers la baie. Il a publié ses Souvenirs d'un prisonnier d'État. "
                   "Et toi, tu aurais creusé ?\n\n"
                   "Animation 3D : le rocher et l'abbaye suivent leurs grandes dimensions, tels qu'ils étaient avant la flèche actuelle (1897). "
                   "Le bourg, la cellule, le souterrain et le rempart sont schématiques.",
    "hashtags": ["#MontSaintMichel", "#Évasion", "#HistoireDeFrance", "#Normandie", "#3D"],
    "sources": ["Clou, mur percé, tourelle du Nord, poulie des vivres, corde : É. Dupont, Les prisons du Mont-Saint-Michel, le-mont-saint-michel.org/prison15.htm",
                "Récit d'origine : É. Colombat, Souvenirs d'un prisonnier d'État, Caen, Hardel (gallica.bnf.fr, bpt6k56539085)",
                "Sept mois, 6 mètres, souterrain, ossements, orage, coup de canon : La Libre, 20 septembre 2026 ; Alliance française de Sacramento, Partie II",
                "Prison jusqu'en 1863, 14 000 détenus, église à 78 m : Wikipédia, Abbaye du Mont-Saint-Michel"],
    "musique": "thriller.mp3",
}

NUIT, JOUR = (.50, .66, 1), (1, .77, .53)
CX0, CX1, CY0, CY1, CZ, CH = M.CEL
CX = (CX0 + CX1) / 2
KX = 2600.0                            # la coupe : cellule, puits, souterrain, rempart (loin du Mont)
SF = -8.6                               # sol du souterrain
ZB = -27.0                             # le sable, sous la coupe
VIDES = [(-3.2, 3.2, 0, 3.1), (-.75, .75, -6.0, 0), (-1.5, 13, SF, -6.0), (13, 14.4, SF + .1, -6.2)]    # x0, x1, z0, z1
FX = -2600.0                           # les ruines de l'incendie


def _coupe(B):
    """Bloc de rocher tranché à y = 0 (rouge), creusé des VIDES, bordé à droite par le rempart."""
    roc, roc2 = B.mats["roc1"], B.mats["roc0"]
    mur = B.mats["granit_mont"]
    xs = sorted({-4.5, 14.4} | {v for a in VIDES for v in a[:2]})
    zs = sorted({ZB, 7.5} | {v for a in VIDES for v in a[2:]})

    def vide(x, z):
        return any(a < x < b and c < z < d for a, b, c, d in VIDES)
    tranche = B.matiere("coupe_pierre", (.60, .018, .03), .5, (1.5, .62))      # le rouge signature, avec les joints des pierres
    o = B.mailles("coupe")
    prof = 3.4
    for i, (xa, xb) in enumerate(zip(xs, xs[1:])):
        for j, (za, zb) in enumerate(zip(zs, zs[1:])):
            xm, zm = (xa + xb) / 2, (za + zb) / 2
            A, C, D, E = KX + xa, KX + xb, za, zb
            if not vide(xm, zm):
                o.face([(A, 0, D), (C, 0, D), (C, 0, E), (A, 0, E)], [(xa, za), (xb, za), (xb, zb), (xa, zb)], tranche)
                continue
            m = mur if zm > 0 else roc
            o.face([(A, prof, D), (C, prof, D), (C, prof, E), (A, prof, E)], [(xa, za), (xb, za), (xb, zb), (xa, zb)], m)
            if not vide(xm, za - .01):
                o.face([(A, 0, D), (C, 0, D), (C, prof, D), (A, prof, D)], [(xa, 0), (xb, 0), (xb, prof), (xa, prof)], B.DALLE if zm > 0 else roc2)
            if not vide(xm, zb + .01):
                o.face([(A, prof, E), (C, prof, E), (C, 0, E), (A, 0, E)], [(xa, 0), (xb, 0), (xb, prof), (xa, prof)], m)
            if not vide(xa - .01, zm):
                o.face([(A, 0, D), (A, prof, D), (A, prof, E), (A, 0, E)], [(0, za), (prof, za), (prof, zb), (0, zb)], m)
            if not vide(xb + .01, zm) and xb < 14.3:
                o.face([(C, prof, D), (C, 0, D), (C, 0, E), (C, prof, E)], [(0, za), (prof, za), (prof, zb), (0, zb)], m)
    o.face([(KX - 4.5, 60, ZB), (KX - 4.5, 0, ZB), (KX - 4.5, 0, 7.5), (KX - 4.5, 60, 7.5)], [(60, ZB), (0, ZB), (0, 7.5), (60, 7.5)], mur)
    # le rempart, vu du dehors (percé à la sortie du souterrain)
    X = KX + 14.4
    for ya, yb, za, zb in ((0, prof, ZB, SF + .1), (0, prof, -6.2, 7.5), (prof, 60, ZB, 7.5)):
        o.face([(X, ya, za), (X, yb, za), (X, yb, zb), (X, ya, zb)], [(ya, za), (yb, za), (yb, zb), (ya, zb)], mur)
    o.boite(KX - 4.5, X + .5, 0, 60, 7.5, 8, B.DALLE)
    o.face([(KX - 4.5, -.01, 7.5), (X + .5, -.01, 7.5), (X + .5, -.01, 8), (KX - 4.5, -.01, 8)], None, B.ROUGE)
    for k in range(30):
        o.boite(X - .5, X + .5, .3 + 2 * k, 1.5 + 2 * k, 8, 9.3, mur)
    for y in (14, 34):                   # contreforts
        o.boite(X, X + 1.6, y, y + 2.4, ZB, 3, mur)
    for y, z in ((8, 1), (20, -5), (27, 1), (10, -14)):
        o.boite(X - .02, X + .04, y, y + .8, z, z + 1.6, B.mats["fenetre_mont"])
    # sable et rochers au pied
    sable = B.mats["greve"]
    o.boite(KX - 400, KX + 700, -500, 700, ZB - 4, ZB, sable)
    r = random.Random(5)
    for _ in range(46):
        x, y, t = X + r.uniform(.2, 5) ** 1.1, r.uniform(-6, 40), r.uniform(.5, 1.7)
        pts = [(x + t * math.cos(a) * r.uniform(.7, 1.2), y + t * math.sin(a) * r.uniform(.7, 1.2), ZB) for a in [2 * pi * i / 7 for i in range(7)]]
        for i in range(7):
            o.face([pts[i], pts[(i + 1) % 7], (x, y, ZB + t * .9)], None, roc if i % 2 else roc2)
    # cellule : paillasse, porte ferrée, soupirail, dalle déplacée
    def b(x0, x1, y0, y1, z0, z1, m):
        o.boite(KX + x0, KX + x1, y0, y1, z0, z1, m)
    b(-3.0, -1.1, 1.9, 3.1, 0, .4, B.BOIS)
    b(-2.95, -1.15, 1.95, 3.05, .4, .56, B.IVOIRE)
    b(1.7, 2.8, 3.25, 3.4, 0, 2.15, B.BOIS)
    for k in range(3):
        b(1.65, 2.85, 3.2, 3.26, .3 + .7 * k, .42 + .7 * k, B.NOIR)
    b(-.3, .7, 3.3, 3.4, 1.8, 2.7, B.MARINE)
    for k in range(4):
        b(-.2 + .25 * k, -.14 + .25 * k, 3.2, 3.26, 1.75, 2.75, B.ACIER)
    return o.fin()


def _os(B):
    o = B.mailles("ossements")
    r = random.Random(8)
    m = B.matiere("os", (.70, .64, .50), .7)
    for i in range(30):
        x, y, z = KX + r.uniform(3.2, 9.8), r.uniform(1.5, 3.1), SF + .05 + r.uniform(0, .22)
        a, l = r.uniform(0, pi), r.uniform(.18, .32)
        d = (l * math.cos(a), l * math.sin(a), r.uniform(-.05, .1))
        poutre(o, (x - d[0], y - d[1], z), (x + d[0], y + d[1], z + d[2]), .035, m)
        for s in (-1, 1):
            o.boite(x + s * d[0] - .06, x + s * d[0] + .06, y + s * d[1] - .06, y + s * d[1] + .06, z - .05, z + .07, m)
    for x, y, z in ((4.6, 1.6, SF + .28), (6.4, 1.9, SF + .3), (6.9, 1.7, SF + .28), (6.65, 1.85, SF + .58), (8.8, 1.6, SF + .28)):
        X = KX + x
        for i in range(7):
            t0, t1 = -pi / 2 + pi * i / 7, -pi / 2 + pi * (i + 1) / 7
            o.anneau(X, y, 0, .24 * math.cos(t0) + 1e-3, z + .24 * math.sin(t0), z + .24 * math.sin(t1), 0, 2 * pi, m, ro1=.24 * math.cos(t1) + 1e-3, seg=16)
        o.boite(X - .13, X + .13, y - .22, y + .05, z - .30, z - .08, m)
        for s in (-1, 1):
            o.boite(X + s * .09 - .055, X + s * .09 + .055, y - .245, y - .15, z - .05, z + .06, B.NOIR)
    return o.fin()


def _clou(B, k=1.0):
    """Clou forgé, pointe en bas, agrandi pour être lisible."""
    o = B.mailles("clou")
    m = B.matiere("fer_clou", (.55, .50, .44), .35, metal=.8, lueur=.05)
    o.anneau(0, 0, 0, .012 * k, 0, .55 * k, 0, 2 * pi, m, ro1=.045 * k, seg=4)
    o.anneau(0, 0, 0, .11 * k, .55 * k, .60 * k, 0, 2 * pi, m, seg=8)
    o.anneau(0, 0, 0, .11 * k, .60 * k, .66 * k, 0, 2 * pi, m, ro1=.03 * k, seg=8)
    return o.fin()


def _ruines(B):
    """Église après l'incendie : dallage noirci, poutres calcinées, piliers, braises."""
    cendre = B.matiere("cendre", (.055, .05, .048), .95)
    brule = B.matiere("brule", (.03, .022, .018), .9)
    braise = B.matiere("braise", (1, .20, .03), lueur=7)
    pierre = B.mats["granit_clair"]
    r = random.Random(1834)
    o = B.mailles("ruines")
    o.boite(FX - 30, FX + 30, -20, 26, -.5, 0, B.matiere("dallage", (.16, .135, .115), .8, (1.6, 1.6)))
    for i in range(5):
        for s in (-1, 1):
            x = FX - 16 + 8 * i
            y = 9 if s > 0 else 17
            o.anneau(x, y, 0, 1.0, 0, 9, 0, 2 * pi, pierre, seg=14)
            o.boite(x - 1.3, x + 1.3, y - 1.3, y + 1.3, 9, 9.7, pierre)
    for i in range(4):                   # arcades
        x0 = FX - 16 + 8 * i
        for y in (9, 17):
            for k in range(10):
                a, b = pi * k / 10, pi * (k + 1) / 10
                q = [(x0 + 4 - 3 * math.cos(a), 9.7 + 3 * math.sin(a)), (x0 + 4 - 3 * math.cos(b), 9.7 + 3 * math.sin(b)),
                     (x0 + 4 - 4 * math.cos(b), 9.7 + 4.4 * math.sin(b)), (x0 + 4 - 4 * math.cos(a), 9.7 + 4.4 * math.sin(a))]
                for yy, sens in ((y - .8, 1), (y + .8, -1)):
                    f = [(p, yy, z) for p, z in q]
                    o.face(f if sens > 0 else f[::-1], None, pierre)
                o.face([(q[0][0], y - .8, q[0][1]), (q[0][0], y + .8, q[0][1]), (q[1][0], y + .8, q[1][1]), (q[1][0], y - .8, q[1][1])], None, pierre)
                o.face([(q[2][0], y - .8, q[2][1]), (q[2][0], y + .8, q[2][1]), (q[3][0], y + .8, q[3][1]), (q[3][0], y - .8, q[3][1])], None, pierre)
    for i in range(34):                  # charpente tombée
        x, y = FX + r.uniform(-12, 12), r.uniform(2.2, 15)
        a, l, h = r.uniform(0, pi), r.uniform(1.5, 4.5), r.uniform(.2, 2.6)
        poutre(o, (x - l * math.cos(a), y - l * math.sin(a), .1), (x + l * math.cos(a), y + l * math.sin(a), h), .17, brule)
        if i % 2:
            poutre(o, (x + .2 * l * math.cos(a), y + .2 * l * math.sin(a), .05 + h * .62), (x + .5 * l * math.cos(a), y + .5 * l * math.sin(a), .05 + h * .78), .15, braise)
    for i in range(60):                  # tas de cendres et braises
        x, y, t = FX + r.uniform(-10, 10), r.uniform(-3, 13), r.uniform(.15, .7)
        if math.hypot(x - FX - .4, y + 1) < 1.5:
            continue
        o.anneau(x, y, 0, t, 0, t * .5, 0, 2 * pi, cendre, ro1=t * .3, seg=9)
        if r.random() < .4:
            o.boite(x - .08, x + .08, y - t - .1, y - t + .04, 0, .1, braise)
    return o.fin()


def construire(B):
    random.seed(1835)
    B.cam.data.clip_end = 9000
    B.obj["mont"] = M.mont(B)
    B.obj["sol"], B.obj["mer"] = M.greve(B)
    # la même abbaye couronne la coupe
    ab = P.copie(B, B.obj["mont"][1], (KX - 38, 62, -40), .5)
    B.obj["coupe"] = [_coupe(B), _os(B), ab]
    B.obj["ruines"] = [_ruines(B)]
    B.obj["toi"] = B.pion(0, 0, 0, B.ROUGE)
    B.obj["compagnons"] = [B.pion(0, 0, 0, m) for m in (B.IVOIRE, B.MARINE)]
    B.obj["clou"], B.obj["petit_clou"] = _clou(B, 1.0), _clou(B, .75)
    # file de détenus sur la grève
    B.obj["file"] = []
    pm = B.mailles("detenu")
    P.petit_pion(pm, 0, 0, 0, B.IVOIRE, seg=12)
    pn = B.mailles("gardien")
    P.petit_pion(pn, 0, 0, 0, B.NOIR, seg=12)
    pm, pn = pm.fin(), pn.fin()
    pm.hide_render = pn.hide_render = True
    for i in range(150):
        for s in (0, 1):
            B.obj["file"].append((P.copie(B, pm, (0, 0, 0)), i, s))
        if i % 5 == 0:
            B.obj["file"].append((P.copie(B, pn, (0, 0, 0)), i, 2.4))
    # bouchon de roche du puits, dalle, pierres du mur
    o = B.mailles("bouchon", (KX, 0, -6.0))
    o.boite(KX - .75, KX + .75, 0, 3.4, -6.0, 0, B.mats["roc1"])
    o.boite(KX - .75, KX + .75, -.02, 0, -6.0, 0, B.ROUGE)
    B.obj["bouchon"] = o.fin()
    o = B.mailles("dalle_levee", (KX + 1.15, 0, 0))
    o.boite(KX + .85, KX + 1.0, .5, 2.0, 0, 1.5, B.DALLE)
    B.obj["dalle"] = o.fin()
    B.obj["gravats"] = []
    r = random.Random(3)
    for i in range(22):
        o = B.mailles("gravat")
        t = r.uniform(.10, .26)
        o.boite(-t, t, -t * .8, t * .8, -t * .6, t * .6, B.mats["roc1"])
        B.obj["gravats"].append((o.fin(), r.uniform(-1, 1), r.uniform(.2, 1), r.uniform(0, 6), r.random()))
    B.obj["pierres"] = []
    for l in range(5):
        for c in range(5):
            y0 = -.02 + .7 * c - (.35 if l % 2 else 0)
            a, b = max(0, y0), min(3.4, y0 + .7)
            if b - a < .1:
                continue
            z = SF + .1 + .46 * l
            o = B.mailles("moellon", (KX + 13.7, (a + b) / 2, z + .23))
            o.boite(KX + 13.0, KX + 14.4, a + .015, b - .015, z + .015, z + .445, B.mats["granit_mont"])
            if a == 0:
                o.boite(KX + 13.0, KX + 14.4, -.012, .016, z + .015, z + .445, B.ROUGE)
            B.obj["pierres"].append((o.fin(), l, c))
    # potence à poulie et corde
    o = B.mailles("potence")
    X, Y = KX + 14.4, 2.2
    o.boite(X - 2.5, X + 2.4, Y - .16, Y + .16, 9.4, 9.75, B.BOIS)
    o.boite(X - .7, X - .4, Y - .16, Y + .16, 8, 9.4, B.BOIS)
    poutre(o, (X - .5, Y, 8.2), (X + 1.4, Y, 9.5), .1, B.BOIS)
    for i in range(16):
        a, b = 2 * pi * i / 16, 2 * pi * (i + 1) / 16
        poutre(o, (X + 2.0 + .32 * math.cos(a), Y, 9.0 + .32 * math.sin(a)), (X + 2.0 + .32 * math.cos(b), Y, 9.0 + .32 * math.sin(b)), .07, B.LAITON)
        if i % 4 == 0:
            poutre(o, (X + 2.0, Y, 9.0), (X + 2.0 + .32 * math.cos(a), Y, 9.0 + .32 * math.sin(a)), .03, B.LAITON)
    B.obj["potence"] = o.fin()
    B.obj["corde"] = P.cable(B, B.IVOIRE, .045)
    # pluie
    r = random.Random(17)
    o = B.mailles("pluie")
    m = B.matiere("goutte", (.55, .66, .85), .3, lueur=.35)
    for _ in range(620):
        x, y, z, l = r.uniform(-16, 16), r.uniform(-16, 16), r.uniform(0, 40), r.uniform(.5, 1.1)
        o.face([(x - .012, y, z), (x + .012, y, z), (x + .012 + .12, y + .05, z + l), (x - .012 + .12, y + .05, z + l)], None, m)
    B.obj["pluie"] = o.fin()
    # canon sur le rempart : éclair et fumée
    feu = B.matiere("eclair_canon", (1, .55, .16), lueur=30)
    fumee = B.matiere("fumee", (.80, .76, .72), 1)
    B.obj["fumee"] = []
    for i in range(10):
        o = B.mailles("bouffee")
        for k in range(7):
            t0, t1 = -pi / 2 + pi * k / 7, -pi / 2 + pi * (k + 1) / 7
            o.anneau(0, 0, 0, math.cos(t0) + 1e-3, math.sin(t0), math.sin(t1), 0, 2 * pi, feu if i == 9 else fumee, ro1=math.cos(t1) + 1e-3, seg=16)
        B.obj["fumee"].append((o.fin(lisser=True), r.uniform(-1, 1), r.uniform(.2, 1), r.uniform(.7, 1.3)))
    for k in ("lampe_cellule", "lanterne", "lampe_feu", "lampe_feu2", "flash"):
        B.obj[k] = B.lampe((0, 0, 0), 0, (1, .60, .28), .3)
    B.obj["flash"].data.color = (.75, .85, 1)


def _pose(ob, pos, rot=(0, 0, 0), k=1):
    ob.location, ob.rotation_euler, ob.hide_render = pos, rot, False
    ob.scale = (k, k, k) if isinstance(k, (int, float)) else k


def _lampe(B, nom, pos, e, c=None):
    B.obj[nom].location, B.obj[nom].data.energy = pos, e
    if c:
        B.obj[nom].data.color = c


def _pas(u, n=8, h=.14):
    return abs(math.sin(u * pi * n)) * h


def _depuis_cachot(B, k):
    """k = 0 : tout près du prisonnier ; k = 1 : le Mont entier. Sert au premier plan, et à l'envers au dernier."""
    B.camera((entre(CX + .9, 40, k), CY0 - entre(5.6, 420, k ** 1.5), entre(CZ + 2.0, 46, k)),
             (entre(CX - .1, 0, k), entre(CY0 + 2, 0, k), entre(CZ + 1.35, 58, k)), entre(30, 41, k), flou=entre(.5, .12, k))


def etat(B, plan, u):
    ob = B.obj
    au_mont, coupe = plan in (0, 1, 7, 8, 9), plan in (3, 4, 5, 6)
    B.montrer(ob["mont"] + ob["sol"], au_mont)
    B.montrer(ob["mer"], au_mont)
    B.montrer(ob["coupe"], coupe)
    B.montrer(ob["ruines"], plan == 2)
    B.montrer([ob[k] for k in ("toi", "clou", "petit_clou", "bouchon", "dalle", "potence", "corde", "pluie")] + ob["compagnons"], False)
    B.montrer([x[0] for x in ob["file"]], plan == 1)
    B.montrer([x[0] for x in ob["gravats"]] + [x[0] for x in ob["fumee"]], False)
    for p, l, c in ob["pierres"]:
        p.location, p.rotation_euler, p.hide_render = (KX + 13.7, p.location.y, SF + .1 + .46 * l + .23), (0, 0, 0), plan not in (3, 4, 5)
    for k in ("lampe_cellule", "lanterne", "lampe_feu", "lampe_feu2", "flash"):
        ob[k].data.energy = 0
    ob["mer"].location.z = -.6
    B.soleil.data.color = NUIT
    B.soleil_vers((50, 0, -35), 1.6)
    B.contre.data.energy = .5
    if coupe:
        ob["bouchon"].hide_render = plan != 3
        ob["dalle"].hide_render = plan not in (3, 4)
        ob["bouchon"].scale = (1, 1, 1)
        ob["bouchon"].location = (KX, 0, -6.0)
        _lampe(B, "lampe_cellule", (KX + .4, .9, 2.7), 130)
    e = []
    k = lisse(u)
    if plan in (0, 9):
        B.soleil_vers((58, 0, 38), 2.4)
        B.soleil.data.color = (.72, .80, 1)
        ob["mer"].location.z = .35
        _lampe(B, "lampe_cellule", (CX + .5, CY0 + .9, CZ + 2.7), 150)
        a = u if plan == 0 else 1 - u
        _pose(ob["toi"], (CX - .2 + .55 * math.sin(a * 9), CY0 + 1.9, CZ + _pas(a, 5, .06)))
        if plan == 0:
            _depuis_cachot(B, lisse(max(0, (u - .10) / .90)) ** 1.7)
        else:
            _pose(ob["petit_clou"], (CX + 1.15, CY0 + 1.0, CZ + .03), (1.45, 0, .5))
            _depuis_cachot(B, (1 - lisse(min(1, u / .82))) ** 2.0 * .62)
    elif plan == 1:                       # la file des détenus entre dans le Mont
        B.soleil.data.color = JOUR
        B.soleil_vers((58, 0, 40), 4.0)
        for p, i, s in ob["file"]:
            d = -268 + 1.55 * i + 6 * u
            p.location = (1.1 * math.sin(i * .12) + 1.35 * s - .7, d, _pas(u + i * .13, 7, .10))
            if d > -143.5 or (i == 16 and s == 0):
                p.hide_render = True
        _pose(ob["toi"], (1.1 * math.sin(16 * .12) - .95, -268 + 1.55 * 16 + 6 * u, _pas(u + .3, 7, .10)))
        B.camera((entre(-2.7, -3.3, k), -254.5 + 6 * u, entre(1.35, 1.7, k)), (entre(-.5, -.9, k), -238 + 6 * u, entre(2.5, 2.9, k)), entre(29, 27, k), flou=.22)
        if u > .30:
            e.append(("14 000 DÉTENUS", (.2, -232 + 6 * u, 1.9), "h"))
    elif plan == 2:                       # dans les cendres, un clou
        B.soleil_vers((55, 0, -30), .8)
        v = .85 + .15 * math.sin(u * 41) * math.sin(u * 17)
        _lampe(B, "lampe_feu", (FX - 4, 5.5, 2.6), 1500 * v, (1, .32, .08))
        _lampe(B, "lampe_feu2", (FX + 5, 11, 4), 2200 * v, (1, .36, .10))
        _lampe(B, "lanterne", (FX + 1.9, -3.4, 2.3), 150, (1, .72, .45))
        xx = entre(FX - 2.6, FX - .25, part(u, 0, .42))
        _pose(ob["toi"], (xx, -1.0, _pas(u, 6, .10) * (u < .42)), (.24 * part(u, .42, .56) * (1 - part(u, .62, .78)), 0, 0))
        m = part(u, .58, .82)
        _pose(ob["clou"], (FX + .75, -1.35, entre(.03, 1.05, m)), (entre(1.45, 0, m), 0, 3.2 * m), entre(.8, 1.25, m))
        B.camera((FX + entre(2.6, 1.3, k), entre(-9.5, -5.6, k), entre(2.6, 1.75, k)), (FX + entre(-1.1, .25, k), 0, entre(1.0, .72, k)), entre(28, 33, k), flou=.6)
        if u > .74:
            e.append(("UN CLOU", (FX + .75, -1.35, 1.6), "d"))
    elif plan == 3:                       # il s'enfonce, coup après coup
        q = entre(.10, .93, u ** .9)
        zf = -6.0 * q
        ob["bouchon"].scale = (1, 1, max(.01, 1 - q))
        ob["dalle"].location = (KX + 1.15, 0, 0)
        coup = abs(math.sin(u * 30))
        _pose(ob["toi"], (KX + .02, 1.35, zf + .06 * coup), (.10 * coup, .07 * math.sin(u * 15), 0))
        _pose(ob["petit_clou"], (KX + .42, .75, zf + .10 + .30 * coup))
        for i, (g, x, y, a, d) in enumerate(ob["gravats"][:14]):
            t = (u * 3.2 + d) % 1             # la terre remonte et s'entasse près de la paillasse
            if t < .45:
                _pose(g, (KX + .6 * x, 1.7 + y, zf + .3 + 2.2 * t), (a + 6 * t, a, 0), .5)
            else:
                _pose(g, (KX - 1.35 + .75 * x, .5 + 1.1 * y, .10 + .45 * d * u), (a, a * 2, 0), 1.25)
        _lampe(B, "lanterne", (KX - .35, .45, zf + 1.9), 60)
        B.soleil_vers((60, 0, 0), .8)
        B.camera((KX + entre(2.4, 2.0, k), -entre(8.0, 11.8, k), entre(1.9, -.6, k)), (KX + entre(.1, .1, k), 1, entre(.55, -3.6, k)), entre(32, 31, k), flou=.4)
        if u > .30:
            e.append(("7 MOIS", (KX + .75, 0, zf / 2), "d"))
    elif plan == 4:                       # le souterrain et ses ossements
        q1, q2 = part(u, 0, .24), part(u, .20, .95)
        z = entre(-5.6, SF, q1 ** 2)
        x = entre(0, 8.4, q2)
        _pose(ob["toi"], (KX + x, 1.0, z + _pas(u, 9, .08) * (q2 > 0)), (0, .10 * (0 < q2 < 1), 0))
        for i, (g, gx, y, a, d) in enumerate(ob["gravats"][:9]):
            t = part(u, .02 + .1 * d, .30)
            _pose(g, (KX + gx * 1.2, .3 + y * 1.6, entre(-6.2, SF + .12, t * t)), (a + 3 * t, a, 0), 1.1)
        _lampe(B, "lanterne", (KX + x + .75, .35, z + 1.25), 85)
        _lampe(B, "lampe_feu", (KX + 7, .5, -6.5), 40 * q2, (1, .55, .24))
        B.soleil_vers((60, 0, 0), .8)
        B.camera((KX + x + entre(1.8, 1.9, k), -entre(8.2, 4.6, k), z + entre(2.9, 1.9, k)), (KX + x + entre(.2, -.7, k), 1.2, z + entre(1.2, .55, k)), entre(30, 32, k), flou=.4)
        if u < .26:
            e.append(("6 M SOUS LA CELLULE", (KX + .75, 0, -5.0), "d"))
    elif plan == 5:                       # les moellons sautent : dehors, le vide
        for p, l, c in ob["pierres"]:
            q = max(0, min(1, (u - .10 - .045 * l - .02 * c) / .34))
            y0 = p.location.y
            p.location = (KX + 13.7 + 4.2 * q, y0, SF + .1 + .46 * l + .23 - 19 * max(0, q - .25) ** 2)
            p.rotation_euler = (1.2 * q * (c - 2), 3 * max(0, q - .2), 0)
            p.hide_render = q >= 1
        xx = entre(10.8, 13.9, part(u, .25, .80))
        _pose(ob["toi"], (KX + xx, 1.2, SF + (.1 if xx > 12.7 else 0) + _pas(u, 6, .07) * (u < .8)), (0, .10 * math.sin(max(0, u - .8) * 40), 0))
        _lampe(B, "lanterne", (KX + xx - 1.0, .4, -6.6), 95)
        _lampe(B, "flash", (KX + 24, -4, -2), 1800)
        B.soleil_vers((52, 0, 60), 2.0)
        f = part(u, .30, 1)
        B.camera((KX + entre(15.5, 23.5, f), -entre(6.4, 9.5, f), entre(-6.0, -2.0, f)), (KX + entre(12.0, 14.3, f), 1, entre(-8.3, -11.6, f)), entre(30, 28, f), flou=.35)
        if u > .74:
            e.append(("LE VIDE", (KX + 15.4, .6, -14.5), "g"))
    elif plan == 6:                       # la corde, sous l'orage
        X, Y = KX + 14.4, 2.2
        z = entre(-8.0, -23.5, part(u, .10, 1) * .8 + u * .2)
        bal = .35 * math.sin(u * 9)
        ob["potence"].hide_render = False
        _pose(ob["toi"], (X + 2.32 + bal * .6, Y - .28, z), (.10 * math.sin(u * 14), .10 * math.sin(u * 9), 0))
        P.tendre(ob["corde"], (X + 2.32, Y, 9.0), (X + 2.32 + bal, Y, ZB + 3))
        _pose(ob["pluie"], (X + 8, Y - 8, z - 16 - (u * 62) % 6))
        ec = max(0, 1 - abs(u - .16) / .05) + max(0, 1 - abs(u - .25) / .03) + max(0, 1 - abs(u - .72) / .06)
        _lampe(B, "flash", (X + 26, Y - 22, z + 16), 5000 + 90000 * ec)
        _lampe(B, "lanterne", (X + 4.2, Y - 2.0, z + 2.4), 170)
        B.soleil_vers((48, 0, 62), 1.6 + 5 * ec)
        B.camera((X + entre(10.5, 9.0, k), Y - entre(8.5, 7.5, k), entre(-15.5, -17.0, k)), (X + 1.2, Y, entre(-4.8, -22.5, k)), entre(27, 29, k), flou=.3)
        if .16 < u < .60:
            e.append(("LA CORDE", (X + 2.32, Y, z + 2.6), "g"))
    elif plan == 7:                       # la course contre la mer
        x, y = entre(-14, 6, u), entre(-215, -262, u)
        enlise = part(u, .28, .42) * (1 - part(u, .52, .66))
        _pose(ob["toi"], (x, y, -.95 * enlise + _pas(u, 10, .16) * (1 - enlise)), (.10 * math.sin(u * 45) * enlise, .12, 0))
        ob["mer"].location.z = .10
        ob["mer"].scale = (1, 1, 1)
        ob["mer"].location.y = 1490 + y + entre(22, 5.5, u)          # le bord de l'eau arrive derrière lui
        _lampe(B, "lanterne", (x + 1.6, y - 2.2, 2.4), 210)
        B.soleil_vers((55, 0, 40), 2.6)
        B.camera((x + entre(3.4, 2.0, k), y - entre(8.2, 9.4, k), entre(1.5, 1.8, k)), (x - entre(.6, 1.2, k), y + 6, entre(1.5, 1.5, k)), entre(27, 28, k), flou=.22)
        if .26 < u < .62:
            e.append(("SABLES MOUVANTS", (x + .45, y, .1), "d"))
        elif u > .70:
            e.append(("LA MER REVIENT", (x - 6, y + 9, .2), "h"))
    else:                                 # plan 8 : sur la rive, il entend le canon
        x = entre(-3.2, .6, part(u, .0, .45))
        y = entre(-428.5, -436, part(u, 0, .45))
        _pose(ob["toi"], (x, y, (2.2 if y < -430.6 else entre(1.4, 2.2, (-428.5 - y) / 2.1)) + _pas(u, 9, .12) * (u < .45) + .55 * abs(math.sin(u * 13)) * (u > .62)),
              (0, 0, 0))
        ob["mer"].location.z = .40
        px, py, pz = 42, -134, 15
        t = u - .10
        if t > 0:
            f = max(0, 1 - t / .10)
            for i, (b, a, d, g) in enumerate(ob["fumee"]):
                if i == 9:
                    if f > 0:
                        _pose(b, (px, py - 5, pz), k=5 * f + .1)
                    continue
                r = min(1, t / .5) ** .5
                _pose(b, (px + 17 * a * r, py - 5 - 20 * d * r, pz + 1 + 16 * d * r * abs(a)), k=(1.2 + 3.4 * r) * g)
            _lampe(B, "flash", (px, py - 14, pz + 6), 260000 * f, (1, .62, .3))
        _lampe(B, "lanterne", (x + 2.0, y - 2.6, 5.0), 190)
        B.soleil_vers((58, 0, 38), 2.4)
        B.soleil.data.color = (.72, .80, 1)
        B.camera((x + entre(.7, 1.1, k), y - entre(6.4, 7.6, k), entre(3.5, 3.9, k)), (x + entre(.6, -.4, k), y + 40, entre(1.4, 2.6, k)), entre(31, 35, k), flou=.10)
        if .14 < u < .60:
            e.append(("L'ALERTE", (px, py - 5, pz + 6), "h"))
    return e
