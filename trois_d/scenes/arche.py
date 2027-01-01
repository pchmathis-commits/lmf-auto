"""Charles Godefroy passe sous l'Arc de Triomphe en avion, le 7 août 1919 (décor de Paris : decor_paris.py)."""
import math
import random

from ..base import entre, lisse, part, pi
from .. import decor_ciel as C
from .. import decor_paris as P
from . import pegoud as G

EPISODE = {
    "titre": "Il passe sous l'Arc de Triomphe… en avion, en 1919",
    "accroche": [("EN AVION", 1), ("SOUS L'ARC DE TRIOMPHE", 0)],
    "phrases": [
        {"voix": "Charles Godefroy fonce droit sur l'Arc de Triomphe… en avion !", "plan": 0, "rouge": ["fonce", "avion"]},
        {"voix": "Au défilé de la Victoire, les pilotes doivent marcher. À pied !", "plan": 1, "rouge": ["pilotes", "pied"]},
        {"voix": "Alors lui, il veut voler… sous l'arche.", "plan": 2, "rouge": ["sous", "arche"]},
        {"voix": "Il s'entraîne sous un pont.", "plan": 3, "rouge": ["pont"]},
        {"voix": "Le 7 août, il tourne deux fois autour de l'Arc.", "plan": 4, "rouge": ["7", "août", "deux", "fois"]},
        {"voix": "Il plonge. Et là… un tramway !", "plan": 5, "rouge": ["plonge", "tramway"]},
        {"voix": "Il le frôle : les passagers se jettent au sol !", "plan": 6, "rouge": ["frôle", "sol"]},
        {"voix": "Moins de 3 mètres de chaque côté…", "plan": 7, "rouge": ["3", "mètres"]},
        {"voix": "Il passe ! Deux caméras filment.", "plan": 8, "rouge": ["passe"]},
        {"voix": "La police interdit le film. Lui ? Un simple avertissement.", "plan": 9, "rouge": ["interdit", "avertissement"]},
        {"voix": "Mais il promet à sa famille d'arrêter.", "plan": 10, "rouge": ["promet", "arrêter"]},
        {"voix": "Toi, tu aurais tenu ta promesse ?", "plan": 11, "rouge": ["tenu", "promesse"]},
    ],
    "description": "Le 14 juillet 1919, pour le défilé de la Victoire, les aviateurs doivent passer à pied. Certains le vivent comme un affront. "
                   "Charles Godefroy, environ 500 heures de vol, s'entraîne sous un pont à Miramas, puis décolle de Villacoublay le 7 août 1919, au petit matin. "
                   "Il fait deux fois le tour de l'Arc de Triomphe, plonge, frôle un tramway dont les passagers se jettent au sol, et passe sous la grande arche : "
                   "environ 14,50 m de large, pour un biplan d'environ 9 m d'envergure. Le journaliste Jacques Mortane fait filmer la scène, "
                   "mais la projection est interdite. Godefroy reçoit un simple avertissement et ne volera plus. Et toi, tu aurais tenu ta promesse ?\n\n"
                   "Animation 3D : l'avion, le tramway, le pont, les immeubles et la salle de projection sont schématiques. À ne jamais imiter.",
    "hashtags": ["#ArcDeTriomphe", "#Aviation", "#Paris", "#HistoireDeFrance", "#3D"],
    "sources": ["Aviateurs à pied au défilé, pont, envergure d'environ 9 m, arche de 14,5 m, deux tours, 7 août 1919 : ministère des Armées, archives.defense.gouv.fr, « 7 août 1919 »",
                "Miramas, tramway, passagers au sol, avertissement, projection du film interdite : Aérovfr, « Il y a 100 ans, Charles Godefroy »",
                "Tramway frôlé juste avant l'arche, deux caméras, 500 heures de vol : Historic Wings, « Under the Arc de Triomphe »",
                "Promesse à sa famille : Wikipédia, Charles Godefroy",
                "Grande arche, 29,42 x 14,62 m : Air Journal ; Chemins de mémoire (ministère des Armées)"],
    "musique": "academia.mp3",
}

MATIN, JOUR = (1, .74, .48), (1, .80, .58)
XT = -58.0                            # le tramway traverse ici
RX = 2000.0                           # la rivière et le pont d'entraînement
SX = 2600.0                           # la salle de projection
AX = 3300.0                           # l'aérodrome
NT = 150


def _tramway(B):
    """Motrice ouverte sur les côtés, longue de 9 m suivant y : on voit les passagers. Origine au sol, au centre."""
    vert, creme = B.matiere("tram_vert", (.05, .17, .10), .45), B.matiere("tram_creme", (.68, .62, .48), .5)
    o = B.mailles("tramway")
    o.boite(-1.1, 1.1, -4.8, 4.8, .55, .75, B.BOIS)
    for s in (-1, 1):
        a, b = sorted((s * 1.05, s * 1.12))
        o.boite(a, b, -3.6, 3.6, .75, 1.45, vert)
        o.boite(a, b, -3.6, 3.6, 1.45, 1.52, B.LAITON)
        for i in range(7):
            C.poutre(o, (s * 1.08, -3.6 + 1.2 * i, .75), (s * 1.08, -3.6 + 1.2 * i, 3.0), .07, creme)
        a, b = sorted((s * 4.72, s * 4.82))
        o.boite(-1.05, 1.05, a, b, .55, 1.6, vert)
        o.boite(-.16, .16, min(a, b) - .06, max(a, b) + .06, 1.1, 1.4, B.LAITON)
        for x in (-1, 1):
            C.poutre(o, (x, s * 4.7, .6), (x, s * 4.7, 3.0), .06, creme)
        for y in (-2.2, 2.2):
            o.tube([(s * .72 - .06, 1), (s * .72 + .06, 1)], .42, m=B.NOIR, y=y, z=.42, seg=18)
    o.boite(-1.25, 1.25, -5.0, 5.0, 3.0, 3.14, creme)
    o.boite(-.7, .7, -3.8, 3.8, 3.14, 3.4, creme)
    o.boite(-1.27, 1.27, -5.02, 5.02, 2.86, 3.0, vert)
    return o.fin()


def _serre_tete(B, p):
    o = B.mailles("serre_tete")
    for i in range(4):
        t0, t1 = pi / 2 * i / 4 - .15, pi / 2 * (i + 1) / 4 - .15 * (i < 3)
        o.anneau(0, 0, 0, .245 * math.cos(t0), 1.48 + .245 * math.sin(t0), 1.48 + .245 * math.sin(t1), 0, 2 * pi, B.BOIS, ro1=.245 * math.cos(t1) + 1e-3, seg=20)
    for s in (-1, 1):
        o.tube([(.20, 1), (.27, 1)], .075, m=B.LAITON, y=s * .09, z=1.50, seg=14)
    c = o.fin()
    c.parent = p
    return c


def _ville(B):
    """Place de l'Étoile et avenues dans l'axe."""
    random.seed(1919)
    res, im = [P.arc_de_triomphe(B, 0)], P.immeuble(B)
    im.hide_render = True
    ar = P.arbre(B)
    ar.hide_render = True
    for i in range(30):
        a = 2 * pi * (i + .5) / 30
        if abs(math.cos(a)) > .95 or i % 5 == 2:
            continue
        res.append(P.copie(B, im, (122 * math.cos(a), 122 * math.sin(a), 0), a - pi / 2))
        res.append(P.copie(B, im, (150 * math.cos(a), 150 * math.sin(a), 0), a - pi / 2, random.uniform(.85, .97)))
    for i in range(15):
        for sx in (-1, 1):
            x = sx * (140 + 24 * i)
            for s in (-1, 1):
                for k in range(3):
                    res.append(P.copie(B, im, (x, s * (35 + 25 * k), 0), 0 if s > 0 else pi, 1 if k == 0 else random.uniform(.84, .97)))
    for i in range(28):
        for sx in (-1, 1):
            for y in (21, -21, 29, -29):
                res.append(P.copie(B, ar, (sx * (132 + 12.5 * i), y, 0), random.uniform(0, 6), random.uniform(.75, 1.0)))
    for i in range(48):
        a = 2 * pi * i / 48
        if abs(math.sin(a)) > .2:
            res.append(P.copie(B, ar, (96 * math.cos(a), 96 * math.sin(a), 0), random.uniform(0, 6), random.uniform(.6, .8)))
    chaussee, trottoir = B.matiere("pave", (.17, .165, .165), .8, (1.0, .6)), B.matiere("trottoir", (.33, .30, .26), .85)
    o = B.mailles("sol_etoile")
    o.boite(-500, 500, -200, 200, -14, -.02, B.ROUGE, trottoir)
    o.anneau(0, 0, 0, 86, -.02, .01, 0, 2 * pi, chaussee, seg=96)
    for s in (-1, 1):
        a, b = sorted((s * 70, s * 500))
        o.boite(a, b, -15, 15, -.02, .015, chaussee)
    o.anneau(0, 0, 0, 30, 0, .12, 0, 2 * pi, trottoir, seg=72)
    for s in (-1, 1):                    # rails du tramway
        o.boite(XT + s * .72 - .05, XT + s * .72 + .05, -75, 75, .01, .04, B.ACIER)
    for i in range(36):                  # bornes autour de l'Arc
        a = 2 * pi * i / 36
        if abs(math.sin(a)) > .3:
            o.anneau(29 * math.cos(a), 29 * math.sin(a), 0, .22, .1, 1.0, 0, 2 * pi, B.PIERRE, ro1=.16, seg=10)
    return res + [o.fin(), B.socle(-500, 500, -200, 200, -14)]


def construire(B):
    random.seed(1919)
    ob = B.obj
    B.cam.data.clip_end = 3000
    B.matiere("bois_clair", (.50, .27, .11), .7)
    ob["ville"] = _ville(B)
    ob["avion"], ob["helice"] = C.biplan_v(B)
    ob["assis"] = B.pion(0, 0, 0, B.ROUGE, 1.35)
    ob["assis"].parent, ob["assis"].location = ob["avion"], (-1.15, 0, -.18)
    ob["st_assis"] = _serre_tete(B, ob["assis"])
    ob["st_assis"].scale = (.8, .8, .8)
    ob["heros"] = B.pion(0, 0, 0, B.ROUGE)
    ob["st"] = _serre_tete(B, ob["heros"])
    ob["tram"] = _tramway(B)
    ob["passagers"] = [B.pion(0, 0, 0, m, random.uniform(1.5, 1.72)) for m in (B.NOIR, B.IVOIRE, B.MARINE, B.BOIS, B.IVOIRE, B.NOIR, B.MARINE, B.BOIS)]
    # trajectoire des deux tours
    trace = B.matiere("trace", (.80, .012, .02), lueur=.25)
    ob["trace"] = []
    for i in range(NT):
        c = P.cable(B, trace, .40)
        P.tendre(c, _tour(i / NT)[0], _tour((i + 1) / NT)[0])
        ob["trace"].append(c)
    # défilé : pilotes à pied, foule des deux côtés, drapeaux
    ob["pilotes"] = []
    for i in range(15):
        p = B.pion(0, 0, 0, (B.MARINE, B.BOIS, B.NOIR)[i % 3])
        ob["pilotes"].append((p, _serre_tete(B, p), -1.9 - 1.7 * (i // 3), -1.8 + 1.8 * (i % 3)))
    fo = P.foule(B, 60, 12, 19)
    fo.hide_render = True
    ob["public"] = [P.copie(B, fo, (36 + 12 * i, s * 15.5, .02), random.uniform(0, 6)) for i in range(6) for s in (-1, 1)]
    o = B.mailles("drapeaux")
    for i in range(6):
        for s in (-1, 1):
            x, y = 30 + 12 * i, s * 8.6
            o.anneau(x, y, 0, .09, 0, 8.5, 0, 2 * pi, B.LAITON, seg=8)
            for k, m in enumerate((B.MARINE, B.IVOIRE, B.ROUGE)):
                o.boite(x + .1 + .8 * k, x + .9 + .8 * k, y - .03, y + .03, 6.5, 8.3, m)
    ob["public"].append(o.fin())
    # mesure de l'arche
    mesure = B.matiere("mesure", (.80, .012, .02), lueur=.35)
    o = B.mailles("mesure")
    o.boite(-.12, .12, -7.3, 7.3, -.12, .12, mesure)
    for s in (-1, 1):
        o.boite(-.12, .12, s * 7.2 - .1, s * 7.2 + .1, -1, 1, mesure)
    ob["mesure"] = o.fin()
    # la rivière et son pont
    herbe, berge = B.matiere("herbe", (.10, .18, .055), .95), B.matiere("berge", (.36, .30, .20), .95)
    o = B.mailles("riviere")
    o.boite(RX - 160, RX + 160, -130, 130, -12, -3.5, B.ROUGE, B.EAU)
    o.boite(RX - 160, RX + 160, -130, 130, -3.5, 0, B.EAU)
    for s in (-1, 1):
        a, b = sorted((s * 17, s * 130))
        o.boite(RX - 160.1, RX + 160.1, a, b, -12, 1.6, B.ROUGE, herbe)
        a, b = sorted((s * 15.5, s * 17))
        o.boite(RX - 160, RX + 160, a, b, -4, 1.0, berge)
    ob["pont"] = [o.fin()]
    o = B.mailles("pont", (RX, 0, 0))
    P.arche(o, -46, 46, 15.5, 12.5, 1.6, RX - 3, RX + 3, B.PIERRE)
    o.boite(RX - 3.4, RX + 3.4, -46, 46, 15.5, 15.9, B.QUAI)
    for s in (-1, 1):
        a, b = sorted((s * 3.0, s * 3.4))
        o.boite(RX + a, RX + b, -46, 46, 15.9, 16.9, B.PIERRE)
        for y in (-15.5, 15.5):
            o.boite(RX + min(s * 3, s * 4.2), RX + max(s * 3, s * 4.2), y - 1.3, y + 1.3, -1, 15.5, B.PIERRE)
    ob["pont"].append(o.fin())
    ar = P.arbre(B, 11)
    ar.hide_render = True
    for i in range(110):
        x, y = random.uniform(-150, 150), random.choice((-1, 1)) * random.uniform(21, 120)
        if abs(x) > 8 or abs(y) > 48:
            ob["pont"].append(P.copie(B, ar, (RX + x, y, 1.6), random.uniform(0, 6), random.uniform(.6, 1.15)))
    ob["pont"].append(B.socle(RX - 160, RX + 160, -130, 130, -12))
    # la salle de projection
    ecran = B.matiere("ecran", (.95, .84, .62), lueur=1.5)
    velours = B.matiere("velours", (.10, .018, .03), .9)
    o = B.mailles("salle")
    o.boite(SX - 9, SX + 9, -12, 3, -.5, 0, B.BOIS)
    o.boite(SX - 9, SX + 9, 3, 3.5, 0, 9, B.MARINE)
    o.boite(SX - 3.1, SX + 3.1, 2.86, 3, 2.1, 6.7, B.LAITON)
    o.boite(SX - 2.9, SX + 2.9, 2.8, 2.86, 2.3, 6.5, ecran)
    for s in (-1, 1):                    # rideaux
        for i in range(9):
            a, b = sorted((SX + s * (3.4 + .5 * i), SX + s * (3.85 + .5 * i)))
            o.boite(a, b, 2.5 - .12 * (i % 2), 3, 0, 8.2, velours)
    o.boite(SX - 9, SX + 9, -12, -11.95, -.5, 0, B.ROUGE)
    # image projetée : silhouette de l'arche et de l'avion
    y = 2.78
    for a, b, c, d in ((-2.0, -.75, 2.3, 5.3), (.75, 2.0, 2.3, 5.3), (-2.0, 2.0, 4.75, 5.9), (-2.15, 2.15, 5.3, 5.5)):
        o.boite(SX + a, SX + b, y, y + .02, c, d, B.NOIR)
    for z0, w in ((3.75, .58), (3.45, .5)):
        o.boite(SX - w, SX + w, y - .01, y, z0, z0 + .06, B.NOIR)
    o.boite(SX - .09, SX + .09, y - .01, y, 3.38, 3.85, B.NOIR)
    ob["salle"] = [o.fin()]
    o = B.mailles("croix", (SX, 2.6, 4.4))
    for s in (-1, 1):
        P.oriente(o, SX, 2.6, 4.4, (3.0, .05, .22), s * .72, mesure)
    ob["croix"] = o.fin()
    o = B.mailles("projecteur")
    for a in (0, 2.1, 4.2):
        C.poutre(o, (.5 * math.cos(a), .5 * math.sin(a), 0), (0, 0, 1.25), .03, B.mats["bois_clair"])
    o.boite(-.2, .2, -.4, .4, 1.25, 1.8, B.ACIER)
    for yy in (-.2, .35):
        o.tube([(-.06, 1), (.06, 1)], .33, m=B.NOIR, y=yy, z=2.1, seg=20)
    o.boite(-.09, .09, .4, .62, 1.45, 1.63, B.LAITON)
    ob["projecteur"] = o.fin()
    ob["projecteur"].location = (SX - 2.3, -5.4, 0)
    ob["cinema"] = [G._camera_film(B) for _ in range(2)]
    ob["operateurs"] = [B.pion(0, 0, 0, m) for m in (B.NOIR, B.MARINE)]
    for c, p, (x, y) in zip(ob["cinema"], ob["operateurs"], ((26.5, -6.2), (25, 5.8))):
        c.location, c.rotation_euler, p.location = (x, y, .02), (0, -.12, pi), (x + .75, y, .02)
    ob["gendarmes"] = [G._gendarme(B) for _ in range(2)]
    # l'aérodrome
    o = B.mailles("pre")
    o.boite(AX - 90, AX + 90, -60, 70, -8, 0, B.ROUGE, herbe)
    ob["aero"] = [o.fin(), B.socle(AX - 90, AX + 90, -60, 70, -8), G._hangar(B, AX - 3, 24, 20, 14, 7), G._hangar(B, AX + 20, 26, 20, 14, 7)]
    for i in range(60):
        ob["aero"].append(P.copie(B, ar, (AX + random.uniform(-88, 88), random.uniform(38, 68), 0), random.uniform(0, 6), random.uniform(.7, 1.2)))
    ob["famille"] = [B.pion(0, 0, 0, m, t) for m, t in ((B.IVOIRE, 1.62), (B.MARINE, 1.15), (B.IVOIRE, .95))]
    for k in ("lampe1", "lampe2"):
        ob[k] = B.lampe((0, 0, 0), 0, (1, .72, .45), .6)


def _tour(t):
    """Deux tours autour de l'Arc, puis cap à l'ouest : (point, cap). t de 0 à 1."""
    a = math.radians(-70 + 720 * t)
    r = entre(35, 41, t)
    return (r * math.cos(a), r * math.sin(a), entre(78, 90, t)), a + pi / 2


def _pose(ob, pos, rot=(0, 0, 0)):
    ob.location, ob.rotation_euler, ob.hide_render = pos, rot, False


def _avion(B, pos, cabre=0, roulis=0, cap=0, u=0, pilote=True):
    ob = B.obj
    _pose(ob["avion"], pos, (roulis, -cabre, cap))
    ob["helice"].hide_render = False
    ob["helice"].rotation_euler = (u * 95, 0, 0)
    ob["assis"].hide_render = ob["st_assis"].hide_render = not pilote


def _heros(B, pos, rot=(0, 0, 0)):
    _pose(B.obj["heros"], pos, rot)
    B.obj["st"].hide_render = False


def _lampe(B, nom, pos, e):
    B.obj[nom].location, B.obj[nom].data.energy = pos, e


def _poursuite(B, x, z, k):
    """Image commune au début et à la fin : juste derrière lui, l'Arc en face."""
    B.camera((x - entre(7.6, 6.2, k), -entre(1.9, 1.5, k), z + entre(2.9, 2.5, k)), (x + 9, entre(.15, .1, k), z + entre(-1.3, -.6, k)), 30, flou=.12, avance=3)


def etat(B, plan, u):
    ob = B.obj
    ville = plan in (0, 1, 2, 4, 5, 6, 7, 8, 11)
    B.montrer(ob["ville"], ville)
    B.montrer(ob["public"], plan == 1)
    for p, c, _, _ in ob["pilotes"]:
        B.montrer([p, c], plan == 1)
    B.montrer(ob["pont"], plan == 3)
    B.montrer(ob["salle"] + [ob["projecteur"]], plan == 9)
    for g, c in ob["gendarmes"]:
        B.montrer([g, c], plan == 9)
    B.montrer(ob["aero"] + ob["famille"], plan == 10)
    B.montrer(ob["cinema"] + ob["operateurs"], plan == 8)
    B.montrer([ob["tram"]] + ob["passagers"], plan in (5, 6))
    B.montrer(ob["trace"] + [ob[k] for k in ("avion", "helice", "assis", "st_assis", "heros", "st", "mesure", "croix")], False)
    for k in ("lampe1", "lampe2"):
        ob[k].data.energy = 0
    B.soleil.data.color = MATIN
    B.soleil_vers((58, 0, -62), 4.4)
    B.contre.data.energy = .7
    e = []
    k = lisse(u)
    if plan in (0, 11):                          # derrière lui, l'Arc grandit ; la fin ramène au début
        if plan == 0:
            x, z, q = entre(-118, -34, u), entre(15.5, 9.5, k), k
        else:
            x, z, q = entre(-215, -118, u), entre(23, 15.5, k), 0
        _avion(B, (x, .25 * math.sin(u * 5), z), cabre=-.05, roulis=.10 * math.sin(u * 7), u=u)
        _poursuite(B, x, z, q)
    elif plan == 1:                              # les pilotes, à pied
        x = entre(44, 52, u)
        _heros(B, (x, 0, .09 * abs(math.sin(u * 15))), (0, .05 * math.sin(u * 15), 0))
        for i, (p, _, dx, y) in enumerate(ob["pilotes"]):
            _pose(p, (x + dx, y, .02 + .09 * abs(math.sin(u * 15 + .25 * (i // 3)))), (0, .05 * math.sin(u * 15), 0))
        B.soleil.data.color = JOUR
        B.soleil_vers((50, 0, 62), 4.4)
        B.camera((x + entre(5.6, 8.0, k), entre(-2.6, -1.2, k), entre(1.9, 2.5, k)), (x - 9, entre(.6, .2, k), entre(-.6, .9, k)), 28, flou=.15, avance=8)
        if u > .3:
            e.append(("14 JUILLET 1919", (x - 12, 2.2, 1.9), "h"))
    elif plan == 2:                              # au pied de l'arche, il mesure
        _heros(B, (entre(-24, -21.5, part(u, 0, .5)), entre(-1.6, -.4, part(u, 0, .5)), .12 + .08 * abs(math.sin(u * 20)) * (u < .5)), (0, -.16 * part(u, .5, .75), 0))
        v = part(u, .30, .62)
        _pose(ob["mesure"], (-11.2, 0, 8.6))
        ob["mesure"].scale = (1, max(.01, v), 1)
        ob["mesure"].hide_render = v < .02
        B.camera((entre(-30.5, -33, k), entre(-3.6, -2.6, k), entre(1.7, 2.0, k)), (-11, 0, entre(2.2, 3.6, k)), entre(30, 27, k), flou=.1)
        if u > .55:
            e.append(("14,50 M", (-11.2, 0, 8.7), "h"))
    elif plan == 3:                              # sous le pont
        x = RX + entre(-13, 17, u)
        z = entre(8.2, 5.2, part(u, 0, .45)) + 2.4 * part(u, .75, 1)
        _avion(B, (x, 0, z), cabre=-.04 + .14 * part(u, .7, 1), roulis=.08 * math.sin(u * 9), u=u)
        B.soleil_vers((55, 0, 62), 4.4)
        B.camera((RX + entre(34, 38, k), entre(-9.5, -5, k), entre(3.4, 3.0, k)), (RX + entre(0, 6, k), 0, entre(6.6, 6.2, k)), 32, flou=.15)
    elif plan == 4:                              # deux tours autour de l'Arc
        t = entre(.06, 1, u)
        p, cap = _tour(t)
        _avion(B, p, roulis=-.55, cap=cap, u=u)
        ob["avion"].scale = (2.6,) * 3           # vu de loin : avion agrandi pour rester lisible
        for i, c in enumerate(ob["trace"]):
            c.hide_render = (i + 1) / NT > t - .012
        B.soleil_vers((62, 0, -50), 4.4)
        a = math.radians(entre(200, 226, k))
        B.camera((178 * math.cos(a), 178 * math.sin(a), entre(100, 112, k)), (0, 0, entre(32, 30, k)), 35, flou=.12)
        if u > .55:
            e.append(("2 TOURS", p, "h"))
    elif plan == 5:                              # le piqué, et le tramway qui traverse
        x = entre(-235, -92, u)
        z = entre(44, 10.5, part(u, 0, .95))
        _avion(B, (x, 0, z), cabre=entre(-.30, -.05, part(u, .35, 1)), roulis=.07 * math.sin(u * 9), u=u)
        ty = entre(20, 0, part(u, .0, 1.05))
        _tram(B, ty, 0)
        B.camera((x - entre(8.5, 8.0, k), entre(-2.0, -1.7, k), z + entre(4.6, 4.9, k)), (x + 14, entre(-.2, .1, k), z - entre(5.0, 3.0, k)), entre(28, 33, k), flou=.1, avance=6)
        if u > .45:
            e.append(("UN TRAMWAY", (XT, ty, 3.3), "h"))
    elif plan == 6:                              # il passe juste au-dessus du toit
        x = XT + entre(-15, 7.5, u)
        z = 6.6 + 2.4 * abs(u - .55)
        _avion(B, (x, 0, z), cabre=entre(-.06, .07, k), roulis=.06 * math.sin(u * 8), u=u)
        _tram(B, entre(1.4, .2, k), u)
        B.soleil_vers((54, 0, 48), 4.6)
        B.camera((XT + entre(9.5, 11.5, k), entre(-9.5, -11.5, k), entre(2.0, 2.4, k)), (XT - entre(1.5, 0, k), 0, entre(3.0, 2.6, k)), entre(28, 27, k), flou=.15)
    elif plan == 7:                              # l'arche, dans son dos : les bouts d'ailes contre la pierre
        x = entre(-32, -7.5, u)
        z = 8.4
        _avion(B, (x, 0, z), cabre=0, roulis=.05 * math.sin(u * 8), u=u)
        _lampe(B, "lampe1", (2, 0, 15), 5200)
        B.camera((x - entre(15.5, 14.5, k), entre(-1.6, -.9, k), z + entre(3.0, 2.2, k)), (x + 6, 0, z + entre(-.2, -.3, k)), entre(28, 26, k), flou=.1)
        if u > .30:
            e.append(("MOINS DE 3 M", (x - .2, -4.9, z + 1.0), "h"))
    elif plan == 8:                              # il ressort
        x = entre(-4, 31, u)
        z = 8.4 + 5.5 * part(u, .45, 1)
        _avion(B, (x, 0, z), cabre=.20 * part(u, .4, .9), roulis=.12 * math.sin(u * 8), u=u)
        _lampe(B, "lampe1", (-2, 0, 14), 6000)
        B.soleil_vers((55, 0, 55), 4.4)
        B.camera((entre(42, 47, k), entre(-5.5, -7.5, k), entre(2.4, 2.1, k)), (entre(4, 18, k), 0, entre(6.6, 7.4, k)), entre(30, 29, k), flou=.15)
    elif plan == 9:                              # le film interdit, et un doigt levé pour lui
        q = part(u, .05, .32)
        for i, (g, _) in enumerate(ob["gendarmes"]):
            _pose(g, (SX + (-1, 1)[i] * entre(5.2, (1.9, 1.15)[i], q), (.6, -1.9)[i], .07 * abs(math.sin(u * 24)) * (q < 1)), (0, 0, (0, pi)[i]))
        ob["gendarmes"][1][0].rotation_euler = (0, .14 * math.sin(u * 17) * (u > .5), pi)
        _heros(B, (SX - .45, -2.1, 0), (0, -.10 * part(u, .55, .7), 0))
        v = part(u, .22, .36)
        _pose(ob["croix"], (SX, 2.6, 4.4))
        ob["croix"].scale = (entre(1.8, 1, v),) * 3
        ob["croix"].hide_render = v < .05
        _lampe(B, "lampe1", (SX + 1.5, -6.5, 5.5), 520)
        _lampe(B, "lampe2", (SX - 2.3, -4.6, 2.2), 60)
        B.soleil_vers((50, 0, -20), .5)
        B.camera((SX + entre(-2.2, .8, k), -entre(11.6, 10.2, k), entre(2.8, 2.4, k)), (SX, 1, entre(2.1, 1.5, k)), entre(31, 31, k), flou=.25)
        if .36 < u < .6:
            e.append(("FILM INTERDIT", (SX, 2.6, 6.1), "h"))
    elif plan == 10:                             # il tourne le dos à son avion
        _avion(B, (AX - 1.2, 8.5, 1.55), cabre=.16, cap=-2.5, u=0, pilote=False)
        q = part(u, 0, .6)
        _heros(B, (AX + entre(-1.6, -.5, q), entre(5.2, .5, q), .09 * abs(math.sin(u * 22)) * (q < 1)))
        for i, (p, x, y) in enumerate(zip(ob["famille"], (.75, 1.5, -1.45), (.1, -.5, -.3))):
            _pose(p, (AX + x, y, .22 * abs(math.sin(u * 16 + i)) * (i > 0) * (u > .5)))
        B.soleil.data.color = JOUR
        B.soleil_vers((56, 0, -35), 4.3)
        B.camera((AX + entre(4.2, 2.6, k), -entre(9.6, 7.8, k), entre(2.7, 2.2, k)), (AX + entre(-.4, -.1, k), 3, entre(1.0, .6, k)), 31, flou=.3, avance=2)
    if plan != 4:
        ob["avion"].scale = (1, 1, 1)
    return e


def _tram(B, y, u):
    """Motrice et passagers : ils se jettent à plat ventre ou sautent quand u avance."""
    ob = B.obj
    _pose(ob["tram"], (XT, y, 0))
    for i, p in enumerate(ob["passagers"]):
        q = part(u, .14 + .035 * (i * 3 % 8), .36 + .035 * (i * 3 % 8))
        x0, y0 = (-.45, .45)[i % 2], -3.0 + .86 * i
        if i in (2, 5, 7):                       # ceux-là sautent du côté de la caméra
            _pose(p, (XT + entre(x0, 3.2 + .5 * (i % 3), q), y + y0 - 1.2 * q, entre(.75, .30, q) + 1.3 * math.sin(pi * q)), (0, 1.5 * q, .5 * (i - 4) * q * .3))
        else:
            _pose(p, (XT + x0, y + y0, entre(.75, .98, q)), (1.45 * q * (1 if i % 2 else -1), 0, 0))
