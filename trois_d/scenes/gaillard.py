"""Prendre Château-Gaillard, hiver 1204 (château : decor_gaillard.py). Deux décors en coupe : la mine et le mur de la chapelle."""
import math
import random

from .. import decor_ciel as C
from .. import decor_gaillard as G
from .. import decor_paris as P
from ..base import entre, lisse, part, pi

EPISODE = {
    "titre": "Château-Gaillard est imprenable : tu entres par où ?",
    "accroche": [("CHÂTEAU IMPRENABLE", 1), ("TU ENTRES PAR OÙ ?", 0)],
    "phrases": [
        {"voix": "Tu dois prendre Château-Gaillard. Tu entres par où ?", "plan": 0, "rouge": ["gaillard", "châteaugaillard", "où"]},
        {"voix": "L'échelle ? Trop courte !", "plan": 1, "rouge": ["trop", "courte"]},
        {"voix": "Alors tu creuses sous la tour… et tu mets le feu.", "plan": 2, "rouge": ["creuses", "feu"]},
        {"voix": "Elle s'écroule ! Mais derrière… un autre mur.", "plan": 3, "rouge": ["écroule", "autre", "mur"]},
        {"voix": "Là, la légende dit : par les toilettes !", "plan": 4, "rouge": ["toilettes"]},
        {"voix": "Un chroniqueur raconte plutôt : par une fenêtre de la chapelle.", "plan": 5, "rouge": ["fenêtre", "chapelle"]},
        {"voix": "Cinq hommes se glissent dedans… et le pont-levis tombe !", "plan": 6, "rouge": ["cinq", "pontlevis", "tombe"]},
        {"voix": "Reste un dernier mur. Une machine le brise.", "plan": 7, "rouge": ["dernier", "machine"]},
        {"voix": "6 mars 1204 : le château imprenable est pris.", "plan": 8, "rouge": ["6", "mars", "1204", "pris"]},
        {"voix": "Toi, tu serais passé par les toilettes ?", "plan": 9, "rouge": ["toilettes"]},
    ],
    "description": "Château-Gaillard, aux Andelys, est bâti par Richard Cœur de Lion entre 1196 et 1198 pour barrer la route de Rouen au roi de France. "
                   "Philippe Auguste l'encercle en 1203. Début 1204, ses soldats échouent avec des échelles trop courtes, puis creusent une mine sous la grosse tour du châtelet, "
                   "qui s'écroule. Ensuite, la légende les fait entrer par les latrines. Guillaume le Breton, chapelain du roi, raconte plutôt qu'un soldat nommé Bogis et quatre compagnons "
                   "sont passés par une fenêtre basse de la chapelle, avant d'ouvrir le pont-levis. Une machine de guerre et une mine ont raison du dernier rempart : "
                   "la garnison se rend le 6 mars 1204. Et toi, tu serais passé par où ?\n\n"
                   "Animation 3D : le plan d'ensemble suit le château réel ; les dimensions sont arrondies, et les murs, la mine, les latrines, la chapelle, la machine et les combats sont schématiques.",
    "hashtags": ["#ChâteauGaillard", "#MoyenÂge", "#Normandie", "#HistoireDeFrance", "#3D"],
    "sources": ["Échelles trop courtes, mine sous la grosse tour, Bogis et ses quatre compagnons, pont-levis, machine, 6 mars 1204 : theatrum-belli.com, « 6 mars 1204 : Philippe Auguste s'empare de Château Gaillard »",
                "Légende des latrines et fenêtre de la chapelle selon Guillaume le Breton : routes-touristiques.com, « Histoire du Château Gaillard »",
                "Préfecture de l'Eure, « Historique complet de Château Gaillard » (blocus, reddition du 6 mars 1204) : eure.gouv.fr",
                "Ministère de la Culture, DRAC Normandie, « Château-Gaillard aux Andelys » : culture.gouv.fr"],
    "musique": "medieval-calm.mp3",
}

PO = G.PORTE
JOUR, FROID = (1, .78, .54), (.62, .74, 1)
MX, LX = 1000.0, 2000.0                 # la mine ; le mur de la chapelle
EC = (-40.6, -5.2)                      # pied de l'échelle, dans le fossé
EH = 17.6                               # sa longueur


def _soldat(B, m, t=1.7, casque=None):
    p = B.pion(0, 0, 0, m, t)
    o = B.mailles("casque")
    k = t / 1.7
    o.anneau(0, 0, 0, .245 * k, 1.50 * k, 1.60 * k, 0, 2 * pi, casque or B.ACIER, seg=18)
    o.anneau(0, 0, 0, .235 * k, 1.60 * k, 1.92 * k, 0, 2 * pi, casque or B.ACIER, ro1=.02, seg=18)
    c = o.fin()
    c.parent = p
    return p


def _boule(B, m, nom="bouffee"):
    o = B.mailles(nom)
    for t in range(6):
        t0, t1 = -pi / 2 + pi * t / 6, -pi / 2 + pi * (t + 1) / 6
        o.anneau(0, 0, 0, math.cos(t0) + 1e-3, math.sin(t0), math.sin(t1), 0, 2 * pi, m, ro1=math.cos(t1) + 1e-3, seg=14)
    ob = o.fin(lisser=True)
    import bmesh
    b = bmesh.new()                       # sommets soudés : une boule vraiment ronde
    b.from_mesh(ob.data)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=.004)
    b.to_mesh(ob.data)
    b.free()
    return ob


def _coupe_sol(o, B, x0, x1, z0, z1, craie, y1=16, bas=-2.5):
    """Bloc de terrain tranché : craie, face avant rouge."""
    o.boite(x0, x1, 0, y1, z0, z1, craie, B.mats["herbe_g"] if z1 >= -.1 else craie)
    b = max(z0, bas)                      # tranche rouge, filet de laiton, socle sombre de la maquette
    if b < z1:
        o.boite(x0, x1, -.05, 0, b, z1, B.ROUGE)
    o.boite(x0, x1, -.35, 0, bas - .16, bas, B.LAITON)
    o.boite(x0, x1, -.30, 0, bas - 14, bas - .16, B.SOCLE)


def _mine(B):
    """Coupe du fossé et de la grosse tour, galerie étayée dessous. Repère : MX = axe de la tour."""
    craie, bc = B.mats["craie"], B.obj["bois_clair"]
    o = B.mailles("mine")
    f, r = G.FOSSE1, G.T1[2]
    _coupe_sol(o, B, MX - 34, MX - 16, -20, 0, craie, bas=f - 1.3)
    _coupe_sol(o, B, MX - 16, MX + 8, -20, f, craie, bas=f - 1.3)
    _coupe_sol(o, B, MX + 8, MX + 34, -20, 0, craie, bas=f - 1.3)
    o.boite(MX - 7.5, MX + 8, 0, 16, f + 2.6, f + 3.1, craie)
    o.boite(MX - 7.5, MX + 8, -.05, 0, f + 2.6, f + 3.1, B.ROUGE)
    o.boite(MX - 7.5, MX + 8, 4.2, 16, f, f + 2.6, craie)
    for k in range(9):                    # étais
        x = MX - 6.6 + 1.65 * k
        for y in (.3, 3.6):
            o.boite(x - .13, x + .13, y - .13, y + .13, f, f + 2.4, bc)
        o.boite(x - .18, x + .18, .1, 3.9, f + 2.36, f + 2.62, B.BOIS)
    G.tour_ronde(B, o, MX, 0, r, f + 3.1, G.H1, 0, pi)
    for z in (0, 5.6, 11.2):
        o.anneau(MX, 0, 0, r - 2.1, z - .4, z, 0, pi, B.DALLE, coupe=B.ROUGE, seg=40)
    G.courtine(B, o, (MX + 34, 9), (MX + 4, 3.5), -1, 11)
    return o.fin()


def _chapelle(B, latrines):
    """Mur sud de la basse-cour, tranché. Dehors à gauche (x < LX), chapelle à droite ; conduit ou fenêtre selon la version."""
    craie, bc = B.mats["craie"], B.obj["bois_clair"]
    o = B.mailles("chapelle")
    X = LX
    _coupe_sol(o, B, X - 30, X - 9, -9, -2.2, craie)
    _coupe_sol(o, B, X - 9, X, -9, -1.0, craie)
    o.boite(X - 9, X, 0, 16, -1.0, -.98, B.mats["herbe_g"])
    _coupe_sol(o, B, X, X + 30, -9, 0, craie)

    def bloc(x0, x1, z0, z1, y1=16):
        o.boite(X + x0, X + x1, 0, y1, z0, z1, B.PIERRE)
        o.boite(X + x0, X + x1, -.05, 0, z0, z1, B.ROUGE)
    if latrines:                          # conduit de 1,3 m dans l'épaisseur du mur, sortie en bas
        bloc(0, 1.0, 1.4, 14, 2.2)
        bloc(2.4, 3.4, 0, 7.4, 2.2)
        bloc(1.0, 2.4, 9.9, 14, 2.2)
        bloc(2.4, 3.4, 9.9, 14, 2.2)
        o.boite(X + .5, X + 3.4, 2.2, 16, 0, 14, B.mats["conduit"])
        o.boite(X, X + .5, 2.2, 16, -1, 14, B.PIERRE)
        o.boite(X - .02, X + 1, 0, 2.2, 1.36, 1.4, B.mats["conduit"])
        for x0, x1 in ((.95, 1.35), (2.05, 2.75)):    # le siège : planche percée
            o.boite(X + x0, X + x1, .0, 2.2, 7.75, 7.9, bc)
        o.boite(X + 1.35, X + 2.05, 1.5, 2.2, 7.75, 7.9, bc)
        o.boite(X + 2.55, X + 2.75, 0, 2.2, 7.4, 7.75, bc)
        for i in range(9):                # coulures sombres
            o.boite(X + 1.05 + .15 * i, X + 1.12 + .15 * i, 2.17, 2.2, 1.0 + (i * 37 % 11) * .22, 7.2, B.mats["coulure"])
    else:                                 # fenêtre basse
        bloc(0, 3.4, 0, 2.7)
        bloc(0, 3.4, 4.7, 14)
        o.boite(X, X + 3.4, 1.7, 16, 2.7, 4.7, B.PIERRE)
    for x0 in range(0, 3):
        o.boite(X + .1, X + .8, 2 + 3 * x0, 3.6 + 3 * x0, 14, 15.4, B.PIERRE)
        o.boite(X + .1, X + .8, -.05 if x0 == 0 else 3 * x0, .7 + 3 * x0 if x0 else .7, 14, 15.4, B.PIERRE)
    # nef de la chapelle, étage au-dessus
    bloc(3.4, 17, 7.0, 7.4, 9)
    bloc(16.4, 17.4, 0, 14, 16)
    bloc(3.4, 17.4, 13.4, 14, 9)
    o.boite(X + 3.4, X + 17, 9, 9.6, 0, 14, B.PIERRE)
    o.boite(X + 3.4, X + 17, 0, 9, 0, .06, B.DALLE)
    for i in range(3):                    # verrières et colonnettes
        x = X + 5.6 + 4.2 * i
        o.boite(x - .75, x + .75, 8.93, 9.0, 2.6, 5.4, B.mats["vitrail"])
        o.boite(x - .08, x + .08, 8.86, 8.95, 2.6, 5.4, B.PIERRE)
        o.anneau(x + 2.1, 8.6, 0, .24, 0, 6.0, 0, 2 * pi, B.PIERRE, seg=12)
        o.anneau(x + 2.1, 8.6, 0, .26, 6.0, 7.0, 0, 2 * pi, B.PIERRE, ro1=.8, seg=12)
    o.boite(X + 13.4, X + 15.6, 3, 7, .06, .4, B.PIERRE)   # autel
    o.boite(X + 14.2, X + 15.2, 3.6, 6.4, .4, 1.4, B.IVOIRE)
    o.boite(X + 14.65, X + 14.75, 4.95, 5.05, 1.4, 3.0, B.LAITON)
    o.boite(X + 14.65, X + 14.75, 4.55, 5.45, 2.3, 2.4, B.LAITON)
    for i in range(4):                    # bancs, puis coffres à l'étage
        o.boite(X + 5.4 + 1.8 * i, X + 5.9 + 1.8 * i, 2.5, 7.5, .06, .5, bc)
    for x in (6.5, 9.5, 12.5):
        o.boite(X + x, X + x + 1.6, 6.5, 7.6, 7.4, 8.3, B.BOIS)
    return o.fin()


def construire(B):
    random.seed(1204)
    B.cam.data.clip_end = 4000
    B.obj["bois_clair"] = B.matiere("bois_clair", (.50, .27, .11), .7)
    B.matiere("conduit", (.16, .13, .09), .8), B.matiere("coulure", (.09, .055, .02), .35)
    B.matiere("vitrail", (.95, .42, .12), .3, lueur=1.3)
    B.obj["terrain"] = G.terrain(B)
    B.obj["ch"] = G.chateau(B)
    places = [(-70, -16, 3.0), (-82, 6, 3.6), (-74, 24, 2.8), (-95, -22, 3.2), (-100, 18, 3.4), (-88, -42, 2.8), (-112, -4, 3.8), (-90, 44, 3.0), (-118, 34, 3.2), (-120, -36, 3.4)]
    B.obj["camp"] = [G.camp(B, places)]
    B.obj["nuages"] = C.nuages(B, [(-120, 190, 52, 24), (30, 230, 62, 30), (140, 170, 48, 22), (-20, 320, 40, 26), (210, 40, 60, 26), (-230, 60, 60, 26), (250, -90, 55, 24)])
    for n in B.obj["nuages"]:
        n.visible_shadow = False
    B.obj["mine"] = _mine(B)
    B.obj["mur"] = {"latrines": _chapelle(B, True), "fenetre": _chapelle(B, False)}
    B.obj["toi"] = _soldat(B, B.ROUGE)
    B.obj["amis"] = [_soldat(B, B.IVOIRE) for _ in range(6)]
    B.obj["ennemis"] = [_soldat(B, B.NOIR, casque=B.LAITON) for _ in range(6)]
    B.obj["echelles"] = [G.echelle(B, EH), G.echelle(B, EH - 1.5), G.echelle(B, EH - 1)]
    f = P.foule(B, 42, 11, 8, [B.IVOIRE, B.MARINE, B.IVOIRE, B.BOIS])
    B.obj["armee"] = [f] + [P.copie(B, f, (0, 0, 0)) for _ in range(5)]
    B.obj["bati"], B.obj["bras"] = G.machine(B)
    o = B.mailles("boulet")
    for i in range(7):
        t0, t1 = -pi / 2 + pi * i / 7, -pi / 2 + pi * (i + 1) / 7
        o.anneau(0, 0, 0, .62 * math.cos(t0) + 1e-3, .62 * math.sin(t0), .62 * math.sin(t1), 0, 2 * pi, B.QUAI, ro1=.62 * math.cos(t1) + 1e-3, seg=12)
    B.obj["boulet"] = o.fin()
    B.obj["pierres"] = [P.copie(B, B.obj["boulet"], (0, 0, 0)) for _ in range(5)]
    feu = B.matiere("feu", (1, .28, .04), lueur=9)
    feu2 = B.matiere("feu2", (1, .55, .10), lueur=11)
    B.obj["feu"] = []
    for i in range(22):
        o = B.mailles("flamme")
        o.anneau(0, 0, 0, .30, 0, .35, 0, 2 * pi, feu, ro1=.36, seg=9)
        o.anneau(0, 0, 0, .36, .35, 1.5, 0, 2 * pi, feu, ro1=.01, seg=9)
        o.anneau(0, 0, 0, .2, .02, .9, 0, 2 * pi, feu2, ro1=.01, seg=7)
        B.obj["feu"].append(o.fin())
    o = B.mailles("torche")
    o.anneau(0, 0, 0, .045, 0, .9, 0, 2 * pi, B.BOIS, seg=8)
    o.anneau(0, 0, 0, .11, .85, 1.0, 0, 2 * pi, feu, seg=9)
    o.anneau(0, 0, 0, .13, 1.0, 1.4, 0, 2 * pi, feu, ro1=.01, seg=9)
    B.obj["torche"] = o.fin()
    m = B.matiere("poussiere", (.66, .58, .47), 1)
    next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Alpha"].default_value = .30
    b = _boule(B, m)
    B.obj["poussiere"] = [b] + [P.copie(B, b, (0, 0, 0)) for _ in range(43)]
    # bannière du roi
    or_ = B.matiere("or_lys", (.95, .62, .10), .5, lueur=.25)
    bleu = B.matiere("azur", (.02, .07, .38), .7)
    o = B.mailles("banniere")
    o.anneau(0, 0, 0, .07, 0, 7, 0, 2 * pi, B.BOIS, seg=8)
    n = 8
    for i in range(n):
        p = lambda q: (.1 + 3.6 * q / n, .28 * math.sin(q * .95) * q / n)
        (xa, ya), (xb, yb) = p(i), p(i + 1)
        o.face([(xa, ya, 4.3), (xb, yb, 4.3), (xb, yb, 6.9), (xa, ya, 6.9)], None, bleu)
    for i in range(3):
        for j in range(3):
            q = 1.5 + 2.4 * i + .8 * (j % 2)
            x, y, z = .1 + 3.6 * q / n, .28 * math.sin(q * .95) * q / n, 4.75 + .85 * j
            for s in (-.05, .05):
                o.face([(x - .17, y + s, z), (x, y + s, z - .26), (x + .17, y + s, z), (x, y + s, z + .3)], None, or_)
    B.obj["banniere"] = o.fin()
    for k in ("l1", "l2", "l3"):
        B.obj[k] = B.lampe((0, 0, 0), 0, (1, .62, .32), .4)


def _pose(ob, x, y, z, rot=(0, 0, 0), k=1):
    ob.location, ob.rotation_euler, ob.scale = (x, y, z), rot, (k, k, k)
    _voir(ob, True)


def _voir(ob, oui):
    ob.hide_render = not oui
    for c in ob.children:
        c.hide_render = not oui


def _lampe(B, nom, pos, e):
    B.obj[nom].location, B.obj[nom].data.energy = pos, e


def _nuee(B, liste, u, centre, large, haut, taille):
    """Poussière qui gonfle puis retombe : u de 0 à 1."""
    if u <= 0 or u >= 1:
        return
    for i, b in enumerate(liste):
        a, r = 2.4 * i, large * (.3 + .7 * ((i * 7) % 10) / 10) * (.35 + .65 * u)
        k = taille * (.5 + .5 * ((i * 3) % 7) / 7) * math.sin(pi * min(1, u * .95 + .05)) ** .7
        if k < .22 * taille:
            continue
        _pose(b, centre[0] + r * math.cos(a), centre[1] + r * math.sin(a), centre[2] + haut * u * ((i * 5) % 9) / 9, k=max(.01, k))


def _course(u, i, amp=.22):
    return abs(math.sin(u * 26 + i * 1.7)) * amp


def _sur_echelle(q, pied, haut, tete, lo):
    """Point sur l'échelle, q de 0 à 1."""
    return tuple(a + (b - a) * q for a, b in zip(pied, haut))


def etat(B, plan, u):
    ob, ch = B.obj, B.obj["ch"]
    k = lisse(u)
    chateau, coupe = plan in (0, 1, 3, 6, 7, 8), plan in (4, 5, 9)
    B.montrer(ob["terrain"] + ob["camp"] + ch["chatelet"] + ch["basse_cour"] + ch["haute_cour"] + ch["donjon"] + [ch["pont"]], chateau)
    B.montrer(ob["nuages"], chateau)
    B.montrer([b[0] for b in ch["tour1"] + ch["muraille"]], chateau)
    if chateau:
        G.ecroule(ch["tour1"], 0 if plan < 3 else part(u, .02, .78) if plan == 3 else 1)
        G.ecroule(ch["muraille"], 0 if plan < 7 else 1 if plan == 8 else max(0, (u - .60) / .5))
    ch["pont"].rotation_euler = (0, pi / 2 * .98 if plan < 6 else 0, 0)
    B.montrer(ob["mine"], plan == 2)
    B.montrer(ob["mur"]["latrines"], plan in (4, 9))
    B.montrer(ob["mur"]["fenetre"], plan == 5)
    for o in [ob["toi"]] + ob["amis"] + ob["ennemis"]:
        _voir(o, False)
    B.montrer(ob["echelles"] + ob["armee"] + [ob["bati"], ob["bras"], ob["boulet"], ob["torche"], ob["banniere"]] + ob["pierres"] + ob["feu"] + ob["poussiere"], False)
    for n in ("l1", "l2", "l3"):
        ob[n].data.energy = 0
    B.soleil.data.color = JOUR
    B.soleil_vers((56, 0, -40), 3.4)
    e = []
    if plan in (0, 1):                   # l'échelle contre la grosse tour
        tx, ty, r = G.T1
        a = math.radians(222)
        pied = (tx + (r + 7.6) * math.cos(a), ty + (r + 7.6) * math.sin(a), G.FOSSE1)
        fig = math.atan2(6.4, 16.2)       # inclinaison vers la tour
        bas = .36 * part(u, .40, 1) ** 2 if plan == 1 else 0
        inc = fig - 1.75 * bas            # elle bascule en arrière
        d = (-math.cos(a), -math.sin(a))
        ech = ob["echelles"][0]
        _pose(ech, *pied, (0, 0, 0))
        ech.rotation_mode = "XYZ"
        ech.rotation_euler = (-inc, 0, math.atan2(d[1], d[0]) - pi / 2)

        def sur(h, recul=.32):
            return (pied[0] + d[0] * (h * math.sin(inc) - recul * math.cos(inc)), pied[1] + d[1] * (h * math.sin(inc) - recul * math.cos(inc)),
                    pied[2] + h * math.cos(inc) + recul * math.sin(inc))
        h = entre(12.0, 15.9, u) if plan == 0 else 16.1
        x, y, z = sur(h)
        x0, y0, z0 = (pied[0] + d[0] * 5.8, pied[1] + d[1] * 5.8, G.FOSSE1 + 15.2)      # sa place, échelle posée
        saut = .12 * math.sin(u * 26)
        _pose(ob["toi"], x, y, z + (.35 * abs(math.sin(u * 15)) * (u < .42) if plan == 1 else .05 * math.sin(u * 40)),
              (d[1] * -inc * .8 + saut * (plan == 0) * .4, d[0] * inc * .8, 0))
        for i, h2 in enumerate((3.0, 6.5) if plan == 0 else (4.0, 8.5)):
            _pose(ob["amis"][i], *sur(h2 + 2.5 * u * (plan == 0)), (d[1] * -inc * .8, d[0] * inc * .8, 0))
        for i in range(5):                # défenseurs au sommet, qui jettent des pierres
            b = a - .75 + .37 * i
            _pose(ob["ennemis"][i], tx + (r - 1.0) * math.cos(b), ty + (r - 1.0) * math.sin(b), G.H1 + .0, (0, 0, 0))
            ob["ennemis"][i].location.z += .15 * abs(math.sin(u * 14 + i * 2))
            v = (u * 1.6 + i * .23 + .37 * plan) % 1.0
            ps = ob["pierres"][i]
            _pose(ps, tx + (r + .7 + 2.6 * v) * math.cos(b), ty + (r + .7 + 2.6 * v) * math.sin(b), G.H1 + 1.4 - 24 * v * v, (v * 6, v * 4, 0), .5)
        for i, (f, x2, y2) in enumerate(((0, -62, -22), (1, -66, -6), (2, -60, 14))):
            _pose(ob["armee"][f], x2, y2, _course(u, i, .1))
        if plan == 0:
            B.camera((x + entre(-3.4, -21, k), y + entre(-6.2, -47, k), entre(z + 2.4, 19, k)), (entre(x + .7, tx + 12, k), entre(y + .8, 0, k), entre(z + 1.0, 2.5, k)), entre(28, 26, k), flou=.2)
        else:
            B.camera((x0 + entre(-3, -5, k), y0 - entre(17, 20, k), entre(9.5, 10, k)), (entre(x0 + .8, x, k), entre(y0, y, k), entre(6.8, z + 1.0, k)), entre(28, 26, k), flou=.1)
            if u < .8:
                e.append(("TROP COURTE", (tx + (r + .1) * math.cos(a), ty + (r + .1) * math.sin(a), 8.4), "d"))
    elif plan == 2:                      # sous la tour : les étais, puis le feu
        B.soleil.data.color = FROID
        B.soleil_vers((48, 0, -30), 1.5)
        f = G.FOSSE1
        allume = part(u, .60, .72)
        fuite = part(u, .70, 1)
        x = entre(entre(MX - 5.5, MX + 3.6, part(u, .0, .55)), MX - 11.5, fuite)
        _pose(ob["toi"], x, 1.0, f + _course(u, 0, .10), (0, .12 * math.sin(u * 40), 0))
        for i, (a2, y) in enumerate(((5.6, 1.6), (4.6, 2.9), (.6, 2.8), (-3.0, 2.6))):
            _pose(ob["amis"][i], entre(MX + a2, MX - 9 - 1.8 * i, part(u, .55, .95)), y, f + _course(u, i, .06), (0, .30 * max(0, math.sin(u * 45 + i * 1.6)) * (u < .55), 0))
        if u < .70:
            _pose(ob["torche"], x + .45, .75, f + .75, (0, .25, 0))
            _lampe(B, "l1", (x + .5, -.6, f + 1.9), 190)
        for i, q in enumerate(ob["feu"]):
            t = part(u, .58 + .008 * i, .74 + .008 * i)
            if t > .02:
                g = t * (.95 + .35 * math.sin(u * 70 + i * 2.1))
                _pose(q, MX + 5.6 - .56 * i, .7 + 2.6 * ((i * 5) % 7) / 7, f + .02, k=1)
                q.scale = (1.25, 1.25, max(.05, 1.25 * g))
        _lampe(B, "l2", (MX + 2.5, -1.6, f + 1.6), 1500 * allume * (1 + .2 * math.sin(u * 80)))
        _lampe(B, "l3", (MX - 1, 1.6, f + 1.8), entre(120, 700, allume))
        B.camera((MX + entre(1.5, -2.2, k), -entre(15, 29, k), entre(f + 3.0, f + 8.5, k)), (MX + entre(.2, -1.6, k), 0, entre(f + 1.0, f + 5.6, k)), entre(34, 28, k), flou=.12)
        if u > .74:
            e.append(("LA GROSSE TOUR", (MX, -.1, 3.0), "h"))
        elif .12 < u < .55:
            e.append(("ÉTAIS DE BOIS", (MX - .0, .2, f + 2.5), "h"))
    elif plan == 3:                      # la tour s'écroule, le second mur apparaît
        _pose(ob["toi"], entre(-56.5, -55.5, k), -9.0, 0, (0, .16 * math.sin(u * 30) * (u < .5), 0))
        for i, (x, y) in enumerate(((-57, -6.6), (-55.5, -11.4), (-59, -3.6), (-57.5, -1.2))):
            _pose(ob["amis"][i], x, y, _course(u, i, .30) * (u > .3))
        for i, (x, y) in enumerate(((-64, 26), (-66, 9), (-54, 20), (-78, 14))):
            _pose(ob["armee"][i], x, y, _course(u, i, .25) * (u > .3))
        t = part(u, .04, .62)
        _nuee(B, ob["poussiere"], (u - .10) / .72, (-38, 0, -8), 11, 14, 3.6)
        q = part(u, .45, 1)
        B.camera((entre(-66, -69, k), entre(-17, -18, k), entre(4.0, 13.5, q)), (entre(-36, -30, q), entre(-2.5, -1.5, k), entre(1.6, -2.4, q)), entre(29, 30, k), flou=.1)
        if u > .72:
            e.append(("ENCORE UN MUR", (G.PORTE + 1, 9, 12.5), "h"))
    elif plan in (4, 9):                 # le conduit des latrines
        B.soleil.data.color = FROID
        B.soleil_vers((50, 0, -35), 1.9)
        q = part(u, .04, .92) if plan == 4 else 0
        z = entre(.9, 6.35, q)
        if plan == 4:
            _pose(ob["toi"], LX + 1.7 + .10 * math.sin(u * 30), .85, z, (0, .10 * math.sin(u * 30), 0))
        else:                            # il hésite devant la sortie
            _pose(ob["toi"], LX - .9 + .35 * part(u, .2, .5) - .5 * part(u, .6, .8), .8, -.98 + _course(u, 0, .05), (0, .22 * part(u, .15, .45) - .30 * part(u, .55, .75), 0))
        for i in range(3):
            _pose(ob["amis"][i], LX + ((-1.4 if plan == 4 else -3.5) - 1.35 * i), .9 + .5 * (i % 2), -.98 + _course(u, i, .12), (0, .05 * math.sin(u * 20 + i), 0))
        if plan == 4 and u > .30:
            _pose(ob["amis"][0], LX + 1.7 - .1 * math.sin(u * 30), .85, z - 2.5 if z > 3.0 else entre(-.98, .5, part(u, .30, .42)), (0, 0, 0))
        _pose(ob["ennemis"][0], LX + entre(5.2, 3.6, part(u, .3, .95)) if plan == 4 else LX + 4.6, 1.1, 7.42 + _course(u, 3, .05))
        _pose(ob["ennemis"][1], LX + 9.5 + .6 * math.sin(u * 5), 4.5, 7.42)
        _lampe(B, "l1", (LX + 1.7, -1.6, z + 2.2 if plan == 4 else 2.2), 230)
        _lampe(B, "l2", (LX + 7, 2.5, 11.5), 420)
        _lampe(B, "l3", (LX + 9, 3, 5.2), 260)
        if plan == 4:
            B.camera((LX + entre(-1.4, .8, k), -entre(10.5, 12.5, k), z + entre(2.2, 1.9, k)), (LX + entre(1.2, 1.9, k), 0, z + entre(1.5, 1.5, k)), entre(33, 30, k), flou=.1)
            if u > .42:
                e.append(("LES LATRINES", (LX + 2.3, .1, 7.9), "d"))
        else:
            B.camera((LX + entre(-.4, -1.0, k), -entre(14, 10, k), entre(3.6, 1.9, k)), (LX + entre(1.4, -.2, k), 0, entre(2.6, .75, k)), 30, flou=.1)
    elif plan == 5:                      # la courte échelle, la fenêtre
        B.soleil.data.color = FROID
        B.soleil_vers((50, 0, -35), 1.9)
        monte, passe, saute = part(u, .06, .32), part(u, .36, .70), part(u, .72, .86)
        _pose(ob["amis"][0], LX - .75, .8, -.98, (0, .04 * math.sin(u * 30), 0))
        x = entre(entre(LX - 1.9, LX - .72, monte), LX + 2.9, passe) + 1.7 * saute
        z = entre(entre(-.98, .92, monte), 2.72, part(u, .30, .42)) - 2.64 * saute ** 2
        _pose(ob["toi"], x, .8, z + .10 * abs(math.sin(u * 34)) * (passe < 1), (0, entre(0, .55, part(u, .36, .46)) - .55 * part(u, .66, .78), 0))
        for i in range(1, 4):
            _pose(ob["amis"][i], LX - 1.6 - 1.2 * i, .9 + .5 * (i % 2), -.98 + _course(u, i, .10))
        _lampe(B, "l1", (LX - 2.5, -3.5, 4.5), 260)
        _lampe(B, "l2", (LX + 7, 2.5, 5.6), 520)
        _lampe(B, "l3", (LX + 9, 3, 11), 200)
        B.camera((LX + entre(-3.6, 3.8, k), -entre(12.0, 13.5, k), entre(3.6, 3.7, k)), (LX + entre(-.4, 3.4, k), 1, entre(1.5, 2.2, k)), entre(31, 30, k), flou=.1)
        if .30 < u < .74:
            e.append(("LA FENÊTRE", (LX + 1.7, 0, 4.7), "h"))
    elif plan == 6:                      # le pont-levis tombe vers nous
        B.montrer(ch["chatelet"][1], False)
        t = min(1, max(0, (u - .34) / .30)) ** 2
        reb = .05 * math.sin((u - .64) * 40) * math.exp(-(u - .64) * 12) if u > .64 else 0
        ch["pont"].rotation_euler = (0, pi / 2 * .98 * (1 - t) + abs(reb), 0)
        av = part(u, .66, 1)
        _pose(ob["toi"], entre(11.2, 5.5, av), 0, _course(u, 0) * (av > 0), (0, 0, 0))
        for i in range(4):
            _pose(ob["amis"][i], entre(12.3 + .9 * (i // 2), 6.8 + .9 * (i // 2), av), (-1.15, 1.15)[i % 2], _course(u, i + 1) * (av > 0))
        for i in range(4):
            _pose(ob["ennemis"][i], 10.4, (-9.8, 9.8, -12.5, 12.5)[i], 11.5, (0, 0, 0))
        _nuee(B, ob["poussiere"][:22], (u - .60) / .36, (-3, 0, .2), 4.5, 1.5, .9)
        _lampe(B, "l1", (13.5, 0, 4.0), 700 * part(u, .3, .6))
        _lampe(B, "l2", (4, -7, 6), 500)
        B.soleil_vers((52, 0, -62), 3.2)
        B.camera((entre(-14, -9.5, k), entre(-6.5, -4.6, k), entre(6.5, 4.8, k)), (9, 0, entre(4.6, 1.4, k)), entre(29, 27, k), flou=.1)
        if u > .70:
            e.append(("LE PONT-LEVIS", (PO + .1, 0, 6.6), "h"))
    elif plan == 7:                      # la machine contre la haute cour
        X, Y = 26.0, 1.5
        tir = .34
        phi = entre(math.radians(212), math.radians(96), min(1, max(0, (u - .16) / (tir - .16))) ** 2.2) - math.radians(14) * part(u, tir, tir + .12)
        _pose(ob["bati"], X, Y, 0)
        # bras : sa partie longue pointe vers -x au repos (phi = 180°)
        _pose(ob["bras"], X, Y, 6.2, (0, -(phi - pi), 0))
        bout = (X + 9.5 * math.cos(phi), Y, 6.2 + 9.5 * math.sin(phi))
        cible = (42.0, 1.8, 6.5)
        if u < tir:
            _pose(ob["boulet"], bout[0], bout[1], bout[2] + .55, k=1.35)
        elif u < .62:
            v = (u - tir) / (.62 - tir)
            dep = (X + 9.5 * math.cos(math.radians(96)), Y, 6.2 + 9.5 * math.sin(math.radians(96)))
            _pose(ob["boulet"], entre(dep[0], cible[0], v), entre(dep[1], cible[1], v), entre(dep[2], cible[2], v) + 13 * v * (1 - v), (v * 5, v * 7, 0), 1.35)
        _nuee(B, ob["poussiere"], (u - .61) / .55, (41, 2, 0), 6.5, 11, 2.3)
        _pose(ob["toi"], entre(21, 25.5, part(u, .5, .9)), -5.0, .16 * abs(math.sin(u * 18)) * (u > .6), (0, .28 * part(u, .06, .2) - .2 * part(u, .3, .4), 0))
        for i, (x, y) in enumerate(((18.2, -1.6), (23.6, -7.4), (24, 6.0), (16.6, 4.4))):
            _pose(ob["amis"][i], x, y, _course(u, i, .28) * (u > .62))
        for i in range(4):
            x, y = G.feston(7 + i * 1.6, k=1.02)
            _pose(ob["ennemis"][i], x + 1.5, y, 12.0 + .1 * abs(math.sin(u * 9 + i)), k=1 if u < .62 else .001)
        B.soleil_vers((34, 0, -48), 3.8)
        _lampe(B, "l1", (17, -9, 8), 1500)
        B.camera((entre(14.2, 14.8, k), entre(-13, -12.6, k), entre(3.0, 8.6, k)), (entre(26, 36.5, k), entre(-.5, .2, k), entre(2.6, 1.6, k)), entre(20, 25, k), flou=.05)
        if u > .74:
            e.append(("LA BRÈCHE", (42.5, 0, 6.5), "h"))
    elif plan == 8:                      # la bannière au sommet du donjon
        x, y, r = G.DJ
        z = 18.0
        _pose(ob["toi"], x - 1.2, y - 2.6, z + _course(u, 0, .3) * (u > .3))
        mont = part(u, .0, .35)
        _pose(ob["banniere"], x - .3, y - 2.6, z + entre(-3.0, .0, mont), (0, 0, .5 * math.sin(u * 7) * .35))
        for i, (dx, dy) in enumerate(((-3.6, -3.0), (2.4, -4.0), (-3.9, .2), (3.6, -1.4))):
            _pose(ob["amis"][i], x + dx, y + dy, z + _course(u, i + 1, .35) * (u > .3))
        for i, (px, py) in enumerate(((22, 4), (30, -8), (30, 12), (-18, 0), (-62, -10), (-66, 12))):
            _pose(ob["armee"][i], px, py, _course(u, i, .2))
        B.soleil_vers((60, 0, entre(-50, -30, u)), 4.2)
        a = math.radians(entre(-112, -128, k))
        d = entre(15, 66, k)
        B.camera((x + d * math.cos(a), y + d * math.sin(a), entre(24.5, 42, k)), (entre(x - .6, x - 8, k), entre(y - 1.5, y, k), entre(20.0, 6, k)), entre(29, 27, k), flou=.1 * (1 - k))
    return e
