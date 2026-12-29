"""Blondin traverse les gorges du Niagara sur une corde, son imprésario sur le dos (17 août 1859)."""
import math

from ..base import entre, lisse, part, pi
from .. import decor_ciel as C
from .. import decor_niagara as N
from .. import decor_paris as P
from ..decor_eiffel import poutre

EPISODE = {
    "titre": "Niagara : il traverse sur une corde, un homme sur le dos",
    "accroche": [("SUR UNE CORDE", 0), ("UN HOMME SUR LE DOS", 1)],
    "phrases": [
        {"voix": "1859 : Blondin traverse le Niagara sur une corde… un homme sur le dos !", "plan": 0, "rouge": ["corde", "dos"]},
        {"voix": "Dessous, 50 mètres de vide. Jamais de filet.", "plan": 1, "rouge": ["50", "mètres", "jamais"]},
        {"voix": "Ce Français l'a déjà fait seul, un sac sur la tête.", "plan": 2, "rouge": ["français", "sac"]},
        {"voix": "Puis avec une brouette.", "plan": 3, "rouge": ["brouette"]},
        {"voix": "Il y cuira même une omelette !", "plan": 4, "rouge": ["omelette"]},
        {"voix": "Mais ce 17 août, il porte Harry, son imprésario.", "plan": 5, "rouge": ["harry"]},
        {"voix": "Sa consigne ? Si je penche, penche avec moi.", "plan": 6, "rouge": ["penche"]},
        {"voix": "Soudain, un hauban casse… la corde part de côté !", "plan": 7, "rouge": ["casse", "côté"]},
        {"voix": "Blondin tient bon. Il se rue jusqu'aux haubans suivants…", "plan": 8, "rouge": ["tient", "rue"]},
        {"voix": "Et ils arrivent, vivants !", "plan": 9, "rouge": ["vivants"]},
        {"voix": "Toi, tu serais monté sur son dos ?", "plan": 10, "rouge": ["monté"]},
    ],
    "description": "Le 17 août 1859, le funambule français Jean-François Gravelet, dit Blondin, né à Hesdin (Pas-de-Calais), franchit les gorges du Niagara "
                   "avec son imprésario, Harry Colcord, sur le dos. La corde de chanvre mesure 5 centimètres d'épaisseur et environ 400 mètres de long. "
                   "Près de la rive américaine, un hauban cède sous son pied : la corde fait un écart, Blondin retrouve l'équilibre et repart. "
                   "Il avait déjà traversé seul le 30 juin, puis la tête sous un sac et avec une brouette ; une autre fois, il s'arrête au milieu pour cuire une omelette. "
                   "Et toi, tu serais monté sur son dos ?\n\n"
                   "La corde était tendue au-dessus des gorges, en aval des chutes ; selon les sources, elle passait entre 48 et 58 mètres au-dessus de l'eau. "
                   "Animation 3D : les falaises, la position des chutes, la foule et les accessoires sont schématiques.",
    "hashtags": ["#Blondin", "#Niagara", "#Funambule", "#HistoireDeFrance", "#3D"],
    "sources": ["Corde de 1 300 pieds et 2 pouces, 190 pieds au-dessus de la gorge, jamais de filet, sac, brouette, omelette, consigne à Colcord : Smithsonian Magazine, The Daredevil of Niagara Falls",
                "Traversée du 17 août 1859 avec Colcord, hauban rompu, course jusqu'aux haubans suivants : American Heritage, Blondin, Hero of Niagara",
                "Omelette cuite au milieu de la corde, descendue au vapeur : Sports Illustrated, 16 avril 1979",
                "Première traversée, 30 juin 1859, 335 m à 48 m de haut : Guinness World Records",
                "Naissance à Hesdin le 28 février 1824, Colcord porté sur le dos : Blondin Memorial Trust"],
    "musique": "filature.mp3",
}

SOIR = (1, .74, .47)


def _petits(B):
    """Accessoires : sac, brouette, fourneau, poêle, omelette, chapeau."""
    ob = B.obj
    toile = B.matiere("toile_sac", (.42, .31, .17), .95)
    o = B.mailles("sac")
    for r0, r1, a, b in ((.40, .36, .62, 1.15), (.36, .30, 1.15, 1.62), (.30, .12, 1.62, 1.82), (.12, .17, 1.82, 1.95)):
        o.anneau(0, 0, 0, r0, a, b, 0, 2 * pi, toile, ro1=r1, seg=14)
    ob["sac"] = o.fin()
    o = B.mailles("chapeau")
    o.anneau(0, 0, 0, .34, 0, .05, 0, 2 * pi, B.NOIR, seg=22)
    o.anneau(0, 0, 0, .20, .05, .42, 0, 2 * pi, B.NOIR, ro1=.22, seg=22)
    o.anneau(0, 0, 0, .215, .06, .14, 0, 2 * pi, B.ROUGE, seg=22)
    ob["chapeau"] = o.fin(lisser=False)
    o = B.mailles("brouette")                 # roue sur la corde, devant (-x)
    clair = B.matiere("bois_clair", (.50, .27, .11), .7)
    for i in range(16):
        a, b = 2 * pi * i / 16, 2 * pi * (i + 1) / 16
        poutre(o, (.32 * math.cos(a), 0, .34 + .32 * math.sin(a)), (.32 * math.cos(b), 0, .34 + .32 * math.sin(b)), .045, B.ACIER)
        if i % 4 == 0:
            poutre(o, (0, 0, .34), (.32 * math.cos(a), 0, .34 + .32 * math.sin(a)), .025, clair)
    for s in (-1, 1):
        poutre(o, (0, s * .16, .34), (1.75, s * .34, .85), .035, clair)
        poutre(o, (.95, s * .27, .55), (1.05, s * .27, .08), .03, clair)
    q = [(.25, .55), (1.15, .75)]
    for s in (-1, 1):
        o.face([(.25, s * .26, .50), (1.15, s * .30, .72), (1.25, s * .42, 1.12), (.05, s * .38, .98)], None, B.ROUGE)
        o.face([(.25, s * .22, .50), (1.15, s * .26, .72), (1.25, s * .38, 1.12), (.05, s * .34, .98)], None, clair)
    o.face([(.25, -.26, .50), (1.15, -.30, .72), (1.15, .30, .72), (.25, .26, .50)], None, clair)
    o.face([(.25, -.26, .50), (.25, .26, .50), (.05, .38, .98), (.05, -.38, .98)], None, B.ROUGE)
    o.face([(1.15, -.30, .72), (1.15, .30, .72), (1.25, .42, 1.12), (1.25, -.42, 1.12)], None, B.ROUGE)
    ob["brouette"] = o.fin()
    o = B.mailles("fourneau")
    fer = B.matiere("fonte", (.05, .05, .06), .5, metal=.6)
    feu = B.matiere("feu", (1, .28, .04), lueur=11)
    o.boite(-.38, .38, -.30, .30, .18, .80, fer)
    o.boite(-.44, .44, -.36, .36, .80, .86, B.ACIER)
    o.boite(-.24, .24, -.315, -.30, .32, .62, feu)
    for k in range(4):
        o.boite(-.20 + .13 * k, -.17 + .13 * k, -.335, -.31, .30, .64, fer)
    for x in (-.32, .32):
        for y in (-.24, .24):
            o.boite(x - .03, x + .03, y - .03, y + .03, 0, .18, fer)
    o.anneau(.24, .16, 0, .075, .86, 1.85, 0, 2 * pi, fer, seg=14)
    o.anneau(.24, .16, 0, .13, 1.85, 1.95, 0, 2 * pi, fer, ro1=.05, seg=14)
    ob["fourneau"] = o.fin()
    o = B.mailles("poele")
    o.anneau(0, 0, .27, .29, 0, .07, 0, 2 * pi, fer, seg=26)
    o.anneau(0, 0, 0, .28, 0, .02, 0, 2 * pi, fer, seg=26)
    poutre(o, (.28, 0, .05), (.85, 0, .13), .022, fer)
    ob["poele"] = o.fin()
    o = B.mailles("omelette")
    jaune, dore = B.matiere("oeuf", (.95, .60, .06), .45, lueur=.12), B.matiere("dore", (.62, .27, .03), .6)
    n = 22
    bord = [(.24 * (1 + .09 * math.sin(3 * a) + .05 * math.sin(7 * a)) * math.cos(a), .24 * (1 + .09 * math.sin(3 * a) + .05 * math.sin(7 * a)) * math.sin(a))
            for a in [2 * pi * i / n for i in range(n)]]
    for (xa, ya), (xb, yb) in zip(bord, bord[1:] + bord[:1]):
        o.face([(xa * .85, ya * .85, .05), (xb * .85, yb * .85, .05), (0, 0, .065)], None, jaune)
        o.face([(xa, ya, .025), (xb, yb, .025), (xb * .85, yb * .85, .05), (xa * .85, ya * .85, .05)], None, dore)
        o.face([(xb, yb, .02), (xa, ya, .02), (0, 0, .01)], None, dore)
    ob["omelette"] = o.fin()
    fum = B.matiere("fumee", (.72, .72, .74), 1)
    ob["fumee"] = []
    for i in range(12):
        o = B.mailles("bouffee")
        for k in range(7):
            t0, t1 = -pi / 2 + pi * k / 7, -pi / 2 + pi * (k + 1) / 7
            o.anneau(0, 0, 0, math.cos(t0) + 1e-3, math.sin(t0), math.sin(t1), 0, 2 * pi, fum, ro1=math.cos(t1) + 1e-3, seg=16)
        ob["fumee"].append(o.fin(lisser=True))


def construire(B):
    B.cam.data.clip_end = 6000
    ob = B.obj
    ob["gorge"] = N.gorge(B)
    ob["nuages"] = C.nuages(B, [(-150, 900, 330, 60), (120, 980, 420, 75), (330, 900, 250, 60), (-380, 900, 470, 80), (20, 1000, 560, 60), (520, 500, 330, 70), (640, 60, 260, 60),
                                 (560, -260, 400, 70), (-640, 200, 300, 70), (-600, -60, 420, 70)])
    for n in ob["nuages"]:
        n.visible_shadow = False
    ob["rives"] = N.rives(B)
    ob["cordages"] = N.cordages(B)
    ob["vapeur"], ob["sillage"] = N.vapeur(B)
    _petits(B)
    ob["blondin"] = B.pion(0, 0, 0, B.ROUGE)
    ob["harry"] = B.pion(0, 0, 0, B.IVOIRE, 1.55)
    ob["chapeau"].parent = ob["harry"]
    ob["chapeau"].location = (0, 0, 1.49)
    o = B.mailles("sangles")                 # deux boucles passées aux épaules
    for s in (-1, 1):
        poutre(o, (-.10, s * .20, 1.22), (.50, s * .26, .62), .03, B.NOIR)
        poutre(o, (-.16, s * .20, 1.22), (.42, s * .26, .30), .03, B.NOIR)
    ob["sangles"] = o.fin()
    o = B.mailles("balancier")
    for a, b, r in ((-4.0, -1.4, .038), (-1.4, 1.4, .048), (1.4, 4.0, .038)):
        poutre(o, (0, a, 0), (0, b, 0), r, B.mats["bois_clair"])
    for s in (-1, 1):
        o.boite(-.05, .05, s * 3.92 - .12, s * 3.92 + .12, -.05, .05, B.ROUGE)
    ob["balancier"] = o.fin()
    ob["bout"] = [P.cable(B, B.IVOIRE, .028) for _ in range(12)]          # hauban rompu qui fouette
    ob["lampe"] = B.lampe((0, 0, 0), 0, (1, .80, .58), .5)
    ob["lampe2"] = B.lampe((0, 0, 0), 0, (1, .45, .15), .2)


def _pose(ob, pos, rot=(0, 0, 0), k=1):
    ob.location, ob.rotation_euler, ob.hide_render = pos, rot, False
    ob.scale = (k, k, k) if isinstance(k, (int, float)) else k


def _homme(B, x, y, z, pench=0.0, pas=0.0, harry=False, decale=0.0, barre=0.0, balancier=True):
    """Blondin sur la corde, tourné vers -x. pench : roulis (radians) ; Harry penche avec lui."""
    ob = B.obj
    haut = abs(math.sin(pas)) * .07
    s, c = math.sin(pench), math.cos(pench)
    av = .07 * math.sin(pas)
    _pose(ob["blondin"], (x, y, z + .06 + haut), (pench, av - .04, 0))

    def P3(dx, dy, dz):
        return (x + dx, y + dy * c - dz * s, z + .06 + haut + dy * s + dz * c)
    if harry:
        _pose(ob["harry"], P3(.41, 0, .52), (pench + decale, -.20, 0))
        ob["chapeau"].hide_render = False
        _pose(ob["sangles"], P3(0, 0, 0), (pench, 0, 0))
    if balancier:
        _pose(ob["balancier"], P3(-.32, 0, .98), (pench * .6 + barre, 0, 0))


def _lampe(B, pos, e, nom="lampe"):
    B.obj[nom].location, B.obj[nom].data.energy = pos, e


def _duo(B, u, t):
    """Première et dernière image : tout près du duo, le vide et les chutes derrière."""
    x = -22 - 3.2 * t
    z = N.hc(x)
    _homme(B, x, 0, z, .11 * math.sin(t * 5.2), t * 11, True)
    _lampe(B, (x - 2.6, -3.2, z + 3.0), 190)
    return x, z


def etat(B, plan, u):
    ob = B.obj
    B.montrer([ob[k] for k in ("blondin", "harry", "chapeau", "sangles", "balancier", "sac", "brouette", "fourneau", "poele", "omelette", "vapeur", "sillage")]
              + ob["fumee"] + ob["bout"], False)
    for k in ("lampe", "lampe2"):
        ob[k].data.energy = 0
    B.soleil.data.color = SOIR
    B.soleil_vers((57, 0, -36), 4.6)
    B.contre.data.energy = 1.0
    N.couler(B, plan * 3 + u * 3)
    k = lisse(u)
    dy, dz, casse = (lambda x: 0.0), (lambda x: 0.0), None
    e = []
    if plan in (0, 10):
        t = u if plan == 0 else u - 1.0
        x, z = _duo(B, u, t)
        q = lisse(max(0, (u - .30) / .70)) if plan == 0 else 1 - lisse(min(1, u / .85))
        far = q if plan == 0 else q * .55
        B.camera((x + entre(-1.6, 3.6, far), -entre(5.4, 15.5, far), z + entre(2.0, 4.4, far)), (x + entre(.25, .7, far), entre(0, 4, far), z + entre(1.25, .75, far)),
                 entre(31, 27, far), flou=entre(.25, .08, far))
    elif plan == 1:                       # à la verticale : la corde, et tout en bas la rivière
        x = -20 - 2.5 * u
        z = N.hc(x)
        _homme(B, x, 0, z, .10 * math.sin(u * 6), u * 10, True)
        _lampe(B, (x - 1.5, -2.2, z + 4), 160)
        _pose(ob["vapeur"], (entre(-16, -12, u), entre(-2, 12, u), 0), (0, 0, -.25))
        B.camera((x - entre(2.2, 3.4, k), -entre(3.4, 5.4, k), z + entre(5.5, 10.5, k)), (x + .6, entre(.4, 1.6, k), z - entre(2.0, 2.4, k)), entre(26, 25, k), flou=.10)
        if u > .28:
            e.append(("50 M DE VIDE", (x + 9, 6, 24), "h"))
    elif plan == 2:                       # à l'aveugle
        x = -34 - 4 * u
        z = N.hc(x)
        p = .10 * math.sin(u * 8)
        _homme(B, x, 0, z, p, u * 13)
        _pose(ob["sac"], tuple(ob["blondin"].location), tuple(ob["blondin"].rotation_euler), (1.04, 1.04, 1.02))
        _lampe(B, (x - 2.5, -3, z + 3.2), 170)
        B.camera((x - entre(5.4, 3.6, k), -entre(5.4, 4.0, k), z + entre(1.2, 2.0, k)), (x, 1, z + entre(1.3, 1.3, k)), 31, flou=.30)
        if u > .35:
            e.append(("IL NE VOIT RIEN", (x, -.1, z + 1.75), "h"))
    elif plan == 3:                       # la brouette
        x = -48 - 4 * u
        z = N.hc(x)
        p = .05 * math.sin(u * 8)
        _homme(B, x, 0, z, p, u * 13, balancier=False)
        _pose(ob["brouette"], (x - 1.95, 0, N.hc(x - 1.95) + .06), (p, -.02, 0))
        _lampe(B, (x - 3.4, -3, z + 3.0), 180)
        B.camera((x - entre(2.2, 1.0, k), -entre(4.6, 6.2, k), z + entre(1.7, 2.1, k)), (x - .85, .5, z + 1.1), entre(30, 31, k), flou=.22)
    elif plan == 4:                       # l'omelette saute au-dessus du vide
        x = 0.0
        z = N.hc(x)
        _homme(B, x + .95, 0, z, .03 * math.sin(u * 9), 0, balancier=False)
        _pose(ob["fourneau"], (x - .25, 0, z + .02), (.02 * math.sin(u * 7), 0, 0), 1.1)
        v = max(0, math.sin(pi * part(u, .30, .86)))
        saut = 4 * ((u - .30) / .52) * (1 - (u - .30) / .52) if .30 < u < .82 else 0
        px, pz = x - .38, z + 1.02 + .22 * v * 0
        _pose(ob["poele"], (px, -.05, pz + .05 * math.sin(u * 40) * (u < .3)), (0, .10 * math.sin(pi * part(u, .22, .40)), 0), 1.15)
        _pose(ob["omelette"], (px, -.05, pz + .02 + 1.15 * max(0, saut)), (.35 * math.sin(pi * min(1, max(0, (u - .30) / .52))), 2 * pi * min(1, max(0, (u - .30) / .52)), 0), 1.15)
        for i, f in enumerate(ob["fumee"][:9]):
            q = (u * 1.1 + i / 9) % 1
            _pose(f, (x + .02 + 1.3 * q, .18 + .5 * q, z + 2.2 + 2.6 * q), k=(.10 + .42 * q) * (1 - max(0, q - .8) * 4))
        _pose(ob["balancier"], (x + .5, 0, z + .13), (0, 0, .25))
        _lampe(B, (x - 2.0, -2.8, z + 2.6), 120)
        _lampe(B, (x - .3, -.75, z + .5), 22, "lampe2")
        B.camera((x - entre(1.6, .5, k), -entre(5.0, 4.3, k), z + entre(2.3, 1.9, k)), (x + .25, .3, z + entre(1.15, 1.32, k)), entre(32, 31, k), flou=.28)
    elif plan == 5:                       # le départ, depuis la rive canadienne, foule derrière
        x = 159 - 9 * k
        z = N.hc(x)
        _homme(B, x, 0, z, .05 * math.sin(u * 7), u * 12, True)
        _lampe(B, (x - 3.4, -3.2, z + 3), 260)
        B.soleil_vers((58, 0, -50), 3.8)
        B.camera((x - entre(4.4, 6.4, k), -entre(3.8, 5.0, k), z + entre(1.6, 2.4, k)), (x + entre(.4, 2.4, k), 0, z + entre(1.4, 1.2, k)), 30, flou=.25)
        if u > .35:
            e.append(("HARRY COLCORD", (x + .55, 0, z + 2.55), "d"))
    elif plan == 6:                       # ils penchent ensemble
        x = -4 - 1.6 * u
        z = N.hc(x)
        p = .30 * math.sin(u * 2 * pi * 1.15 - .4)
        _homme(B, x, 0, z, p, u * 6, True, decale=0)
        _lampe(B, (x - 3.6, -2.0, z + 3), 200)
        B.camera((x - entre(6.6, 5.0, k), -entre(1.9, 1.2, k), z + entre(1.5, 1.7, k)), (x + 1, 0, z + entre(1.15, 1.25, k)), entre(28, 29, k), flou=.22)
    elif plan == 7:                       # le hauban claque : la corde se dérobe
        xc = -N.DEMI + 0
        x = -73.2 - .8 * u * (u < .5)
        ic = 12
        t = max(0, u - .30)
        amp = (math.exp(-2.2 * t) * math.sin(t * 15)) if u > .30 else 0

        def dy(X):
            return 1.5 * amp * math.exp(-((X - x) / 24) ** 2)
        zz = N.hc(x)
        casse = (ic, -1, -1) if u > .30 else None
        y = dy(x)
        p = -.42 * math.exp(-1.6 * t) * math.sin(t * 13 + .3) if u > .30 else .05 * math.sin(u * 9)
        _homme(B, x, y, zz, p, u * 14 * (u < .3), True, barre=-p * 1.3)
        if u > .30:                       # le bout cassé fouette dans le vide
            a = (x + .3, y, zz)
            ang = entre(-.35, -2.2, part(u, .30, .80)) + .3 * math.sin(t * 20)
            pt = a
            for j, c in enumerate(ob["bout"]):
                aa = ang + .09 * j * math.sin(t * 14 + 2.4) - .05 * j
                s = (pt[0] - .52 * .5, pt[1] - .52 * math.cos(aa), pt[2] + .52 * math.sin(aa))
                P.tendre(c, pt, s)
                pt = s
        _lampe(B, (x - 3, y - 3.4, zz + 3), 210)
        B.camera((x - entre(5.6, 5.2, k), -entre(6.8, 5.0, k), zz + entre(2.8, 2.9, k)), (x + .2, y * .5, zz + entre(.9, 1.0, k)), 29, flou=.22)
        if u > .36:
            e.append(("LE HAUBAN CASSE", (x + .1, y - .7, zz - .35), "b"))
    elif plan == 8:                       # la ruée
        x = -76 - 11 * u ** 1.15
        z = N.hc(x)
        dy = (lambda X: .22 * math.sin(u * 22) * math.exp(-((X - x) / 20) ** 2))
        casse = (12, -1, -1)
        _homme(B, x, dy(x), z, .16 * math.sin(u * 21), u * 26, True)
        ob["blondin"].rotation_euler[1] = -.16
        _lampe(B, (x - 3.4, -3, z + 3), 210)
        B.camera((x + entre(2.6, 4.6, k), -entre(5.0, 6.4, k), z + entre(1.9, 2.4, k)), (x - entre(.7, 1.5, k), .4, z + 1.15), 28, flou=.16)
    else:                                 # plan 9 : la rive américaine, la foule en délire
        x = entre(-160.5, -169.5, part(u, 0, .72))
        z = N.hc(max(-N.DEMI, x)) + (0 if x > -167.5 else -.25)
        saut = .35 * abs(math.sin(u * 16)) * (u > .72)
        _homme(B, x, 0, z + saut, .05 * math.sin(u * 9), u * 22 * (u < .72), True, barre=.25 * math.sin(u * 14) * (u > .72))
        for i, r in enumerate(ob["rives"][:-1]):
            r.location.z = 64 + .32 * abs(math.sin(u * 13 + i * 1.7))
        _lampe(B, (x + 3.6, -3.4, z + 3.4), 260)
        B.soleil_vers((58, 0, 55), 4.4)
        B.camera((x + entre(4.6, 2.4, k), -entre(7.0, 5.8, k), z + entre(2.2, 2.0, k)), (x - entre(1.6, .9, k), .2, z + entre(1.2, 1.35, k)), 29, flou=.22)
    N.tendre_corde(ob["cordages"], dy, dz, casse)
    return e
