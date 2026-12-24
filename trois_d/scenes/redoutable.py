"""Le Redoutable, premier sous-marin nucléaire lanceur d'engins français, coupé dans sa longueur (aménagement schématique)."""
import math
import random

from ..base import entre, lisse, part, pi

EPISODE = {
    "titre": "70 jours enfermé dans ce sous-marin : tu tiendrais ?",
    "accroche": [("70 JOURS", 1), ("ENFERMÉ ICI", 0)],
    "phrases": [
        {"voix": "Tu vas passer 70 jours enfermé ici. Tu tiendrais ?", "plan": 0, "rouge": ["70", "jours", "enfermé"]},
        {"voix": "C'est Le Redoutable, le premier sous-marin nucléaire français.", "plan": 1, "rouge": ["redoutable", "nucléaire"]},
        {"voix": "À bord, 135 hommes… et pas un rayon de soleil.", "plan": 2, "rouge": ["135", "soleil"]},
        {"voix": "Ta chambre ? Tu la partages à 12.", "plan": 4, "rouge": ["12"]},
        {"voix": "Tes voisins : des torpilles, le poste central… et 16 missiles nucléaires.", "plan": 3, "rouge": ["torpilles", "16", "missiles"]},
        {"voix": "Pour toute nouvelle de ta famille : 20 mots, tous les dix jours.", "plan": 5, "rouge": ["20", "mots"]},
        {"voix": "Et seules les bonnes nouvelles ont le droit de passer.", "plan": 5, "rouge": ["bonnes"]},
        {"voix": "Aujourd'hui, il est à sec, à Cherbourg, et tu peux monter à bord. Alors… tu aurais tenu ?", "plan": 6, "rouge": ["cherbourg", "tenu"]},
    ],
    "description": "Le Redoutable, premier sous-marin nucléaire lanceur d'engins français, en animation 3D : 128 m de long, "
                   "10,60 m de large, 16 missiles, 135 hommes, 70 jours de patrouille. Il se visite à la Cité de la Mer, à Cherbourg. "
                   "L'aménagement intérieur est schématique.",
    "hashtags": ["#SousMarin", "#LeRedoutable", "#MarineNationale", "#Cherbourg", "#3D"],
    "sources": ["Cité de la Mer, dossier de presse Le Redoutable : citedelamer.com/wp-content/uploads/2017/05/dp-redoutable.pdf",
                "Universalis, « Redoutable (Le), sous-marin »", "Europe 1, à bord du Redoutable", "Paris ZigZag, visite du Redoutable"],
    "musique": "enquete.mp3",
}

R, EP = 5.3, .42
AVANT, ARRIERE = 54, -52
PROFIL = [(-64, .10), (-60, .30), (-56, .55), (-52, .74), (-44, .92), (-36, 1), (-20, 1), (0, 1), (20, 1), (40, 1), (48, .97), (54, .86)]
NEZ = [(54, .86), (57, .74), (60, .56), (62.4, .34), (63.6, .16), (64, .01)]
CLOISONS = [-52, -38, -26, 3.5, 25, 39, 53.6]
SOL_Z = -9.2


def rayon(x):
    for (a, fa), (b, fb) in zip(PROFIL + NEZ[1:], (PROFIL + NEZ[1:])[1:]):
        if a <= x <= b:
            return R * (fa + (fb - fa) * (x - a) / (b - a))
    return 0


def construire(B):
    random.seed(1967)
    coque = B.matiere("coque", (.055, .065, .085), .42)
    paroi = B.matiere("paroi", (.42, .46, .44), .7)
    matelas = B.matiere("matelas", (.09, .16, .36), .8)
    corps = B.mailles("coque")
    milieu = [p for p in PROFIL if p[0] >= ARRIERE]
    corps.tube([p for p in PROFIL if p[0] <= ARRIERE], R, m=coque)
    corps.tube(NEZ, R, m=coque)
    corps.tube(milieu, R, coupe=paroi, m=coque, a0=-pi / 2, a1=pi / 2, epaisseur=EP, rouge=B.ROUGE)
    # kiosque et ses barres de plongée, dérive et hélice
    prof = [(0, .55), (1.2, 1.15), (4, 1.35), (7, 1.05), (9, .12)]
    for (xa, wa), (xb, wb) in zip(prof, prof[1:]):
        for s in (-1, 1):
            q = [(9 + xa, s * wa, 4.6), (9 + xb, s * wb, 4.6), (9 + xb, s * wb, 11.4), (9 + xa, s * wa, 11.4)]
            corps.face(q if s < 0 else q[::-1], None, coque)
        corps.face([(9 + xa, -wa, 11.4), (9 + xb, -wb, 11.4), (9 + xb, wb, 11.4), (9 + xa, wa, 11.4)], None, coque)
    corps.face([(9, .55, 4.6), (9, -.55, 4.6), (9, -.55, 11.4), (9, .55, 11.4)], None, coque)
    corps.boite(12.2, 14.8, -5.2, 5.2, 8.5, 8.8, coque)
    corps.boite(-61.5, -57.5, -.22, .22, -7.2, 7.4, coque)
    corps.boite(-61.5, -57.8, -7, 7, -.22, .22, coque)
    for i in range(7):
        a = 2 * pi * i / 7
        c, s = math.cos(a), math.sin(a)
        corps.face([(-64.3, -.5 * s, .5 * c), (-64.8, .5 * s, -.5 * c), (-65.3, 2.7 * c + .7 * s, 2.7 * s - .7 * c),
                    (-64.5, 2.7 * c - .7 * s, 2.7 * s + .7 * c)], None, B.LAITON)
    B.obj["coque"] = corps.fin()
    # la moitié avant se détache en 8 tronçons
    B.obj["porte"] = []
    bornes = [ARRIERE + (AVANT - ARRIERE) * i / 8 for i in range(9)]
    for a, b in zip(bornes, bornes[1:]):
        pts = [(a, rayon(a) / R)] + [p for p in PROFIL if a < p[0] < b] + [(b, rayon(b) / R)]
        o = B.mailles("porte", ((a + b) / 2, 0, 0))
        o.tube(pts, R, coupe=paroi, m=coque, a0=pi / 2, a1=3 * pi / 2, epaisseur=EP, rouge=B.ROUGE)
        B.obj["porte"].append(o.fin())
    # cloisons, ponts : tout ce que tranche le plan de coupe est rouge
    o = B.mailles("cloisons")
    for x in CLOISONS:
        r = (rayon(x) - EP) / R
        o.tube([(x, .001), (x, r), (x + .32, r), (x + .32, .001)], R, m=paroi, a0=-pi / 2, a1=pi / 2)
        o.boite(x, x + .32, -.05, 0, -r * R, r * R, B.ROUGE)

    def pont(x0, x1, z):
        w = math.sqrt(max(.1, (min(rayon(x0), rayon(x1)) - EP) ** 2 - z * z))
        o.boite(x0, x1, 0, w, z - .14, z, B.DALLE)
        o.boite(x0, x1, -.05, 0, z - .2, z, B.ROUGE)
    for x0, x1 in [(3.8, 25), (25.3, 39), (39.3, 53.6)]:
        for z in (-2.7, 0, 2.6):
            pont(x0, x1, z)
    for x0, x1 in [(-51.7, -38), (-37.7, -26), (-25.7, 3.5)]:
        pont(x0, x1, -3.6 if x0 > -30 else -2.4)
    # torpilles (avant)
    for z, y in [(.75, .8), (.75, 1.9), (1.6, .8), (1.6, 1.9)]:
        o.tube([(41, .01), (41.1, .55), (46.4, 1), (46.9, .8), (47.2, .01)], .29, m=B.ACIER, y=y, z=z, seg=20)
        o.tube([(48.6, .4), (48.6, 1), (53.6, 1)], .42, m=B.LAITON, y=y, z=z, seg=20)
    for x in (42.2, 45.4):
        o.boite(x, x + .25, .3, 2.4, 0, 2.0, B.NOIR)
    # couchettes : 12 par chambre
    for z0 in (-2.7, 0, 2.6):
        for k in range(4 if z0 != 2.6 else 0):
            for n in range(3):
                x, z = 26.4 + 3.1 * k, z0 + .35 + .72 * n
                o.boite(x, x + 2.3, 1.1, 2.0, z, z + .08, B.ACIER)
                o.boite(x + .05, x + 2.25, 1.15, 1.95, z + .08, z + .24, matelas)
                o.boite(x + .1, x + .5, 1.2, 1.9, z + .24, z + .36, B.IVOIRE)
            o.boite(26.32 + 3.1 * k, 26.4 + 3.1 * k, 1.1, 2.0, z0, z0 + 2.3, B.ACIER)
    for k in range(3):       # réfectoire au-dessus
        o.boite(27 + 4 * k, 29 + 4 * k, .7, 1.6, 3.3, 3.4, B.BOIS)
        o.boite(27.9 + 4 * k, 28.1 + 4 * k, 1.05, 1.25, 2.6, 3.3, B.ACIER)
    # poste central sous le kiosque
    voyant = B.matiere("voyant", (1, .05, .03), lueur=5)
    for k in range(6):
        x = 5 + 3.3 * k
        o.boite(x, x + 2.2, 2.2, 3.2, 0, 1.15, B.ACIER)
        o.boite(x + .15, x + 2.05, 2.1, 2.2, .75, 1.05, voyant)
    o.anneau(13, .9, 0, .16, 0, 13.6, 0, 2 * pi, B.LAITON, seg=16)
    o.anneau(15, .9, 0, .13, 0, 12.8, 0, 2 * pi, B.LAITON, seg=16)
    for k in range(4):
        o.boite(5 + 5 * k, 8 + 5 * k, 1.3, 2.6, -2.7, -1.1, B.ACIER)
    # seize missiles, deux rangées de huit
    for i in range(8):
        for y in (-1.75, 1.75):
            x = -23.2 + 3.4 * i
            o.anneau(x, y, 0, .86, -3.6, 2.7, 0, 2 * pi, B.IVOIRE, seg=28)
            o.anneau(x, y, 0, .87, 1.6, 1.95, 0, 2 * pi, B.ROUGE, seg=28)
            o.anneau(x, y, 0, .86, 2.7, 3.9, 0, 2 * pi, B.IVOIRE, ro1=.45, seg=28)
            o.anneau(x, y, 0, .45, 3.9, 4.5, 0, 2 * pi, B.IVOIRE, ro1=.05, seg=28)
    o.boite(-25.7, 3.5, -2.8, 0, -3.76, -3.6, B.DALLE)
    o.boite(-25.7, 3.5, -2.85, -2.8, -3.8, -3.6, B.ROUGE)
    # réacteur et machines (volumes schématiques)
    o.anneau(-32, 2, 0, 1.9, -2.4, 1.8, 0, 2 * pi, B.ACIER, seg=36)
    o.anneau(-32, 2, 0, 1.9, 1.8, 3.1, 0, 2 * pi, B.ACIER, ro1=.8, seg=36)
    for x in (-36.2, -28.2):
        o.anneau(x, 2, 0, .8, -2.4, 2.6, 0, 2 * pi, B.LAITON, seg=24)
    o.tube([(-50, .4), (-49, .7), (-46, 1), (-42, 1), (-40, .6)], 1.5, m=B.ACIER, y=1.7, z=-.6, seg=30)
    o.tube([(-60, 1), (-49, 1)], .28, m=B.LAITON, y=0.4, z=0, seg=16)
    B.obj["dedans"] = [o.fin()]
    marins = []
    for z, xs, y in [(0, [6.2, 9.8, 16.6, 19.4], 1.3), (2.6, [28, 32.4, 36.2], .5), (-2.7, [6.8, 17.4], .7), (0, [43.6, 49.4], .35),
                     (-3.6, [-21.5, -8], .5), (-2.4, [-43.8, -29.6], .4), (0, [38.2], .6), (-2.7, [37.8], .6)]:
        marins += [B.pion(x, y, z, random.choice([B.ROUGE, B.NOIR, B.IVOIRE])) for x in xs]
    B.obj["dedans"] += marins
    B.obj["lampes"] = [(B.lampe((x, 1.0, z), 0, c), e) for x, z, e, c in [
        (46, 2.35, 260, (1, .62, .3)), (32, 2.3, 200, (1, .62, .3)), (32, -.35, 200, (1, .62, .3)), (32, 4.5, 150, (1, .62, .3)),
        (8, 2.3, 190, (1, .10, .05)), (20, 2.3, 190, (1, .10, .05)), (14, -.4, 160, (1, .62, .3)),
        (-4, 4.2, 330, (1, .72, .45)), (-18, 4.2, 330, (1, .72, .45)), (-32, 4.2, 300, (.55, .9, .8)), (-45, 2.6, 260, (1, .62, .3))]]
    # cale sèche : fond, bers, quais bas
    o = B.mailles("cale")
    o.boite(-78, 78, -24, 17, SOL_Z - 1, SOL_Z, B.QUAI, B.SOL)
    for x in range(-48, 50, 12):
        o.boite(x, x + 1.4, -3.6, 3.6, SOL_Z, -rayon(x) + .9, B.BOIS)
    B.obj["cale"] = [o.fin(), B.socle(-78, 78, -24, 17, SOL_Z - 1)]
    o = B.mailles("mer")
    o.boite(-78, 78, -30, 30, -11, 1.4, B.EAU)
    B.obj["mer"] = o.fin()
    B.obj["village"] = [B.pion(-6 + 1.55 * (i % 15), -8 - 1.55 * (i // 15), SOL_Z, [B.MARINE, B.IVOIRE, B.ROUGE][(i % 15) // 5]) for i in range(135)]
    B.obj["visiteurs"] = [B.pion(random.uniform(-55, 60), random.uniform(-19, -8), SOL_Z, random.choice([B.NOIR, B.IVOIRE, B.ROUGE])) for _ in range(34)]


def _porte(B, f):
    """f(i) : ouverture (0 fermée, 1 disparue) du tronçon i, compté depuis l'arrière."""
    for i, o in enumerate(B.obj["porte"]):
        q = f(i)
        o.location.y, o.location.z = -13 * q, -3 * q
        o.scale = (max(1 - q, .001),) * 3
        o.hide_render = q > .985


def etat(B, plan, u):
    ob = B.obj
    mer = plan == 1
    B.montrer(ob["cale"], not mer)
    B.montrer(ob["mer"], mer)
    B.montrer(ob["village"], plan == 2)
    B.montrer(ob["visiteurs"], plan == 6)
    B.montrer(ob["dedans"], not mer)
    _porte(B, lambda i: 0 if mer else 1)
    lum = 1.0
    B.soleil_vers((58, 0, -30), 3.2)
    e = []
    if plan == 0:                      # collé à la couchette, puis on recule : tu es au fond d'un sous-marin
        k = part(u, .22, 1)
        B.soleil_vers((58, 0, -30), entre(.5, 2.6, k))
        B.camera(entre((33.4, -9.5, 1.5), (44, -78, 17), k), entre((32.3, 1, 1.0), (12, 0, 0), k), entre(36, 42, k), flou=.6)
    elif plan == 1:                    # lancement, 1967
        lum = 0
        B.camera(entre((112, -74, 34), (70, -98, 26), lisse(u)), (4, 0, 2), entre(56, 50, u))
        if u > .35:
            e.append(("CHERBOURG, 1967", (13.5, 0, 11.4), "h"))
    elif plan == 2:                    # 135 hommes devant leur bateau
        B.camera(entre((40, -84, 26), (22, -66, 16), lisse(u)), entre((4, -6, -4), (6, -8, -5), u), entre(46, 48, u))
        if u > .55:
            e.append(("135 HOMMES", (4.9, -20.4, SOL_Z + .6), "b"))
    elif plan == 3:                    # travelling le long de la coupe, de l'avant vers l'arrière
        x = entre(47, -11, lisse(u) * .55 + u * .45)
        B.soleil_vers((58, 0, -30), 1.5)
        B.camera((x + 3, -25, 2.5), (x, 0, 0), entre(38, 34, lisse(u)), flou=.7)
        if x > 38:
            e.append(("TORPILLES", (46, .8, 1.7), "h"))
        elif 27 < x < 37:
            e.append(("COUCHETTES", (32.4, 1.1, 1.6), "h"))
        elif 7 < x < 23:
            e.append(("POSTE CENTRAL", (13, .9, 1.8), "h"))
        elif x < 1:
            e.append(("16 MISSILES", (-9.6, -1.75, 4.2), "h"))
    elif plan == 4:                    # une chambre de douze
        B.soleil_vers((58, 0, -30), .8)
        B.camera((entre(34.6, 31.2, u), -13, 1.7), (entre(32.8, 32.2, u), 1, .9), entre(33, 40, lisse(u)), flou=.7)
        e.append(("12 PAR CHAMBRE", (32.4, 1.1, 2.1), "h"))
    elif plan == 5:                    # soixante-dix jours : la lumière du dehors disparaît
        B.soleil_vers((58, 0, -30), entre(1.6, .05, part(u, 0, .7)))
        B.camera((entre(18, 10, u), entre(-20, -34, lisse(u)), 2.5), (entre(15, 9, u), 0, entre(1, 0, u)), 36, flou=.7)
        if .12 < u < .56:
            e.append(("20 MOTS", (13, .9, 1.8), "h"))
        elif u > .60:
            e.append(("BONNES NOUVELLES SEULEMENT", (13, .9, 1.8), "h"))
    else:                              # aujourd'hui, à sec
        B.camera(entre((40, -82, 8), (92, -78, 34), lisse(u)), entre((4, 0, -1), (0, 0, 0), u), entre(38, 44, u))
        if u > .4:
            e.append(("CITÉ DE LA MER", (13.5, 0, 11.4), "h"))
    for la, en in ob["lampes"]:
        la.data.energy = en * lum
    return e
