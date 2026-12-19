"""Vidéos TikTok automatiques du compte finance « La Finance Expliquée » (@finance.expliquee).

Commande : python -m lmf.main finance <creneau>   (creneau = serie | hors_serie)
1. script (Gemini, 2e clé en premier) selon le brief de Mathis : accroche, méthode naïve, mécanisme, résultat,
   « mais attention », verdict, fin ; ~155-165 mots, nombres en lettres dans la voix ;
2. voix ElevenLabs « Nicolas » (crédits Creator, jamais de dépassement : vérification avant chaque génération) ;
3. montage 1080×1920 dans la DA finance (fond sombre, grille qui défile, vert/rouge/or, sous-titres, bruitages),
   SANS musique ; durée calée entre 1 min 01 et 1 min 05 ;
4. envoi sur Telegram : la vidéo, puis la légende à coller et le commentaire à épingler.
"""
import base64
import datetime as dt
import json
import math
import os
import re
import subprocess
import tempfile
import wave

import numpy as np
import requests
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from . import config as C
from . import gemini

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ETAT = os.path.join(RACINE, "data", "finance.json")
POLICES = os.path.join(RACINE, "assets", "fonts")
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

W, H, FPS = 1080, 1920, 30
DUREE_MIN, DUREE_MAX, DUREE_CIBLE = 61.2, 64.8, 63.0
FOND = (7, 9, 11)
VERT, ROUGE, OR = (25, 211, 138), (255, 90, 90), (245, 196, 81)
BLANC, GRIS, CARTE = (244, 246, 250), (142, 151, 168), (17, 21, 27)
COULEURS = {"vert": VERT, "rouge": ROUGE, "or": OR, "blanc": BLANC}
VOIX = os.environ.get("FINANCE_VOIX", "Nicolas")
MODELE_TTS = os.environ.get("FINANCE_MODELE_TTS", "eleven_multilingual_v2")
MARGE = 0.10   # 10 % du quota mensuel jamais dépensés


# --------------------------------------------------------------------------- état
def charger():
    try:
        with open(ETAT, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"file_serie": [], "publies": [], "derniers": []}


def sauver(e):
    with open(ETAT, "w", encoding="utf-8") as f:
        json.dump(e, f, ensure_ascii=False, indent=1)


# --------------------------------------------------------------------------- script
BRIEF = """Tu écris une vidéo TikTok d'UNE minute pour « La Finance Expliquée » (@finance.expliquee), compte de
vulgarisation finance et fiscalité françaises. Public : jeunes 18-30 ans. Ton pédagogique, tutoiement, phrases courtes,
zéro jargon non expliqué. Toujours honnête : jamais de promesse de gain, toujours le risque ou la limite.
Ce n'est pas un conseil en investissement : dis-le dans la voix (une courte phrase), jamais en petit texte.
Chiffres 2026 de référence (vérifie le reste par recherche) : flat tax (PFU) 31,4 %. Calcule toi-même les exemples.

STRUCTURE (6 à 8 scènes) :
1. Accroche choc dès la 1re seconde (un chiffre énorme ou une situation).
2. Le problème ou la méthode naïve, avec son coût chiffré.
3. « Les entrepreneurs font autrement » : le mécanisme pas à pas.
4. Résultat chiffré : comparaison avant / après.
5. « Mais attention » : conditions, risques, limites.
6. Verdict en 2 cartes (pour / contre).
7. Fin : teaser de l'épisode suivant (si série) OU question binaire qui fait commenter.

LONGUEUR : la voix entière fait 150 à 165 mots (environ 1 minute). C'est impératif.
VOIX : nombres ÉCRITS EN LETTRES (« trente et un virgule quatre pour cent », « deux millions d'euros »),
sigles épelés avec des points (« P.E.A. », « L.M.N.P. »).
SOUS-TITRES : le même texte que la voix mais avec les chiffres en chiffres (« 31,4 % », « 2 M€ ») ;
entoure UN ou deux mots importants par scène avec [+mot] (positif, vert) ou [-mot] (négatif, rouge).
TITRE de chaque scène : 2 à 5 mots, gros titre en haut de l'écran, un mot coloré avec [+…] ou [-…].

VISUEL de chaque scène, un de ces types (champs exacts) :
- {"type":"chiffre","valeur":2000000,"affiche":"2 M€","legende":"ta holding","couleur":"or|vert|rouge"}
- {"type":"cartes","elements":[{"label":"TOI","montant":"2 M€"},{"label":"HOLDING","montant":"0 € d'impôt"},{"label":"ÉTAT","montant":"0 €"}]}  (2 ou 3 cartes, labels courts en majuscules)
- {"type":"comparaison","barres":[{"label":"Sans montage","valeur":628000,"affiche":"628 000 €","couleur":"rouge"},{"label":"Avec","valeur":232000,"affiche":"232 000 €","couleur":"vert"}],"puce":"÷ 2,7"}
- {"type":"attention","points":["Il faut garder les titres 2 ans","Risque de requalification"]}  (2-3 points de 40 caractères max)
- {"type":"verdict","pour":["Impôt reporté","Effet de levier"],"contre":["Montage coûteux"]}
- {"type":"question","a":"Intelligent","b":"Faille fiscale"}
- {"type":"titre"}  (juste le grand titre)
"""


def _prompt(sujet, e):
    deja = "\n".join("- " + t for t in e.get("publies", [])[-80:]) or "- (rien)"
    return f"""{BRIEF}

SUJET : {sujet['sujet']}{(' — ' + sujet['detail']) if sujet.get('detail') else ''}
{"SÉRIE : " + sujet['serie'] + " · " + sujet['label'] + " (fin = teaser de l'épisode suivant : " + sujet.get('suivant', 'la suite') + ")" if sujet.get('serie') else "HORS-SÉRIE : fin = question binaire qui fait commenter."}
Déjà publiés (ne répète pas) :
{deja}

Réponds uniquement en JSON :
{{"titre": "titre court de la vidéo",
  "scenes": [{{"voix": "...", "sous_titres": "...", "titre": "...", "visuel": {{...}}}}],
  "legende": "2 ou 3 lignes d'accroche, sans hashtag",
  "hashtags": ["#...", "#...", "#...", "#...", "#..."],
  "commentaire": "commentaire à épingler : hypothèses des chiffres + une question pour faire commenter",
  "sources": ["url", "url"]}}"""


def choisir_sujet(creneau, e):
    """12 h : l'épisode suivant de la série en cours ; 18 h : un hors-série (actualité ou question qui fait réagir)."""
    if creneau == "serie":
        if not e.get("file_serie"):
            prop = gemini.json_(f"""Propose la prochaine SÉRIE de 6 épisodes pour le compte TikTok « La Finance Expliquée »
(montages financiers et fiscaux expliqués aux jeunes). Séries déjà faites : Montages fiscaux des entrepreneurs (holding, SCI,
apport-cession, démembrement, pacte Dutreil, LMNP), rachats d'entreprise (OBO, OBO avec fonds, LBO, MBO, MBI, revente).
Déjà publiés : {", ".join(e.get("publies", [])[-60:])}.
Réponds en JSON : {{"serie": "NOM EN MAJUSCULES (2-3 mots)", "episodes": ["sujet 1", "sujet 2", "sujet 3", "sujet 4", "sujet 5", "sujet 6"]}}""",
                                temperature=0.8)
            e["file_serie"] = [{"serie": prop["serie"], "sujet": s} for s in prop["episodes"][:6]]
        s = dict(e["file_serie"][0])
        n = e.get("episode_" + s["serie"], 0) + 1
        s["label"] = f"ÉP.{n:02d} · {s['sujet'][:18].upper()}"
        s["suivant"] = e["file_serie"][1]["sujet"] if len(e["file_serie"]) > 1 else "une nouvelle série"
        return s
    prop = _json_secours(f"""Trouve UN sujet hors-série pour une vidéo TikTok finance d'une minute (« La Finance Expliquée »).
Il doit faire réagir des 18-30 ans : une actualité économique ou financière de la semaine en France ou dans le monde (cherche-la),
ou une question d'argent qui divise. Exemples déjà faits : IPO Anthropic, milliardaires « Buy Borrow Die », GTA 6 et la Bourse,
ETF expliqués, pension ou demi-part. Pas de crypto, pas de produit à risque à promouvoir, pas de politique partisane.
Déjà publiés : {", ".join(e.get("publies", [])[-60:])}.
Réponds en JSON : {{"sujet": "...", "theme": "2 mots en majuscules pour l'étiquette"}}""", temperature=0.9)
    return {"sujet": prop["sujet"], "serie": None, "label": (prop.get("theme") or "HORS-SÉRIE").upper()[:24]}


def _json_secours(prompt, temperature):
    try:
        return gemini.json_(prompt, temperature=temperature, recherche=True)
    except gemini.ErreurGemini:
        return gemini.json_(prompt, temperature=temperature)


def _mots(t):
    return len(re.findall(r"[\wÀ-ÿ'’-]+", t or ""))


def ecrire(sujet, e):
    C.CLE_2_EN_PREMIER = True   # la 2e clé Gemini d'abord : le quota du Média Français reste aux posts
    try:
        s = gemini.json_(_prompt(sujet, e), temperature=0.6, recherche=True)
    except gemini.ErreurGemini as ex:
        print(f"Recherche Google saturée ({ex}) : script écrit sans recherche.")
        s = gemini.json_(_prompt(sujet, e), temperature=0.6)
    for _ in range(2):
        n = sum(_mots(sc.get("voix")) for sc in s.get("scenes", []))
        if 145 <= n <= 172:
            break
        s = gemini.json_(f"""Ce script de vidéo fait {n} mots de voix. Réécris-le pour qu'il fasse ENTRE 152 ET 162 MOTS,
même structure, mêmes champs JSON, même sens. Réponds uniquement avec le JSON complet.
{json.dumps(s, ensure_ascii=False)}""", temperature=0.3)
    if not 6 <= len(s.get("scenes", [])) <= 9:
        raise RuntimeError(f"script invalide ({len(s.get('scenes', []))} scènes)")
    for sc in s["scenes"]:
        sc["voix"] = en_lettres(sc["voix"])
    return s


def en_lettres(t):
    """Filet de sécurité : les chiffres oubliés dans la voix sont écrits en lettres."""
    try:
        from num2words import num2words
    except ImportError:
        return t
    t = t.replace("M€", " millions d'euros").replace("k€", " mille euros").replace("€", " euros").replace("%", " pour cent")

    def rempl(m):
        brut = m.group(0).replace("\u202f", "").replace(" ", "")
        if "," in brut:
            ent, dec = brut.split(",", 1)
            return f"{num2words(int(ent), lang='fr')} virgule {num2words(int(dec), lang='fr')}"
        return num2words(int(brut), lang="fr")
    t = re.sub(r"\d[\d\u202f ]*(?:,\d+)?", lambda m: rempl(m) + " ", t)
    t = re.sub(r"(millions?|milliards?) euros", r"\1 d'euros", re.sub(r" {2,}", " ", t))
    return t.replace(" ,", ",").replace(" .", ".")


# --------------------------------------------------------------------------- voix
def _eleven(chemin, **kw):
    cle = os.environ.get("ELEVENLABS_API_KEY", "")
    if not cle:
        raise RuntimeError("secret ELEVENLABS_API_KEY absent")
    return requests.request(kw.pop("methode", "GET"), "https://api.elevenlabs.io" + chemin,
                            headers={"xi-api-key": cle}, timeout=kw.pop("timeout", 60), **kw)


def credits():
    r = _eleven("/v1/user/subscription")
    r.raise_for_status()
    s = r.json()
    return s["character_limit"] - s["character_count"], s["character_limit"], s.get("next_character_count_reset_unix")


def assez_de_credits(nb_car, creneau):
    restant, limite, reset = credits()
    marge = int(limite * MARGE) + 1100
    jours = max(1, math.ceil(((reset or 0) - dt.datetime.now().timestamp()) / 86400)) if reset else 30
    # le hors-série saute d'abord quand il faut économiser : on garde de quoi faire la série jusqu'au renouvellement
    reserve_serie = 0 if creneau == "serie" else jours * 1100
    return restant - nb_car >= marge + reserve_serie, restant, limite


def voix_id():
    r = _eleven("/v1/voices")
    r.raise_for_status()
    for v in r.json().get("voices", []):
        if VOIX.lower() in (v.get("name") or "").lower():
            return v["voice_id"]
    raise RuntimeError(f"voix « {VOIX} » absente de My Voices")


def generer_voix(texte, dossier):
    r = _eleven(f"/v1/text-to-speech/{voix_id()}/with-timestamps", methode="POST", timeout=180,
                json={"text": texte, "model_id": MODELE_TTS,
                      "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.25}})
    if not r.ok:
        raise RuntimeError(f"ElevenLabs {r.status_code} : {r.text[:200]}")
    d = r.json()
    mp3 = os.path.join(dossier, "voix.mp3")
    with open(mp3, "wb") as f:
        f.write(base64.b64decode(d["audio_base64"]))
    al = d.get("alignment") or d.get("normalized_alignment") or {}
    return mp3, al.get("character_start_times_seconds", []), al.get("character_end_times_seconds", [])


def ffmpeg():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"


def vers_wav(mp3, wav, tempo=1.0):
    filtre = ["-af", f"atempo={tempo:.4f}"] if abs(tempo - 1) > 0.001 else []
    subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-i", mp3, *filtre, "-ac", "1", "-ar", "44100", wav], check=True)
    with wave.open(wav) as w:
        return w.getnframes() / w.getframerate()


# --------------------------------------------------------------------------- bruitages
def bruitages(evenements, duree, sr=44100):
    piste = np.zeros(int((duree + 1) * sr), dtype=np.float32)
    rng = np.random.default_rng(3)

    def ajoute(t, son):
        i = int(t * sr)
        j = min(len(piste), i + len(son))
        if 0 <= i < len(piste):
            piste[i:j] += son[: j - i]
    for t, kind in evenements:
        if kind == "pop":
            n = int(0.09 * sr)
            x = np.arange(n) / sr
            son = np.sin(2 * np.pi * (900 - 3000 * x) * x) * np.exp(-x * 45) * 0.22
        elif kind == "whoosh":
            n = int(0.35 * sr)
            x = np.arange(n) / n
            bruit = rng.standard_normal(n)
            bruit = np.convolve(bruit, np.ones(18) / 18, mode="same")
            son = bruit * np.sin(np.pi * x) ** 2 * 0.16
        elif kind == "ding":
            n = int(0.6 * sr)
            x = np.arange(n) / sr
            son = (np.sin(2 * np.pi * 1318 * x) + 0.5 * np.sin(2 * np.pi * 1976 * x)) * np.exp(-x * 7) * 0.12
        else:   # thud
            n = int(0.25 * sr)
            x = np.arange(n) / sr
            son = np.sin(2 * np.pi * (90 - 120 * x) * x) * np.exp(-x * 18) * 0.35
        ajoute(t, son.astype(np.float32))
    return piste


# --------------------------------------------------------------------------- dessin
_cache_polices = {}


def police(taille, poids=800):
    cle = (taille, poids)
    if cle not in _cache_polices:
        chemin = MONO if poids == "mono" else os.path.join(POLICES, f"Inter-{poids}.ttf")
        _cache_polices[cle] = ImageFont.truetype(chemin, taille)
    return _cache_polices[cle]


def segments(texte):
    """« un [+mot] clé » → [(« un », blanc), (« mot », vert), (« clé », blanc)] mot par mot."""
    out = []
    for m in re.finditer(r"\[([+-])([^\]]+)\]|(\S+)", texte or ""):
        if m.group(3):
            out.append((m.group(3), BLANC))
        else:
            for mot in m.group(2).split():
                out.append((mot, VERT if m.group(1) == "+" else ROUGE))
    return out


def lignes_centrees(d, mots, f, largeur_max, y, interligne, ombre=False):
    lignes, cour = [], []
    for m in mots:
        essai = cour + [m]
        if cour and d.textlength(" ".join(x[0] for x in essai), font=f) > largeur_max:
            lignes.append(cour)
            cour = [m]
        else:
            cour = essai
    if cour:
        lignes.append(cour)
    for li in lignes:
        total = d.textlength(" ".join(x[0] for x in li), font=f)
        x = (W - total) / 2
        for mot, coul in li:
            if ombre:
                d.text((x + 3, y + 4), mot, font=f, fill=(0, 0, 0))
            d.text((x, y), mot, font=f, fill=coul)
            x += d.textlength(mot + " ", font=f)
        y += interligne
    return y


def ease_back(p):
    p = max(0.0, min(1.0, p))
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2


def coller_pop(img, calque, cx, cy, p):
    """Colle un calque RGBA centré en (cx, cy), avec un effet « pop » (0 → 1)."""
    if p <= 0:
        return
    s = ease_back(min(1.0, p / 0.35))
    if s <= 0.02:
        return
    if abs(s - 1) > 0.01:
        calque = calque.resize((max(1, int(calque.width * s)), max(1, int(calque.height * s))), Image.BILINEAR)
    img.alpha_composite(calque, (int(cx - calque.width / 2), int(cy - calque.height / 2)))


def carte(label, montant, larg=300, haut=210, accent=VERT):
    c = Image.new("RGBA", (larg, haut), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([0, 0, larg - 1, haut - 1], radius=28, fill=CARTE + (255,), outline=(40, 48, 60), width=3)
    d.ellipse([larg / 2 - 26, 24, larg / 2 + 26, 76], fill=accent + (60,), outline=accent, width=3)
    tl = 30 if d.textlength(label, font=police(30, "mono")) < larg - 24 else 22
    d.text((larg / 2, 112), label, font=police(tl, "mono"), fill=GRIS, anchor="mm")
    taille = 44 if d.textlength(montant, font=police(44, 900)) < larg - 30 else 32
    d.text((larg / 2, 166), montant, font=police(taille, 900), fill=BLANC, anchor="mm")
    return c


def pilule(texte, coul, taille=40):
    f = police(taille, 900)
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    lw = int(tmp.textlength(texte, font=f)) + 70
    c = Image.new("RGBA", (lw, taille + 46), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([0, 0, lw - 1, taille + 45], radius=(taille + 46) // 2, fill=coul + (40,), outline=coul, width=4)
    d.text((lw / 2, (taille + 46) / 2), texte, font=f, fill=coul, anchor="mm")
    return c


def visuel_elements(v):
    """Liste de (calque, cx, cy, retard_s, son) pour un visuel ; les compteurs sont gérés à part."""
    t = (v or {}).get("type", "titre")
    els = []
    if t == "cartes":
        cartes = (v.get("elements") or [])[:3]
        n = max(1, len(cartes))
        larg = 300 if n == 3 else 380
        xs = [W / 2] if n == 1 else ([W / 2 - 230, W / 2 + 230] if n == 2 else [190, 540, 890])
        for i, (cx, el) in enumerate(zip(xs, cartes)):
            accent = [OR, VERT, ROUGE][i % 3]
            els.append((carte(str(el.get("label", ""))[:16].upper(), str(el.get("montant", ""))[:16], larg, 220, accent),
                        cx, 820, 0.45 * i, "pop"))
    elif t == "comparaison":
        barres = (v.get("barres") or [])[:2]
        vmax = max([abs(float(b.get("valeur", 1) or 1)) for b in barres] + [1])
        for i, b in enumerate(barres):
            coul = COULEURS.get(b.get("couleur"), [ROUGE, VERT][i % 2])
            longueur = int(820 * abs(float(b.get("valeur", 1) or 1)) / vmax)
            c = Image.new("RGBA", (900, 170), (0, 0, 0, 0))
            d = ImageDraw.Draw(c)
            d.text((10, 8), str(b.get("label", ""))[:28], font=police(36, 800), fill=GRIS)
            longueur = max(longueur, 18)
            d.rounded_rectangle([10, 64, 10 + longueur, 134], radius=20, fill=coul)
            texte_val = str(b.get("affiche", ""))
            if longueur > d.textlength(texte_val, font=police(40, 900)) + 40:
                d.text((24, 99), texte_val, font=police(40, 900), fill=FOND, anchor="lm")
            else:
                d.text((longueur + 30, 99), texte_val, font=police(40, 900), fill=coul, anchor="lm")
            els.append((c, W / 2, 700 + 210 * i, 0.6 * i, "whoosh"))
        if v.get("puce"):
            els.append((pilule(str(v["puce"])[:14], OR, 52), W / 2, 1150, 1.4, "ding"))
    elif t == "attention":
        els.append((pilule("MAIS ATTENTION", ROUGE, 46), W / 2, 640, 0, "thud"))
        for i, p in enumerate((v.get("points") or [])[:3]):
            c = Image.new("RGBA", (920, 110), (0, 0, 0, 0))
            d = ImageDraw.Draw(c)
            d.rounded_rectangle([0, 0, 919, 109], radius=24, fill=CARTE + (255,), outline=(70, 30, 30), width=3)
            d.ellipse([28, 38, 62, 72], fill=ROUGE)
            d.text((90, 55), str(p)[:42], font=police(38, 800), fill=BLANC, anchor="lm")
            els.append((c, W / 2, 800 + 140 * i, 0.5 + 0.5 * i, "pop"))
    elif t == "verdict":
        for i, (cle, coul, signe) in enumerate((("pour", VERT, "+"), ("contre", ROUGE, "−"))):
            c = Image.new("RGBA", (470, 520), (0, 0, 0, 0))
            d = ImageDraw.Draw(c)
            d.rounded_rectangle([0, 0, 469, 519], radius=30, fill=CARTE + (255,), outline=coul, width=4)
            d.ellipse([195, 26, 275, 106], fill=coul)
            d.text((235, 66), signe, font=police(64, 900), fill=FOND, anchor="mm")
            y = 150
            for item in (v.get(cle) or [])[:3]:
                y = lignes_centrees_local(d, str(item)[:40], police(34, 800), 400, y, 235)
                y += 20
            els.append((c, W / 2 + (-250 if i == 0 else 250), 860, 0.5 * i, "ding" if i == 0 else "thud"))
    elif t == "question":
        for i, (cle, coul) in enumerate((("a", VERT), ("b", OR))):
            els.append((pilule(str(v.get(cle, ""))[:20], coul, 54), W / 2, 720 + 230 * i, 0.5 * i, "pop"))
        c = Image.new("RGBA", (200, 90), (0, 0, 0, 0))
        ImageDraw.Draw(c).text((100, 45), "OU", font=police(50, 900), fill=GRIS, anchor="mm")
        els.append((c, W / 2, 835, 0.3, None))
    return els


def lignes_centrees_local(d, texte, f, largeur, y, cx):
    mots, cour, lignes = texte.split(), "", []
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
        d.text((cx, y), li, font=f, fill=BLANC, anchor="ma")
        y += int(f.size * 1.2)
    return y


def fond_grille():
    """Fond : noir, grille fine (deux fois plus haute pour défiler), halo vert, vignettage."""
    base = Image.new("RGB", (W, H * 2), FOND)
    d = ImageDraw.Draw(base)
    for x in range(0, W, 72):
        d.line([(x, 0), (x, H * 2)], fill=(18, 23, 28), width=1)
    for y in range(0, H * 2, 72):
        d.line([(0, y), (W, y)], fill=(18, 23, 28), width=1)
    halo = Image.new("L", (W, H), 0)
    ImageDraw.Draw(halo).ellipse([-200, 300, W + 200, 1300], fill=40)
    halo = halo.filter(ImageFilter.GaussianBlur(160))
    vign = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vign).rectangle([0, 0, W, H], fill=0)
    m = Image.new("L", (W, H), 255)
    ImageDraw.Draw(m).ellipse([-300, -200, W + 300, H + 200], fill=0)
    vign = m.filter(ImageFilter.GaussianBlur(220))
    return base, halo, vign


def rendre(script, sujet, scenes_t, mots_t, duree, sortie_video):
    """Rend la vidéo image par image (PIL) et l'envoie à ffmpeg."""
    base, halo, vign = fond_grille()
    # halo vert + vignettage précalculés une fois, posés par-dessus la grille qui défile
    voile = Image.new("RGBA", (W, H), VERT + (0,))
    voile.putalpha(halo.point(lambda v: v // 3))
    ombre = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ombre.putalpha(vign)
    voile.alpha_composite(ombre)
    serie = (sujet.get("serie") or "LA FINANCE EXPLIQUÉE")[:26]
    label = sujet.get("label", "")[:28]
    # calques des visuels, préparés une fois
    prep = []
    for sc, (t0, t1) in zip(script["scenes"], scenes_t):
        prep.append((t0, t1, segments(sc.get("titre", "")), visuel_elements(sc.get("visuel")), sc.get("visuel") or {}))
    cmd = [ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", sortie_video]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n_images = int(math.ceil(duree * FPS))
    for k in range(n_images):
        t = k / FPS
        off = int((t * 18) % 72)
        img = base.crop((0, off, W, off + H)).convert("RGBA")
        img.alpha_composite(voile)
        d = ImageDraw.Draw(img)
        # chrome
        d.text((48, 96), serie, font=police(26, "mono"), fill=GRIS)
        pulse = 0.5 + 0.5 * math.sin(t * 5)
        lw = d.textlength(label, font=police(26, "mono"))
        d.text((W - 48 - lw, 96), label, font=police(26, "mono"), fill=BLANC)
        r = 7 + 3 * pulse
        d.ellipse([W - 72 - lw - r, 110 - r, W - 72 - lw + r, 110 + r], fill=VERT)
        d.rectangle([0, 146, W, 152], fill=(30, 36, 44))
        d.rectangle([0, 146, int(W * min(1, t / duree)), 152], fill=VERT)
        # scène courante (la 1re est visible dès l'image 0)
        i_sc = max([i for i, p in enumerate(prep) if t >= p[0] - 1e-6] or [0])
        t0, t1, titre, els, v = prep[i_sc]
        lt = t - t0 if i_sc > 0 else 10.0
        lignes_centrees(d, titre, police(86, 900), W - 140, 250, 100)
        for calque, cx, cy, retard, _ in els:
            coller_pop(img, calque, cx, cy, (lt - retard) if i_sc > 0 or retard > 0 else 1.0)
        if v.get("type") == "cartes":
            n = min(3, len(v.get("elements") or []))
            xs = [W / 2] if n == 1 else ([W / 2 - 230, W / 2 + 230] if n == 2 else [190, 540, 890])
            demi = (300 if n == 3 else 380) / 2
            for a in range(n - 1):
                debut_fleche = 0.45 * (a + 1) + 0.2
                if lt < debut_fleche:
                    continue
                x0, x1, y = xs[a] + demi + 6, xs[a + 1] - demi - 6, 1000
                # flèche courbe sous les cartes, avec un jeton € qui circule
                pts = [(x0 - 40 + (x1 - x0 + 80) * u / 20, y + 60 * math.sin(math.pi * u / 20)) for u in range(21)]
                d.line(pts, fill=OR, width=5)
                d.polygon([(pts[-1][0] + 4, pts[-1][1]), (pts[-1][0] - 16, pts[-1][1] - 12), (pts[-1][0] - 14, pts[-1][1] + 12)], fill=OR)
                u = ((lt - debut_fleche) * 0.8) % 1
                jx, jy = pts[int(u * 20)]
                d.ellipse([jx - 20, jy - 20, jx + 20, jy + 20], fill=OR)
                d.text((jx, jy), "€", font=police(26, 900), fill=FOND, anchor="mm")
        if v.get("type") == "chiffre":
            p = min(1.0, max(0.0, lt / 1.2)) if i_sc > 0 else 1.0
            affiche = str(v.get("affiche", ""))
            val = v.get("valeur")
            if isinstance(val, (int, float)) and p < 1:
                # compteur qui défile, puis le texte exact
                courant = val * (1 - (1 - p) ** 3)
                affiche = f"{courant:,.0f}".replace(",", " ") if abs(val) >= 100 else f"{courant:.1f}".replace(".", ",")
            coul = COULEURS.get(v.get("couleur"), OR)
            f = police(170 if len(affiche) <= 8 else 120, 900)
            d.text((W / 2, 840), affiche, font=f, fill=coul, anchor="mm")
            d.text((W / 2, 1010), str(v.get("legende", ""))[:34], font=police(44, 800), fill=GRIS, anchor="mm")
        # sous-titres : groupe de mots en cours
        groupe = [m for m in mots_t if m[1] <= t + 0.05][-1:] or mots_t[:1]
        if groupe:
            g = groupe[0][2]
            lignes_centrees(d, g, police(64, 800), W - 160, 1420, 82, ombre=True)
        proc.stdin.write(img.convert("RGB").tobytes())
    proc.stdin.close()
    proc.wait()
    if proc.returncode:
        raise RuntimeError("ffmpeg a échoué pendant le rendu")


def caler_temps(script, debuts, fins, tempo):
    """Temps de début de chaque scène et groupes de sous-titres (2 à 4 mots) à partir de l'alignement ElevenLabs."""
    texte, bornes = "", []
    for sc in script["scenes"]:
        debut = len(texte)
        texte += sc["voix"].strip() + " "
        bornes.append((debut, len(texte)))

    def temps(i):
        if not debuts:
            return 0
        i = min(max(0, i), len(debuts) - 1)
        return debuts[i] / tempo
    scenes_t = [(temps(a), temps(b - 1)) for a, b in bornes]
    groupes = []
    for (t0, t1), sc in zip(scenes_t, script["scenes"]):
        segs = segments(sc.get("sous_titres") or sc["voix"])
        paquets = [segs[i:i + 3] for i in range(0, len(segs), 3)]
        for j, p in enumerate(paquets):
            groupes.append((j, t0 + (t1 - t0) * j / max(1, len(paquets)), p))
    return texte.strip(), scenes_t, groupes


# --------------------------------------------------------------------------- envoi
def envoyer_telegram(video, script, sujet, restant, limite):
    jeton = C.TELEGRAM_TOKEN
    try:
        with open(os.path.join(RACINE, "data", "prospection.json"), encoding="utf-8") as f:
            chat = json.load(f).get("telegram_chat")
    except (OSError, ValueError):
        chat = None
    if not jeton or not chat:
        print("Telegram non configuré : vidéo gardée en artefact.")
        return
    base = f"https://api.telegram.org/bot{jeton}"
    titre = f"🎬 Vidéo finance prête : {script.get('titre', sujet['sujet'])}"
    with open(video, "rb") as f:
        r = requests.post(base + "/sendVideo", data={"chat_id": chat, "caption": titre[:1000], "supports_streaming": True},
                          files={"video": ("finance.mp4", f, "video/mp4")}, timeout=300)
    if not r.ok:
        print("sendVideo :", r.text[:300])
    legende = script.get("legende", "").strip() + "\n\n" + " ".join(script.get("hashtags", [])[:5])
    requests.post(base + "/sendMessage", json={"chat_id": chat, "text": "📋 Légende à coller :\n\n" + legende}, timeout=30)
    requests.post(base + "/sendMessage", json={"chat_id": chat, "text": "📌 Commentaire à épingler :\n\n"
                                                + script.get("commentaire", "").strip()}, timeout=30)
    sources = "\n".join(script.get("sources", [])[:4])
    requests.post(base + "/sendMessage", json={"chat_id": chat, "disable_web_page_preview": True,
                                                "text": f"ℹ️ Ajoute la musique dans TikTok puis poste.\nCrédits ElevenLabs restants : "
                                                        f"{restant:,} / {limite:,}".replace(",", " ")
                                                        + (f"\nSources :\n{sources}" if sources else "")}, timeout=30)


# --------------------------------------------------------------------------- commande
ATTENTE = os.path.join(RACINE, "data", "finance_attente")


def _voix_en_attente(creneau):
    """Voix déjà payée lors d'un essai raté : on la réutilise au lieu de la régénérer."""
    try:
        with open(os.path.join(ATTENTE, "script.json"), encoding="utf-8") as f:
            d = json.load(f)
        if d.get("creneau") == creneau and os.path.exists(os.path.join(ATTENTE, "voix.mp3")):
            return d
    except (OSError, ValueError):
        pass
    return None


def _mettre_de_cote(creneau, sujet, script, mp3, debuts, fins):
    os.makedirs(ATTENTE, exist_ok=True)
    with open(mp3, "rb") as src, open(os.path.join(ATTENTE, "voix.mp3"), "wb") as dst:
        dst.write(src.read())
    with open(os.path.join(ATTENTE, "script.json"), "w", encoding="utf-8") as f:
        json.dump({"creneau": creneau, "sujet": sujet, "script": script, "debuts": debuts, "fins": fins}, f, ensure_ascii=False)
    # sauvegardé tout de suite dans le dépôt : si la suite plante, l'essai suivant le retrouve
    if os.environ.get("GITHUB_ACTIONS") != "true":
        return
    subprocess.run("git add data/finance_attente && git -c user.name=lmf-bot -c user.email=41898282+github-actions[bot]@users.noreply.github.com "
                   "commit -qm 'Voix finance mise de côté' && (git pull --rebase -q; git push -q)", shell=True, cwd=RACINE)


def _vider_attente():
    for n in ("voix.mp3", "script.json"):
        try:
            os.remove(os.path.join(ATTENTE, n))
        except OSError:
            pass


def produire(creneau):
    e = charger()
    attente = _voix_en_attente(creneau)
    if attente:
        print("Voix déjà payée lors d'un essai raté : réutilisée (0 crédit).")
        sujet, script = attente["sujet"], attente["script"]
        produire_video(creneau, e, sujet, script, os.path.join(ATTENTE, "voix.mp3"), attente["debuts"], attente["fins"])
        return
    sujet = choisir_sujet(creneau, e)
    print(f"Sujet : {sujet['sujet']} ({sujet.get('label')})")
    script = ecrire(sujet, e)
    texte = " ".join(sc["voix"].strip() for sc in script["scenes"])
    ok, restant, limite = assez_de_credits(len(texte), creneau)
    if not ok:
        print(f"Crédits ElevenLabs insuffisants avec la marge ({restant}/{limite}) : vidéo sautée.")
        from . import prospection as P
        ep = P.charger()
        P.dire(ep, f"⏸️ Vidéo finance ({creneau}) sautée : il reste {restant} crédits ElevenLabs sur {limite}, "
                   f"je garde la marge de sécurité.")
        return
    with tempfile.TemporaryDirectory() as dossier:
        mp3, debuts, fins = generer_voix(texte, dossier)
        _mettre_de_cote(creneau, sujet, script, mp3, debuts, fins)
        produire_video(creneau, e, sujet, script, mp3, debuts, fins)


def produire_video(creneau, e, sujet, script, mp3, debuts, fins):
    with tempfile.TemporaryDirectory() as dossier:
        wav = os.path.join(dossier, "voix.wav")
        duree_voix = vers_wav(mp3, wav)
        tempo = 1.0
        if duree_voix > DUREE_MAX - 0.6:
            tempo = min(1.08, duree_voix / (DUREE_MAX - 0.8))
            duree_voix = vers_wav(mp3, wav, tempo)
        duree = max(DUREE_MIN, duree_voix + 0.6)
        if duree > DUREE_MAX + 2:
            print(f"Attention : vidéo de {duree:.1f} s (voix trop longue même accélérée).")
        _, scenes_t, groupes = caler_temps(script, debuts, fins, tempo)
        mots_t = [(g[0], g[1], g[2]) for g in groupes]
        video = os.path.join(dossier, "image.mp4")
        rendre(script, sujet, scenes_t, mots_t, duree, video)
        # bruitages calés sur les apparitions
        evts = []
        for (t0, _), sc in zip(scenes_t, script["scenes"]):
            if t0 > 0.2:
                evts.append((t0, "whoosh"))
            for _, _, _, retard, son in visuel_elements(sc.get("visuel")):
                if son:
                    evts.append((t0 + retard + 0.05, son))
        with wave.open(wav) as w:
            voixs = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        sfx = bruitages(evts, duree)
        mix = np.zeros(int(duree * 44100), dtype=np.float32)
        mix[:min(len(mix), len(voixs))] += voixs[:len(mix)]
        mix += sfx[:len(mix)] * 0.6
        mix = np.clip(mix, -1, 1)
        wav_final = os.path.join(dossier, "final.wav")
        with wave.open(wav_final, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(44100)
            w.writeframes((mix * 32767).astype(np.int16).tobytes())
        sortie = os.path.join(RACINE, "finance_video.mp4")
        subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-i", video, "-i", wav_final, "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{duree:.2f}", "-movflags", "+faststart",
                        sortie], check=True)
    print(f"Vidéo : {duree:.1f} s · {sum(_mots(sc['voix']) for sc in script['scenes'])} mots · tempo {tempo:.3f}")
    restant, limite, _ = credits()
    envoyer_telegram(sortie, script, sujet, restant, limite)
    # état
    e.setdefault("publies", []).append(script.get("titre", sujet["sujet"]))
    if creneau == "serie" and e.get("file_serie"):
        fait = e["file_serie"].pop(0)
        e["episode_" + fait["serie"]] = e.get("episode_" + fait["serie"], 0) + 1
    with open(os.path.join(RACINE, "finance_derniere.json"), "w", encoding="utf-8") as f:
        json.dump({"sujet": sujet, "script": script}, f, ensure_ascii=False, indent=1)
    sauver(e)
    _vider_attente()
