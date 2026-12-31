"""Montage des vidéos finance (DA « La Finance Expliquée »), image par image avec PIL, envoyé à ffmpeg.

Entrée : le script (scènes → phrases {voix, ecran} + visuel) et l'alignement caractère par caractère d'ElevenLabs.
- sous-titres « karaoké » : la phrase (texte à l'écran, chiffres en chiffres) s'affiche entière, chaque mot
  s'allume au moment exact où la voix le prononce ;
- chaque élément du visuel apparaît quand la voix prononce son mot-clé (« sur ») ;
- schémas qui se construisent (TOI → HOLDING → ENFANTS…), flèches avec jetons €, barres qui montent, compteurs.
"""
import difflib
import math
import os
import re
import subprocess
import unicodedata

from PIL import Image, ImageDraw, ImageFilter, ImageFont

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POLICES = os.path.join(RACINE, "assets", "fonts")
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
W, H, FPS = 1080, 1920, 30
FOND = (7, 9, 11)
VERT, ROUGE, OR = (25, 211, 138), (255, 90, 90), (245, 196, 81)
BLANC, GRIS, CARTE, BORD = (244, 246, 250), (142, 151, 168), (16, 20, 26), (44, 52, 64)
ATTENTE_MOT = (78, 86, 100)
COULEURS = {"vert": VERT, "rouge": ROUGE, "or": OR, "blanc": BLANC, "gris": GRIS}
Y_SOUS_TITRES = 1390
ZONE_HAUT, ZONE_BAS = 430, 1250

_pol = {}


def police(taille, poids=800):
    if (taille, poids) not in _pol:
        _pol[(taille, poids)] = ImageFont.truetype(MONO if poids == "mono" else os.path.join(POLICES, f"Inter-{poids}.ttf"), taille)
    return _pol[(taille, poids)]


def couleur(nom, defaut=BLANC):
    return COULEURS.get(str(nom or "").lower(), defaut)


def norm(mot):
    m = unicodedata.normalize("NFD", (mot or "").lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in m if unicodedata.category(c) != "Mn"))


def segments(texte):
    """« un [+mot] clé » → [(« un », None), (« mot », VERT), (« clé », None)]."""
    out = []
    texte = re.sub(r"([^\s\[\]]+)\[([+-])", r"[\2\1", texte or "")     # « l'[-imprévu] » → « [-l'imprévu] »
    for m in re.finditer(r"\[([+-])([^\]]+)\]|(\S+)", texte):
        if m.group(3):
            out.append((m.group(3), None))
        else:
            for mot in m.group(2).split():
                out.append((mot, VERT if m.group(1) == "+" else ROUGE))
    # ponctuation collée au crochet : « [+zéro] , » → « zéro, »
    fusion = []
    for mot, c in out:
        if fusion and re.fullmatch(r"[,.;:!?…»)]+", mot):
            fusion[-1] = (fusion[-1][0] + mot, fusion[-1][1])
        else:
            fusion.append((mot, c))
    return fusion


def sans_marques(texte):
    return " ".join(m for m, _ in segments(texte))


# --------------------------------------------------------------------------- temps
def mots_voix(texte, debuts, fins):
    """Mots de la voix avec (début, fin, position du 1er caractère) d'après l'alignement ElevenLabs."""
    out, i, n = [], 0, len(texte)
    if not debuts:
        return out
    while i < n:
        if texte[i].isspace():
            i += 1
            continue
        j = i
        while j < n and not texte[j].isspace():
            j += 1
        a = debuts[min(i, len(debuts) - 1)]
        b = (fins[min(j - 1, len(fins) - 1)] if fins else debuts[min(j, len(debuts) - 1)])
        out.append({"mot": texte[i:j], "n": norm(texte[i:j]), "t0": a, "t1": max(a + 0.05, b), "pos": i})
        i = j
    return out


def caler(script, texte, debuts, fins, tempo=1.0):
    """Ajoute les temps à chaque phrase, mot à l'écran et scène. Retourne la durée parlée."""
    vm = mots_voix(texte, [d / tempo for d in debuts], [f / tempo for f in fins])
    pos = 0
    for sc in script["scenes"]:
        for ph in sc["phrases"]:
            v = ph["voix"].strip()
            debut = texte.find(v, pos)
            debut = pos if debut < 0 else debut
            fin = debut + len(v)
            pos = fin
            ph["_vm"] = [w for w in vm if debut <= w["pos"] < fin] or vm[-1:]
            ph["t0"], ph["t1"] = ph["_vm"][0]["t0"], ph["_vm"][-1]["t1"]
            # mots à l'écran ↔ mots dits (les chiffres « 31,4 % » ↔ « trente et un virgule quatre pour cent » s'intercalent)
            ecran = segments(ph.get("ecran") or ph["voix"])
            a = [norm(m) for m, _ in ecran]
            b = [w["n"] for w in ph["_vm"]]
            temps = [None] * len(ecran)
            for bloc in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
                for k in range(bloc.size):
                    temps[bloc.a + k] = ph["_vm"][bloc.b + k]["t0"]
            if temps and temps[0] is None:
                temps[0] = ph["t0"]
            for k in range(len(temps)):
                if temps[k] is None:   # interpolation entre les voisins connus
                    prec = max([x for x in range(k) if temps[x] is not None], default=None)
                    suiv = min([x for x in range(k + 1, len(temps)) if temps[x] is not None], default=None)
                    ta = temps[prec] if prec is not None else ph["t0"]
                    tb = temps[suiv] if suiv is not None else ph["t1"]
                    ka = prec if prec is not None else -1
                    kb = suiv if suiv is not None else len(temps)
                    temps[k] = ta + (tb - ta) * (k - ka) / (kb - ka)
            # jamais en arrière
            for k in range(1, len(temps)):
                temps[k] = max(temps[k], temps[k - 1])
            ph["_ecran"] = [(m, c, t) for (m, c), t in zip(ecran, temps)]
        sc["t0"] = sc["phrases"][0]["t0"]
    script["scenes"][0]["t0"] = 0.0
    for i, sc in enumerate(script["scenes"]):
        sc["t1"] = script["scenes"][i + 1]["t0"] if i + 1 < len(script["scenes"]) else 10 ** 6
    return vm[-1]["t1"] if vm else 0


def temps_du_mot(sc, mot, defaut):
    """Moment où la voix prononce `mot` dans la scène (préfixe de 5 lettres), sinon `defaut`."""
    cible = norm(str(mot or "").split()[0] if str(mot or "").split() else "")
    if not cible:
        return defaut
    for ph in sc["phrases"]:
        for m, _, t in ph.get("_ecran", []):
            if norm(m) == cible:
                return t
        for w in ph.get("_vm", []):
            if w["n"].startswith(cible[:5]) or cible.startswith(w["n"][:5]) and len(w["n"]) >= 4:
                return w["t0"]
    return defaut


# --------------------------------------------------------------------------- calques
def lueur(calque, coul, rayon=26, force=0.55):
    """Ajoute un halo coloré autour d'un calque RGBA (marge incluse)."""
    m = rayon * 2
    grand = Image.new("RGBA", (calque.width + 2 * m, calque.height + 2 * m), (0, 0, 0, 0))
    a = Image.new("L", grand.size, 0)
    a.paste(calque.getchannel("A"), (m, m))
    a = a.filter(ImageFilter.GaussianBlur(rayon)).point(lambda v: int(v * force))
    halo = Image.new("RGBA", grand.size, coul + (0,))
    halo.putalpha(a)
    grand.alpha_composite(halo)
    grand.alpha_composite(calque, (m, m))
    return grand


def icone(d, cx, cy, kind, col, s=1.0):
    k = norm(kind)
    w = max(3, int(4 * s))
    if k in ("personne", "toi", "enfant", "fondateur", "manager", "dirigeant", "investisseur", "acheteur"):
        d.ellipse([cx - 11 * s, cy - 22 * s, cx + 11 * s, cy], outline=col, width=w)
        d.arc([cx - 22 * s, cy + 4 * s, cx + 22 * s, cy + 40 * s], 180, 360, fill=col, width=w)
    elif k in ("holding", "parts", "camembert", "capital"):
        d.ellipse([cx - 22 * s, cy - 22 * s, cx + 22 * s, cy + 22 * s], outline=col, width=w)
        d.pieslice([cx - 22 * s, cy - 22 * s, cx + 22 * s, cy + 22 * s], 270, 360, fill=col)
    elif k in ("etat", "impots", "fisc", "banque", "bourse", "banquecentrale", "bce", "fed"):
        d.polygon([(cx - 26 * s, cy - 8 * s), (cx, cy - 26 * s), (cx + 26 * s, cy - 8 * s)], outline=col, width=w)
        for x in (-16, 0, 16):
            d.line([(cx + x * s, cy - 4 * s), (cx + x * s, cy + 16 * s)], fill=col, width=w)
        d.line([(cx - 26 * s, cy + 22 * s), (cx + 26 * s, cy + 22 * s)], fill=col, width=w)
    elif k in ("maison", "immobilier", "appartement", "sci", "studio"):
        d.polygon([(cx - 24 * s, cy - 2 * s), (cx, cy - 24 * s), (cx + 24 * s, cy - 2 * s)], outline=col, width=w)
        d.rectangle([cx - 17 * s, cy - 2 * s, cx + 17 * s, cy + 22 * s], outline=col, width=w)
    elif k in ("entreprise", "societe", "usine", "cible", "pme"):
        d.rectangle([cx - 24 * s, cy - 6 * s, cx + 24 * s, cy + 22 * s], outline=col, width=w)
        d.polygon([(cx - 24 * s, cy - 6 * s), (cx - 24 * s, cy - 22 * s), (cx - 8 * s, cy - 6 * s)], outline=col, width=w)
        d.polygon([(cx - 8 * s, cy - 6 * s), (cx - 8 * s, cy - 22 * s), (cx + 8 * s, cy - 6 * s)], outline=col, width=w)
    elif k in ("fonds", "valise", "pe", "privateequity"):
        d.rounded_rectangle([cx - 24 * s, cy - 12 * s, cx + 24 * s, cy + 20 * s], radius=int(5 * s), outline=col, width=w)
        d.rectangle([cx - 9 * s, cy - 22 * s, cx + 9 * s, cy - 12 * s], outline=col, width=w)
    elif k in ("graphique", "action", "actions", "marche", "indice", "cours", "etf"):
        d.line([(cx - 24 * s, cy + 18 * s), (cx - 8 * s, cy), (cx + 4 * s, cy + 8 * s), (cx + 24 * s, cy - 18 * s)], fill=col, width=w)
        d.polygon([(cx + 26 * s, cy - 22 * s), (cx + 12 * s, cy - 18 * s), (cx + 22 * s, cy - 8 * s)], fill=col)
    elif k in ("document", "contrat", "pacte", "obligation", "statuts"):
        d.rounded_rectangle([cx - 18 * s, cy - 24 * s, cx + 18 * s, cy + 24 * s], radius=int(4 * s), outline=col, width=w)
        for y in (-10, 0, 10):
            d.line([(cx - 10 * s, cy + y * s), (cx + 10 * s, cy + y * s)], fill=col, width=max(2, w - 1))
    elif k in ("cle", "pouvoir", "controle"):
        d.ellipse([cx - 24 * s, cy - 10 * s, cx - 4 * s, cy + 10 * s], outline=col, width=w)
        d.line([(cx - 4 * s, cy), (cx + 24 * s, cy)], fill=col, width=w)
        d.line([(cx + 16 * s, cy), (cx + 16 * s, cy + 10 * s)], fill=col, width=w)
    else:   # pièces / argent / dette / défaut
        for i, y in enumerate((12, 0, -12)):
            d.ellipse([cx - 20 * s, cy + (y - 7) * s, cx + 20 * s, cy + (y + 7) * s], outline=col, width=w,
                      fill=CARTE if i < 2 else None)


def plaque(texte, coul=BLANC, fond_couleur=True, taille=34):
    f = police(taille, 900)
    lw = int(ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(texte, font=f)) + 44
    h = taille + 26
    c = Image.new("RGBA", (lw, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    if fond_couleur:
        d.rounded_rectangle([0, 0, lw - 1, h - 1], radius=h // 2, fill=coul + (255,))
        d.text((lw / 2, h / 2), texte, font=f, fill=FOND, anchor="mm")
    else:
        d.rounded_rectangle([0, 0, lw - 1, h - 1], radius=h // 2, fill=coul + (38,), outline=coul, width=3)
        d.text((lw / 2, h / 2), texte, font=f, fill=coul, anchor="mm")
    return c


def carte_noeud(label, sous="", ic="", coul=None, larg=280, haut=184):
    accent = coul or BORD
    c = Image.new("RGBA", (larg, haut), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([0, 0, larg - 1, haut - 1], radius=24, fill=CARTE + (255,), outline=accent, width=3 if coul else 2)
    d.rectangle([28, 0, 76, 4], fill=(coul or VERT))
    icone(d, larg / 2, 58, ic or label, coul or BLANC, 1.15)
    f = police(34, 900) if len(label) <= 11 else police(27, 900)
    d.text((larg / 2, 124), label.upper()[:16], font=f, fill=BLANC, anchor="mm")
    if sous:
        d.text((larg / 2, 158), str(sous).upper()[:22], font=police(21, "mono"), fill=GRIS, anchor="mm")
    return lueur(c, coul, 22, 0.5) if coul else lueur(c, (0, 0, 0), 4, 0.0)


def texte_centre(d, texte, f, largeur, y, cx, coul=BLANC, interligne=1.2):
    mots, cour, lignes = str(texte).split(), "", []
    for m in mots:
        essai = (cour + " " + m).strip()
        if cour and d.textlength(essai, font=f) > largeur:
            lignes.append(cour)
            cour = m
        else:
            cour = essai
    if cour:
        lignes.append(cour)
    for li in lignes:
        d.text((cx, y), li, font=f, fill=coul, anchor="ma")
        y += int(f.size * interligne)
    return y


# --------------------------------------------------------------------------- éléments
class El:
    """Un élément de scène : un calque posé en (x, y) centre, qui apparaît à t (pop, pousse ou fondu)."""
    def __init__(self, calque=None, x=0, y=0, t=0.0, son="pop", mode="pop", dessin=None):
        self.calque, self.x, self.y, self.t, self.son, self.mode, self.dessin = calque, x, y, t, son, mode, dessin


def ease_back(p):
    p = max(0.0, min(1.0, p))
    return 1 + 2.70158 * (p - 1) ** 3 + 1.70158 * (p - 1) ** 2


def ease_out(p):
    p = max(0.0, min(1.0, p))
    return 1 - (1 - p) ** 3


def poser(img, el, t):
    if el.calque is None or t < el.t:
        return
    p = t - el.t
    c = el.calque
    if el.mode == "pop":
        s = ease_back(p / 0.35)
        if s < 0.03:
            return
        if abs(s - 1) > 0.01:
            c = c.resize((max(1, int(c.width * s)), max(1, int(c.height * s))), Image.BILINEAR)
    elif el.mode == "pousse_x":   # barre horizontale qui s'allonge depuis la gauche
        k = ease_out(p / 0.7)
        lw = max(1, int(c.width * k))
        img.alpha_composite(c.crop((0, 0, lw, c.height)), (int(el.x - c.width / 2), int(el.y - c.height / 2)))
        return
    elif el.mode == "pousse_y":   # barre verticale qui monte depuis le bas
        k = ease_out(p / 0.8)
        hh = max(1, int(c.height * k))
        img.alpha_composite(c.crop((0, c.height - hh, c.width, c.height)),
                            (int(el.x - c.width / 2), int(el.y + c.height / 2 - hh)))
        return
    elif el.mode == "fondu":
        a = min(1.0, p / 0.3)
        if a < 1:
            c = c.copy()
            c.putalpha(c.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(c, (int(el.x - c.width / 2), int(el.y - c.height / 2)))


def fleche(x0, y0, x1, y1, coul, t, jetons=True, courbe=0.0):
    """Dessin dynamique : flèche (courbe) qui se trace, puis jetons € qui circulent."""
    def dessin(img, d, tt):
        if tt < t:
            return
        p = ease_out((tt - t) / 0.45)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + courbe
        pts = []
        for u in range(25):
            v = u / 24 * p
            pts.append(((1 - v) ** 2 * x0 + 2 * (1 - v) * v * mx + v ** 2 * x1,
                        (1 - v) ** 2 * y0 + 2 * (1 - v) * v * my + v ** 2 * y1))
        d.line(pts, fill=coul, width=4)
        if p >= 1:
            ax, ay = pts[-1]
            bx, by = pts[-3]
            ang = math.atan2(ay - by, ax - bx)
            d.polygon([(ax, ay), (ax - 18 * math.cos(ang - 0.45), ay - 18 * math.sin(ang - 0.45)),
                       (ax - 18 * math.cos(ang + 0.45), ay - 18 * math.sin(ang + 0.45))], fill=coul)
            if jetons:
                for dec in (0.0, 0.5):
                    v = ((tt - t) * 0.55 + dec) % 1
                    jx = (1 - v) ** 2 * x0 + 2 * (1 - v) * v * mx + v ** 2 * x1
                    jy = (1 - v) ** 2 * y0 + 2 * (1 - v) * v * my + v ** 2 * y1
                    d.ellipse([jx - 15, jy - 15, jx + 15, jy + 15], fill=coul)
                    d.text((jx, jy + 1), "€", font=police(20, 900), fill=FOND, anchor="mm")
    return El(dessin=dessin, t=t, son=None)


def _repartir(n, t0, t1):
    """Temps par défaut : étalés sur les 2 premiers tiers de la scène."""
    fin = t0 + max(0.8, (min(t1, t0 + 14) - t0) * 0.66)
    return [t0 + 0.35 + (fin - t0 - 0.35) * i / max(1, n) for i in range(n)]


def elements(sc):
    v = sc.get("visuel") or {}
    typ = norm(v.get("type", "titre"))
    t0, t1 = sc["t0"], sc["t1"]
    q = lambda obj, defaut: temps_du_mot(sc, (obj or {}).get("sur"), defaut)
    els = []
    if typ == "schema":
        noeuds = (v.get("noeuds") or [])[:7]
        prof = {}
        par_id = {str(n.get("id")): n for n in noeuds}

        def profondeur(n, vus=()):
            p = par_id.get(str(n.get("parent")))
            if not p or str(p.get("id")) in vus:
                return 0
            return 1 + profondeur(p, vus + (str(n.get("id")),))
        for n in noeuds:
            prof[str(n.get("id"))] = min(3, profondeur(n))
        niveaux = max(prof.values(), default=0) + 1
        pas = 280 if niveaux <= 3 else 225
        y_de = {k: ZONE_HAUT + 110 + p * pas for k, p in prof.items()}
        x_de = {}
        for niv in range(niveaux):
            ids = [k for k in prof if prof[k] == niv]
            for i, k in enumerate(ids):
                x_de[k] = W / 2 if len(ids) == 1 else 170 + (W - 340) * i / (len(ids) - 1)
        defauts = _repartir(len(noeuds), t0, t1)
        t_de = {}
        for i, n in enumerate(noeuds):
            k = str(n.get("id"))
            t_de[k] = max(t0 + 0.1, q(n, defauts[i]))
            if i == 0 and sc["t0"] == 0:
                t_de[k] = 0.0
            coul = couleur(n.get("couleur"), None) if n.get("couleur") else None
            p = par_id.get(str(n.get("parent")))
            if p and str(p.get("id")) in x_de:
                pk = str(p.get("id"))
                els.append(fleche(x_de[pk], y_de[pk] + (100 if not par_id[pk].get('montant') else 146), x_de[k], y_de[k] - 100, coul or GRIS,
                                  max(t_de.get(pk, t0), t_de[k] - 0.15), jetons=bool(n.get("jetons")), courbe=0))
            els.append(El(carte_noeud(str(n.get("label", "")), n.get("sous", ""), n.get("icone", ""), coul,
                                      250 if len([1 for kk in prof if prof[kk] == prof[k]]) >= 3 else 280),
                          x_de[k], y_de[k], t_de[k], "pop"))
            if n.get("montant"):
                tm = max(t_de[k] + 0.25, q({"sur": n.get("montant_sur")}, t_de[k] + 0.25))
                coulm = couleur(n.get("couleur_montant"), BLANC)
                els.append(El(plaque(str(n["montant"])[:16], coulm, True, 28), x_de[k], y_de[k] + 122, tm,
                              "ding" if coulm == VERT else ("thud" if coulm == ROUGE else "pop")))
        for li in (v.get("liens") or [])[:3]:
            a, b = str(li.get("de")), str(li.get("vers"))
            if a in x_de and b in x_de:
                tl = max(t_de[a], t_de[b], q(li, max(t_de[a], t_de[b]) + 0.5))
                els.append(fleche(x_de[a], y_de[a] + 40, x_de[b], y_de[b] + 40, couleur(li.get("couleur"), OR), tl,
                                  jetons=li.get("jetons", True), courbe=150))
                if li.get("label"):
                    els.append(El(plaque(str(li["label"])[:18], couleur(li.get("couleur"), OR), False, 26),
                                  (x_de[a] + x_de[b]) / 2 + 90, (y_de[a] + y_de[b]) / 2 + 40 + 75, tl + 0.4, "thud"))
    elif typ == "chiffre":
        coul = couleur(v.get("couleur"), OR)
        ta = 0.0 if t0 == 0 else max(t0 + 0.15, q(v, t0 + 0.3))
        affiche = str(v.get("affiche", ""))
        val = v.get("valeur")

        def dessin(img, d, tt, ta=ta, affiche=affiche, val=val, coul=coul):
            if tt < ta:
                return
            p = min(1.0, (tt - ta) / 1.1) if ta > 0 else 1.0
            txt = affiche
            if isinstance(val, (int, float)) and p < 1 and abs(val) >= 10:
                cur = val * ease_out(p)
                suffixe = re.sub(r"^[\s\d  ,.\-−+]+", "", affiche)
                txt = f"{cur:,.0f}".replace(",", " ") + (" " + suffixe if suffixe else "")
            f = police(190 if len(affiche) <= 7 else (140 if len(affiche) <= 10 else 104), 900)
            while f.size > 50 and f.getlength(affiche) > W - 110:      # jamais coupé sur les bords
                f = police(f.size - 6, 900)
            choc = 6 * math.sin(tt * 70) * max(0, 1 - (tt - ta) / 0.3) if coul == ROUGE and ta > 0 else 0
            d.text((W / 2 + choc + 4, 812), txt, font=f, fill=(0, 0, 0), anchor="mm")
            d.text((W / 2 + choc, 806), txt, font=f, fill=coul, anchor="mm")
        els.append(El(dessin=dessin, t=ta, son="thud" if coul == ROUGE else "ding"))
        if v.get("legende"):
            c = Image.new("RGBA", (960, 120), (0, 0, 0, 0))
            texte_centre(ImageDraw.Draw(c), str(v["legende"])[:60], police(46, 800), 900, 10, 480, GRIS)
            els.append(El(c, W / 2, 1000, ta + 0.4, None, "fondu"))
        if v.get("pilule"):
            els.append(El(plaque(str(v["pilule"])[:24], couleur(v.get("couleur_pilule"), ROUGE), False, 40),
                          W / 2, 1130, max(ta + 0.8, q({"sur": v.get("pilule_sur")}, ta + 0.8)), "pop"))
    elif typ == "barres":
        barres = (v.get("barres") or [])[:4]
        vmax = max([abs(float(b.get("valeur") or 0)) for b in barres] + [1])
        n = max(1, len(barres))
        largeur = 200 if n <= 2 else 170
        xs = [W / 2 + (i - (n - 1) / 2) * (largeur + (90 if n <= 2 else 50)) for i in range(n)]
        cadre = Image.new("RGBA", (900, 720), (0, 0, 0, 0))
        dc = ImageDraw.Draw(cadre)
        dc.rounded_rectangle([0, 0, 899, 719], radius=30, fill=(12, 15, 20, 230), outline=BORD, width=2)
        if v.get("titre"):
            dc.text((450, 40), str(v["titre"]).upper()[:40], font=police(24, "mono"), fill=GRIS, anchor="mm")
        els.append(El(cadre, W / 2, 840, t0 + 0.05 if t0 else 0, None, "fondu"))
        defauts = _repartir(n, t0, t1)
        for i, b in enumerate(barres):
            coul = couleur(b.get("couleur"), [ROUGE, VERT, OR, BLANC][i % 4])
            hh = max(14, int(470 * abs(float(b.get("valeur") or 0)) / vmax))
            c = Image.new("RGBA", (largeur, hh), (0, 0, 0, 0))
            ImageDraw.Draw(c).rounded_rectangle([0, 0, largeur - 1, hh - 1], radius=14, fill=coul)
            tb = max(t0 + 0.2, q(b, defauts[i]))
            base = 1110
            els.append(El(c, xs[i], base - hh / 2, tb, "whoosh", "pousse_y"))
            val = Image.new("RGBA", (300, 70), (0, 0, 0, 0))
            ImageDraw.Draw(val).text((150, 35), str(b.get("affiche", ""))[:12], font=police(42, 900), fill=BLANC, anchor="mm")
            els.append(El(val, xs[i], base - hh - 40, tb + 0.6, "ding" if coul == VERT else None, "pop"))
            lab = Image.new("RGBA", (300, 50), (0, 0, 0, 0))
            ImageDraw.Draw(lab).text((150, 25), str(b.get("label", "")).upper()[:16], font=police(20, "mono"), fill=GRIS, anchor="mm")
            els.append(El(lab, xs[i], base + 32, tb, None, "fondu"))
    elif typ == "comparaison":
        barres = (v.get("barres") or [])[:3]
        vmax = max([abs(float(b.get("valeur") or 0)) for b in barres] + [1])
        defauts = _repartir(len(barres) + 1, t0, t1)
        for i, b in enumerate(barres):
            coul = couleur(b.get("couleur"), [ROUGE, VERT, OR][i % 3])
            y = 620 + 200 * i
            lab = Image.new("RGBA", (900, 50), (0, 0, 0, 0))
            ImageDraw.Draw(lab).text((0, 25), str(b.get("label", ""))[:32], font=police(36, 800), fill=GRIS, anchor="lm")
            tb = max(t0 + 0.2, q(b, defauts[i]))
            els.append(El(lab, W / 2, y - 50, tb, None, "fondu"))
            lw = max(24, int(860 * abs(float(b.get("valeur") or 0)) / vmax))
            c = Image.new("RGBA", (900, 84), (0, 0, 0, 0))
            dc = ImageDraw.Draw(c)
            dc.rounded_rectangle([0, 0, lw, 83], radius=22, fill=coul)
            txt = str(b.get("affiche", ""))
            if lw > dc.textlength(txt, font=police(44, 900)) + 50:
                dc.text((22, 42), txt, font=police(44, 900), fill=FOND, anchor="lm")
            else:
                dc.text((lw + 22, 42), txt, font=police(44, 900), fill=coul, anchor="lm")
            els.append(El(c, W / 2, y + 10, tb, "whoosh", "pousse_x"))
        if v.get("pilule"):
            els.append(El(plaque(str(v["pilule"])[:16], OR, False, 54), W / 2, 1160,
                          max(t0 + 0.5, q({"sur": v.get("pilule_sur")}, defauts[-1])), "ding"))
    elif typ == "attention":
        els.append(El(plaque(str(v.get("titre") or "MAIS ATTENTION").upper()[:22], ROUGE, False, 48), W / 2, 560,
                      t0 + 0.1, "thud"))
        pts = (v.get("points") or [])[:3]
        defauts = _repartir(len(pts), t0 + 0.4, t1)
        for i, pnt in enumerate(pts):
            pnt = pnt if isinstance(pnt, dict) else {"texte": pnt}
            c = Image.new("RGBA", (940, 130), (0, 0, 0, 0))
            d = ImageDraw.Draw(c)
            d.rounded_rectangle([0, 0, 939, 129], radius=26, fill=CARTE + (255,), outline=(90, 40, 44), width=3)
            d.ellipse([30, 47, 66, 83], fill=ROUGE)
            d.text((50, 65), "!", font=police(28, 900), fill=FOND, anchor="mm")
            d.text((96, 65), str(pnt.get("texte", ""))[:40], font=police(40, 800), fill=BLANC, anchor="lm")
            els.append(El(c, W / 2, 740 + 165 * i, max(t0 + 0.4, q(pnt, defauts[i])), "pop"))
    elif typ == "verdict":
        for i, (cle, coul, signe) in enumerate((("pour", VERT, "+"), ("contre", ROUGE, "−"))):
            c = Image.new("RGBA", (470, 560), (0, 0, 0, 0))
            d = ImageDraw.Draw(c)
            d.rounded_rectangle([0, 0, 469, 559], radius=32, fill=CARTE + (255,), outline=coul, width=4)
            d.ellipse([190, 30, 280, 120], fill=coul)
            d.text((235, 74), signe, font=police(70, 900), fill=FOND, anchor="mm")
            y = 160
            for item in (v.get(cle) or [])[:3]:
                y = texte_centre(d, str(item)[:42], police(36, 800), 410, y, 235) + 26
            els.append(El(lueur(c, coul, 24, 0.35), W / 2 + (-250 if i == 0 else 250), 840,
                          max(t0 + 0.2, q({"sur": v.get(cle + "_sur")}, t0 + 0.3 + 1.2 * i)), "ding" if i == 0 else "thud"))
    elif typ == "question":
        ta = t0 + 0.2
        els.append(El(plaque(str(v.get("a", ""))[:22], VERT, False, 60), W / 2, 680, max(ta, q({"sur": v.get("a")}, ta)), "pop"))
        ou = Image.new("RGBA", (200, 90), (0, 0, 0, 0))
        ImageDraw.Draw(ou).text((100, 45), "OU", font=police(52, 900), fill=GRIS, anchor="mm")
        els.append(El(ou, W / 2, 830, ta + 0.5, None, "fondu"))
        els.append(El(plaque(str(v.get("b", ""))[:22], OR, False, 60), W / 2, 980, max(ta + 0.6, q({"sur": v.get("b")}, ta + 0.8)), "pop"))
        els.append(El(plaque("DIS-LE EN COMMENTAIRE", BLANC, False, 30), W / 2, 1160, ta + 1.6, "ding", "fondu"))
    elif typ == "suivant":
        lab = Image.new("RGBA", (600, 50), (0, 0, 0, 0))
        ImageDraw.Draw(lab).text((300, 25), "PROCHAIN ÉPISODE", font=police(26, "mono"), fill=VERT, anchor="mm")
        els.append(El(lab, W / 2, 560, t0 + 0.1, None, "fondu"))
        c = Image.new("RGBA", (560, 380), (0, 0, 0, 0))
        d = ImageDraw.Draw(c)
        d.rounded_rectangle([0, 0, 559, 379], radius=34, fill=CARTE + (255,), outline=VERT, width=4)
        icone(d, 280, 130, v.get("icone", "document"), BLANC, 1.8)
        texte_centre(d, str(v.get("episode", "")).upper()[:36], police(40, 900), 500, 250, 280)
        els.append(El(lueur(c, VERT, 34, 0.55), W / 2, 820, t0 + 0.35, "ding"))
    return els


# --------------------------------------------------------------------------- titre et sous-titres
def calque_titre(titre):
    c = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    segs = segments(titre)
    f = police(84, 900)
    lignes, cour = [], []
    for m in segs:
        if cour and d.textlength(" ".join(x[0] for x in cour + [m]), font=f) > W - 130:
            lignes.append(cour)
            cour = [m]
        else:
            cour.append(m)
    if cour:
        lignes.append(cour)
    y = 20
    for li in lignes[:2]:
        x = (W - d.textlength(" ".join(x[0] for x in li), font=f)) / 2
        for mot, col in li:
            d.text((x + 3, y + 4), mot, font=f, fill=(0, 0, 0))
            d.text((x, y), mot, font=f, fill=col or BLANC)
            x += d.textlength(mot + " ", font=f)
        y += 100
    return c


def blocs_phrase(ph):
    """Découpe la phrase à l'écran en blocs de ≤ 11 mots (coupure de préférence après une ponctuation)."""
    mots = ph.get("_ecran", [])
    blocs, cour = [], []
    for k, m in enumerate(mots):
        cour.append(m)
        reste = len(mots) - k - 1
        if (len(cour) >= 11) or (len(cour) >= 6 and re.search(r"[,;:]$", m[0]) and reste >= 3):
            blocs.append(cour)
            cour = []
    if cour:
        if blocs and len(cour) <= 2:
            blocs[-1].extend(cour)
        else:
            blocs.append(cour)
    return blocs


def dessiner_sous_titres(img, d, bloc, t):
    f = police(62, 800)
    lignes, cour = [], []
    for m in bloc:
        if cour and d.textlength(" ".join(x[0] for x in cour + [m]), font=f) > W - 150:
            lignes.append(cour)
            cour = [m]
        else:
            cour.append(m)
    if cour:
        lignes.append(cour)
    y = Y_SOUS_TITRES - (len(lignes) - 1) * 38
    # surlignage des mots-clés déjà dits : calque à part (fusion transparente), puis le texte par-dessus
    surl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(surl)
    yy = y
    for li in lignes:
        x = (W - d.textlength(" ".join(x[0] for x in li), font=f)) / 2
        for mot, col, tm in li:
            lw = d.textlength(mot, font=f)
            if col and t >= tm - 0.03:
                k = min(1.0, (t - tm + 0.03) / 0.15)
                ds.rounded_rectangle([x - 8, yy + 4, x + lw + 8, yy + 76], radius=12, fill=col + (int(52 * k),))
            x += lw + d.textlength(" ", font=f)
        yy += 78
    img.alpha_composite(surl)
    d = ImageDraw.Draw(img)
    for li in lignes:
        x = (W - d.textlength(" ".join(x[0] for x in li), font=f)) / 2
        for mot, col, tm in li:
            lw = d.textlength(mot, font=f)
            dit = t >= tm - 0.03
            d.text((x + 3, y + 4), mot, font=f, fill=(0, 0, 0))
            d.text((x, y), mot, font=f, fill=(col or BLANC) if dit else ATTENTE_MOT)
            x += lw + d.textlength(" ", font=f)
        y += 78


# --------------------------------------------------------------------------- rendu
def fond():
    base = Image.new("RGB", (W, H + 72), FOND)
    d = ImageDraw.Draw(base)
    for x in range(0, W, 72):
        d.line([(x, 0), (x, H + 72)], fill=(17, 22, 27))
    for y in range(0, H + 72, 72):
        d.line([(0, y), (W, y)], fill=(17, 22, 27))
    halo = Image.new("L", (W // 4, H // 4), 0)
    ImageDraw.Draw(halo).ellipse([-40, 80, W // 4 + 40, 330], fill=60)
    halo = halo.filter(ImageFilter.GaussianBlur(40)).resize((W, H))
    voile = Image.new("RGBA", (W, H), VERT + (0,))
    voile.putalpha(halo.point(lambda v: v // 3))
    m = Image.new("L", (W // 4, H // 4), 255)
    ImageDraw.Draw(m).ellipse([-70, -40, W // 4 + 70, H // 4 + 40], fill=0)
    m = m.filter(ImageFilter.GaussianBlur(55)).resize((W, H))
    ombre = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ombre.putalpha(m)
    voile.alpha_composite(ombre)
    return base, voile


def ffmpeg():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"


def rendre(script, gauche, droite, duree, sortie):
    """Rend la vidéo. Retourne la liste des bruitages [(t, type)]."""
    base, voile = fond()
    scenes = []
    sons = []
    for i, sc in enumerate(script["scenes"]):
        els = elements(sc)
        blocs = []
        for ph in sc["phrases"]:
            for b in blocs_phrase(ph):
                if b:
                    blocs.append((b[0][2] if blocs else ph["t0"], b))
        if i == 0 and blocs:
            blocs[0] = (0.0, blocs[0][1])
        scenes.append({"t0": sc["t0"], "t1": sc["t1"], "titre": calque_titre(sc.get("titre", "")), "els": els, "blocs": blocs})
        if i > 0:
            sons.append((sc["t0"], "whoosh"))
        sons += [(e.t + 0.03, e.son) for e in els if e.son]
    cmd = [ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", sortie]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    f_mono = police(26, "mono")
    for k in range(int(math.ceil(duree * FPS))):
        t = k / FPS
        off = int((t * 16) % 72)
        img = base.crop((0, off, W, off + H)).convert("RGBA")
        img.alpha_composite(voile)
        d = ImageDraw.Draw(img, "RGBA")
        d.text((48, 96), gauche, font=f_mono, fill=GRIS)
        lw = d.textlength(droite, font=f_mono)
        d.text((W - 48 - lw, 96), droite, font=f_mono, fill=BLANC)
        r = 7 + 3 * (0.5 + 0.5 * math.sin(t * 5))
        d.ellipse([W - 70 - lw - r, 111 - r, W - 70 - lw + r, 111 + r], fill=VERT)
        d.rectangle([0, 148, W, 153], fill=(28, 34, 42))
        d.rectangle([0, 148, int(W * min(1, t / duree)), 153], fill=VERT)
        sc = [s for s in scenes if s["t0"] <= t + 1e-6][-1]
        lt = t - sc["t0"]
        # titre : glisse et apparaît (déjà là sur la 1re image)
        if sc["t0"] == 0 or lt >= 0.25:
            img.alpha_composite(sc["titre"], (0, 170))
        else:
            a = lt / 0.25
            c = sc["titre"].copy()
            c.putalpha(c.getchannel("A").point(lambda v: int(v * a)))
            img.alpha_composite(c, (0, 170 + int(24 * (1 - a))))
        d = ImageDraw.Draw(img, "RGBA")
        for e in sc["els"]:
            if e.dessin:
                e.dessin(img, d, t)
        for e in sc["els"]:
            if e.calque is not None:
                poser(img, e, t)
        d = ImageDraw.Draw(img, "RGBA")
        bloc = [b for b in sc["blocs"] if b[0] <= t + 0.05]
        bloc = (bloc[-1] if bloc else (sc["blocs"][0] if sc["blocs"] else None))
        if bloc:
            dessiner_sous_titres(img, d, bloc[1], t)
        proc.stdin.write(img.convert("RGB").tobytes())
    proc.stdin.close()
    proc.wait()
    if proc.returncode:
        raise RuntimeError("ffmpeg a échoué pendant le rendu")
    return sons
