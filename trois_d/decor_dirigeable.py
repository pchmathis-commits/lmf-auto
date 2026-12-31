"""Dirigeable des années 1900 (vidéos 3D) : enveloppe de 33 x 6 m, quille de pin de 18 m, nacelle d'osier, moteur, hélice.
Origine de l'ensemble : le plancher de la nacelle ; nez vers +x. Mâts, montre géante et canotier du pilote aussi."""
import math
import random

from .base import pi
from .decor_eiffel import poutre

A, R = 16.5, 3.0                      # demi-longueur et rayon de l'enveloppe
EX, EZ = -3.2, 8.6                    # son centre, par rapport à la nacelle
QX0, QX1 = -12.0, 6.0                 # la quille


def _profil(t):
    """Rayon (0 à 1) le long de l'axe, t de -1 à 1 : ellipsoïde aux bouts coniques."""
    return max(0, 1 - abs(t) ** 2.3) ** .62


def enveloppe(B, nom="enveloppe", froisse=0, graine=1901):
    """Ballon de soie. froisse > 0 : toile vide et plissée (accident)."""
    soie, soie2 = B.matiere("soie", (.84, .58, .32), .42), B.matiere("soie2", (.74, .47, .24), .42)
    rnd = random.Random(graine)
    o = B.mailles(nom)
    n, k = 40, 32
    pts = []
    for i in range(n + 1):
        t = -math.cos(pi * i / n)
        r = R * _profil(t)
        rang = []
        for j in range(k):
            a = 2 * pi * j / k
            q = 1 + (rnd.uniform(-1, 1) * froisse if 0 < i < n else 0)
            z = r * math.sin(a) * q
            if froisse:
                z = z * .30 + .55 * froisse * math.sin(i * 1.3 + j) * _profil(t)
            rang.append((A * t, r * math.cos(a) * q, z))
        pts.append(rang)
    for i in range(n):
        for j in range(k):
            f = [pts[i][j], pts[i][(j + 1) % k], pts[i + 1][(j + 1) % k], pts[i + 1][j]]
            o.face(f, None, soie2 if (i // 2) % 2 else soie)
    if not froisse:                   # ralingue où s'accrochent les suspentes, soupapes
        for s in (-1, 1):
            for i in range(4, n - 4):
                p = [(A * -math.cos(pi * m / n), s * R * _profil(-math.cos(pi * m / n)) * 1.004, -.25) for m in (i, i + 1)]
                poutre(o, p[0], p[1], .05, B.BOIS)
        o.anneau(-2, 0, 0, .35, -R - .12, -R + .1, 0, 2 * pi, B.LAITON, seg=16)
    ob = o.fin(lisser=not froisse)
    return ob


def _section(x):
    """Demi-largeur et hauteurs (bas, haut) de la quille : elle s'affine aux deux bouts."""
    f = min(1, (x - QX0) / 3.5, (QX1 - x) / 3.0)
    f = .12 + .88 * max(0, f)
    return .55 * f, 1.0 - .75 * f, 1.0 + .12 * f


def quille(B):
    pin, corde = B.matiere("pin", (.58, .34, .14), .6), B.matiere("corde_piano", (.55, .53, .50), .5)
    osier = B.matiere("osier", (.42, .23, .09), .85, (.15, .055))
    o = B.mailles("quille")
    n = 18
    for i in range(n):
        a, b = QX0 + i, QX0 + i + 1
        (la, ba, ha), (lb, bb, hb) = _section(a), _section(b)
        for s in (-1, 1):
            poutre(o, (a, s * la, ha), (b, s * lb, hb), .05, pin)
            poutre(o, (a, s * la, ha), (a, 0, ba), .032, pin)
            poutre(o, (a, 0, ba), (b, s * lb, hb), .014, corde)
        poutre(o, (a, 0, ba), (b, 0, bb), .05, pin)
        poutre(o, (a, -la, ha), (a, la, ha), .032, pin)
    return _reste(B, o, pin)


def suspentes(B):
    """Cordes à piano entre la quille et le ballon. Origine à z = 1 : scale z les raccourcit quand le ballon descend."""
    corde = B.matiere("corde_piano", (.55, .53, .50), .5)
    o = B.mailles("suspentes", (0, 0, 1.0))
    for i in range(10):
        x = QX0 + .6 + 1.86 * i
        l, _, h = _section(x)
        xe = EX + (x + 3) * 1.38
        t = (xe - EX) / A
        for s in (-1, 1):
            poutre(o, (x, s * l, h), (xe, s * R * _profil(t), EZ - .25), .016, corde)
    return o.fin()


def _reste(B, o, pin):
    osier = B.mats["osier"]
    # nacelle d'osier
    for x0, x1, y0, y1 in ((-.62, .62, -.56, -.5), (-.62, .62, .5, .56), (-.62, -.56, -.5, .5), (.56, .62, -.5, .5)):
        o.boite(x0, x1, y0, y1, -.06, .86, osier)
    o.boite(-.62, .62, -.56, .56, -.12, -.04, osier)
    for x0, x1, y0, y1 in ((-.68, .68, -.61, -.47), (-.68, .68, .47, .61), (-.68, -.53, -.6, .6), (.53, .68, -.6, .6)):
        o.boite(x0, x1, y0, y1, .84, .93, B.BOIS)
    o.anneau(1.0, 0, .30, .35, 1.35, 1.40, 0, 2 * pi, B.LAITON, seg=24)       # la barre (volant)
    poutre(o, (1.0, 0, .9), (1.0, 0, 1.37), .03, B.LAITON)
    for a in range(3):
        poutre(o, (1 - .3 * math.cos(a * pi / 3), -.3 * math.sin(a * pi / 3), 1.37), (1 + .3 * math.cos(a * pi / 3), .3 * math.sin(a * pi / 3), 1.37), .015, B.LAITON)
    # moteur à 4 cylindres, réservoir, arbre
    o.boite(-5.9, -4.3, -.3, .3, .75, 1.2, B.NOIR)
    for i in range(4):
        x = -5.7 + .4 * i
        o.anneau(x, 0, 0, .15, 1.2, 1.72, 0, 2 * pi, B.ACIER, seg=14)
        o.anneau(x, 0, 0, .17, 1.72, 1.80, 0, 2 * pi, B.LAITON, seg=14)
    o.tube([(-4.1, .2), (-4.0, 1), (-2.9, 1), (-2.8, .2)], .30, m=B.LAITON, z=1.75, seg=18)
    poutre(o, (-12.3, 0, 1.0), (-5.9, 0, 1.0), .04, B.ACIER)
    # gouvernail triangulaire de soie
    v = B.mats["soie"]
    f = [(-10.6, 0, 1.5), (-14.2, 0, 3.2), (-11.4, 0, 6.0)]
    o.face([(x, .02, z) for x, _, z in f], None, v)
    o.face([(x, -.02, z) for x, _, z in f[::-1]], None, v)
    for i in range(3):
        poutre(o, f[i], f[(i + 1) % 3], .035, pin)
    return o.fin()


def helice(B):
    """Deux pales de 4 m, axe x, origine au moyeu (à poser en -12.35, 0, 1)."""
    o = B.mailles("helice")
    m = B.mats["bois_clair"]
    for s in (-1, 1):
        f = [(-.04, .06, s * .2), (-.04, -.10, s * .2), (.10, -.30, s * 1.4), (.10, -.24, s * 2.0), (-.06, .22, s * 2.0), (-.06, .26, s * 1.3)]
        o.face(f, None, m)
        o.face([(x + .03, y, z) for x, y, z in f[::-1]], None, m)
        o.face([(x + .035, y * 1.02, z) for x, y, z in f[3:5]] + [(-.02, .23, s * 1.8), (.13, -.27, s * 1.8)], None, B.ROUGE)
    o.tube([(-.12, .5), (.12, 1)], .13, m=B.LAITON, seg=14)
    return o.fin()


def dirigeable(B):
    """Rend (racine, dict des pièces). Déplacer la racine suffit : tout suit."""
    import bpy
    B.mats.get("bois_clair") or B.matiere("bois_clair", (.50, .27, .11), .7)
    racine = bpy.data.objects.new("dirigeable", None)
    B.S.collection.objects.link(racine)
    p = {"env": enveloppe(B), "toile": enveloppe(B, "toile", .55), "quille": quille(B), "suspentes": suspentes(B), "helice": helice(B)}
    for ob in p.values():
        ob.parent = racine
    p["env"].location = p["toile"].location = (EX, 0, EZ)
    p["suspentes"].location = (0, 0, 1.0)
    p["helice"].location = (-12.35, 0, 1.0)
    return racine, p


def canotier(B):
    """Chapeau de paille à ruban rouge, origine au sommet de la tête d'un pion de 1,70 m (z = 1.60)."""
    paille = B.matiere("paille", (.80, .62, .30), .9)
    o = B.mailles("canotier")
    o.anneau(0, 0, 0, .37, 0, .035, 0, 2 * pi, paille, seg=26)
    o.anneau(0, 0, 0, .21, .03, .20, 0, 2 * pi, paille, seg=26)
    o.anneau(0, 0, 0, .217, .04, .11, 0, 2 * pi, B.ROUGE, seg=26)
    return o.fin()


def haut_de_forme(B):
    o = B.mailles("haut_de_forme")
    o.anneau(0, 0, 0, .33, 0, .035, 0, 2 * pi, B.NOIR, seg=22)
    o.anneau(0, 0, 0, .2, .035, .42, 0, 2 * pi, B.NOIR, ro1=.22, seg=22)
    return o.fin()


def montre(B, r=1.7):
    """Montre géante tournée vers -y : un tour = 30 minutes. Origine au centre du cadran. Rend (montre, aiguille)."""
    import bpy
    o = B.mailles("montre")

    def disque(r0, r1, y0, y1, m, a0=0, a1=2 * pi, n=64):
        k = max(2, round(n * (a1 - a0) / (2 * pi)))
        for i in range(k):
            a, b = a0 + (a1 - a0) * i / k, a0 + (a1 - a0) * (i + 1) / k
            P = lambda q, t, y: (q * math.sin(t), y, q * math.cos(t))
            o.face([P(r0, a, y0), P(r1, a, y0), P(r1, b, y0), P(r0, b, y0)], None, m)
            o.face([P(r1, a, y0), P(r1, a, y1), P(r1, b, y1), P(r1, b, y0)], None, m)
            o.face([P(r0, a, y0), P(r0, b, y0), P(r0, b, y1), P(r0, a, y1)], None, m)
    disque(0, r * .92, -.10, .2, B.IVOIRE)
    disque(r * .9, r * 1.06, -.22, .3, B.LAITON)
    for i in range(30):
        a, g = 2 * pi * i / 30, i % 5 == 0
        disque(r * (.70 if g else .78), r * .86, -.12, -.1, B.NOIR, a - (.022 if g else .010), a + (.022 if g else .010))
    disque(r * .55, r * .89, -.13, -.1, B.ROUGE, -.03, .03)
    o.anneau(0, .05, 0, .16, r * 1.05, r * 1.22, 0, 2 * pi, B.LAITON, seg=16)
    o.anneau(0, .05, 0, .26, r * 1.22, r * 1.32, 0, 2 * pi, B.LAITON, seg=20)
    for s in (-1, 1):                 # pied
        poutre(o, (s * r * .5, .05, -r * .95), (s * r * .75, .05, -r * 1.5), .07, B.LAITON)
    corps = o.fin()
    o = B.mailles("aiguille")
    o.face([(-.07, -.18, -.3), (.07, -.18, -.3), (.05, -.18, r * .72), (0, -.18, r * .84), (-.05, -.18, r * .72)], None, B.ROUGE)
    disque(0, .13, -.2, -.1, B.ROUGE, n=20)
    aig = o.fin()
    aig.parent = corps
    return corps, aig
