"""Vidéos TikTok automatiques du compte finance « La Finance Expliquée » (@finance.expliquee).

Commande : python -m lmf.main finance <creneau>   (une vidéo par jour : hors_serie en semaine = finance de marché liée à l'actu, serie le week-end)
1. script (Gemini) : scènes → phrases {voix (nombres en lettres), ecran (chiffres)} + visuel qui se construit ;
   ~185 mots pour tomber entre 1 min 01 et 1 min 05 sans remplissage ;
2. voix ElevenLabs « Nicolas - Narrator », débit naturel, vrais silences, relue automatiquement (Whisper) ;
3. montage (lmf/finance_rendu.py) : sous-titres karaoké calés sur la voix, schémas, bruitages, SANS musique ;
4. envoi sur Telegram : la vidéo, la légende à coller, le commentaire à épingler.
"""
import base64
import datetime as dt
import json
import math
import os
import re
import subprocess
import tempfile
import time
import wave

import numpy as np
import requests

from . import config as C
from . import controle_voix
from . import finance_rendu as R
from . import gemini

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ETAT = os.path.join(RACINE, "data", "finance.json")
DUREE_MIN, DUREE_MAX, DUREE_CIBLE = 61.3, 64.6, 62.8
MOTS_MIN, MOTS_MAX = 158, 178      # moins de mots : la place des silences
MOTS_PAR_S = 2.99          # mesuré sur Nicolas (151 mots → 50,4 s) ; recalibré après chaque vidéo
# « Nicolas - Narrator » : la voix que Mathis utilisait dans ses vidéos (confirmé le 31/12). Un identifiant ou un nom.
VOIX = os.environ.get("FINANCE_VOIX", "aQROLel5sQbj1vuIVi6B")
MODELE_TTS = os.environ.get("FINANCE_MODELE_TTS", "eleven_multilingual_v2")   # comme les anciennes vidéos
MODELE_SECOURS = "eleven_multilingual_v2" if MODELE_TTS == "eleven_v3" else "eleven_v3"   # si le premier refuse la requête
REGLAGES = {   # style à 0 et stabilité 0,5 : l'ancien réglage (0,35 / 0,4) inventait des syllabes sur une minute
    "eleven_multilingual_v2": {"stability": 0.5, "similarity_boost": 0.75, "style": 0.0, "use_speaker_boost": True},
    "eleven_v3": {"stability": 0.5, "similarity_boost": 0.75},
}
ABIMES_MAX = 0.05   # au-delà de 5 % de mots abîmés : seconde prise, puis alerte sur Telegram
MARGE = 0.10   # 10 % du quota mensuel jamais dépensés


# --------------------------------------------------------------------------- état
def charger():
    try:
        with open(ETAT, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"file_serie": [], "publies": []}


def sauver(e):
    with open(ETAT, "w", encoding="utf-8") as f:
        json.dump(e, f, ensure_ascii=False, indent=1)


# --------------------------------------------------------------------------- script
BRIEF = """Tu écris une vidéo TikTok d'UNE minute pour « La Finance Expliquée » (@finance.expliquee), compte de
vulgarisation finance français. Public : 18-30 ans. Tutoiement, phrases courtes et rythmées, zéro jargon non expliqué,
chaque terme technique expliqué en 5 mots. Toujours honnête : jamais de promesse de gain, toujours le risque.
Une phrase dans la voix rappelle que ce n'est pas un conseil en investissement (jamais en petit texte).
Chiffres 2026 de référence : flat tax (P.F.U.) 31,4 %. Calcule toi-même chaque exemple, chiffres cohérents entre eux.

MODÈLE DE QUALITÉ (épisode démembrement, celui qui a le mieux marché) :
« Tu as 55 ans. Ta holding vaut 2 millions d'euros. Tu as deux enfants. Si tu leur donnes tes parts, chacun paie environ
213 000 € de droits. Pour les deux : 426 000 €. Et si tu attends ton décès, la holding aura grossi. La facture aussi.
Les familles riches font autrement. Elles coupent les parts en deux. D'un côté l'usufruit : les revenus, les dividendes.
Tu le gardes. De l'autre, la nue-propriété : la valeur des parts. Tu la donnes à tes enfants. À 55 ans, la loi dit que
la nue-propriété ne vaut que 50 % des parts… »
RYTHME À IMITER (épisode holding, plus de 500 000 vues) : une phrase d'explication, puis une phrase TRÈS courte qui tombe.
« Avec une holding, on change le chemin. » « Et là, une règle change tout. » « Le groupe grossit. »
« Mais attention : l'impôt n'est pas supprimé. Il est repoussé. »
→ alterne vraiment longues et courtes ; après chaque chiffre fort, la phrase s'arrête ; une idée par phrase, un exemple concret avec un personnage (« tu »), des chiffres qui claquent, un retournement.

STRUCTURE (6 à 8 scènes) :
1. Accroche choc dès la 1re seconde (situation concrète + chiffre énorme).
2. Le problème / la méthode naïve et son coût chiffré.
3. « Les pros font autrement » : le mécanisme pas à pas, avec un SCHÉMA qui se construit (la scène la plus longue).
4. Résultat chiffré avant / après.
5. « Mais attention » : conditions, risques, limites.
6. Verdict pour / contre.
7. Fin : {fin}

LONGUEUR : la voix entière fait ENTRE 162 ET 174 MOTS (1 min 02 avec les silences). Impératif.

Chaque scène = {{"titre": "...", "phrases": [{{"voix": "...", "ecran": "..."}}, ...], "visuel": {{...}}}}
- titre : 2 à 5 mots, grand titre en haut, UN mot entouré [+mot] (vert, positif) ou [-mot] (rouge, négatif).
- voix : UNE phrase lue, écrite comme on la DIT à l'oral, avec du rythme : phrases courtes, virgules et points pour
  respirer, questions pour relancer (« Et là, qui paie ? »), « … » avant une révélation. Nombres ÉCRITS EN LETTRES
  (« deux cent treize mille euros », « trente et un virgule quatre pour cent »). Sigles : seulement ceux qui s'épellent,
  avec des points (« L.B.O. », « E.T.F. ») ; jamais un mot courant épelé. Pas de parenthèses, pas d'abréviation,
  apostrophes normales (« c'est », « s'effondre »).
  Mots simples à prononcer uniquement : « petits écarts » et pas « micro-écarts », « dépassés » et pas « obsolètes ».
- ecran : EXACTEMENT la même phrase, mots dans le même ordre, mais nombres en chiffres (« 213 000 € », « 31,4 % »)
  et 1 ou 2 mots-clés entourés [+mot] ou [-mot]. Rien d'autre ne change.

EXACTITUDE : la banque centrale américaine s'appelle « la Fed » (la B.C.E. est l'européenne). Chaque chiffre affiché dans
un visuel est dit dans la voix de la même scène, avec le même sens (une perte n'est jamais affichée comme un gain).
Très grands montants à l'écran en mots : « 1 000 milliards $ », « 3,6 milliards $ », jamais douze zéros.

VISUELS (champ "sur" = un mot EXACT de la voix de la scène : l'élément apparaît quand ce mot est prononcé) :
- {{"type":"schema","noeuds":[{{"id":"toi","label":"TOI","sous":"55 ans","icone":"personne","sur":"holding"}},
   {{"id":"h","label":"TA HOLDING","icone":"holding","parent":"toi","montant":"2 000 000 €","couleur_montant":"blanc","sur":"holding"}},
   {{"id":"e1","label":"ENFANT 1","icone":"personne","parent":"h","couleur":"vert","jetons":true,"sur":"enfants"}},
   {{"id":"e2","label":"ENFANT 2","icone":"personne","parent":"h","couleur":"vert","jetons":true,"sur":"enfants"}}],
   "liens":[{{"de":"e1","vers":"e2","couleur":"rouge","label":"−426 000 €","sur":"droits"}}]}}
   (3 à 6 nœuds, 3 niveaux max, labels ≤ 12 caractères ; icones : personne, holding, etat, banque, maison, entreprise,
   fonds, graphique, document, cle, pieces ; couleur : vert, rouge, or ; montant optionnel sous la carte)
- {{"type":"chiffre","valeur":426000,"affiche":"426 000 €","legende":"de droits pour 2 enfants","couleur":"rouge","pilule":"÷ 2,7","pilule_sur":"..."}}
- {{"type":"barres","titre":"Droits à payer","barres":[{{"label":"Don classique","valeur":426000,"affiche":"426 000 €","couleur":"rouge","sur":"..."}},{{"label":"Démembrement","valeur":156000,"affiche":"156 000 €","couleur":"vert","sur":"..."}}]}}  (2 à 4 barres verticales)
- {{"type":"comparaison","barres":[...même format...],"pilule":"÷ 2,7"}}  (barres horizontales)
- {{"type":"attention","points":[{{"texte":"Donation définitive","sur":"..."}},{{"texte":"Statuts à bien rédiger","sur":"..."}}]}}  (≤ 38 caractères par point)
- {{"type":"verdict","pour":["...","..."],"contre":["..."],"pour_sur":"...","contre_sur":"..."}}
- {{"type":"question","a":"Intelligent","b":"Faille fiscale"}}
- {{"type":"suivant","episode":"Le L.B.O.","icone":"banque"}}  (uniquement pour une série)
Au moins 2 scènes en "schema". La 1re scène : visuel "chiffre" ou "schema" qui montre l'accroche tout de suite.
"""


def _prompt(sujet, e):
    deja = ", ".join(e.get("publies", [])[-80:]) or "rien"
    if sujet.get("serie"):
        fin = (f"teaser de l'épisode suivant (« {sujet.get('suivant', 'la suite')} ») avec le visuel \"suivant\" "
               "+ « Abonne-toi pour ne pas le rater ».")
        contexte = f"SÉRIE « {sujet['serie']} », {sujet['label']}."
    else:
        fin = "question binaire qui fait commenter (visuel \"question\")."
        contexte = ("HORS-SÉRIE FINANCE DE MARCHÉ lié à l'actualité : pars du fait d'actualité (date, chiffres réels vérifiés), "
                    "puis explique le mécanisme de marché derrière.")
    return BRIEF.replace("{fin}", fin).replace("{{", "{").replace("}}", "}") + f"""
{contexte}
SUJET : {sujet['sujet']}{(' — ' + sujet['detail']) if sujet.get('detail') else ''}
Déjà publiés (ne répète pas ces sujets) : {deja}

Réponds uniquement en JSON :
{{"titre": "titre court de la vidéo",
  "scenes": [ ... ],
  "legende": "2 ou 3 lignes d'accroche, sans hashtag",
  "hashtags": ["#...", "#...", "#...", "#...", "#..."],
  "commentaire": "commentaire à épingler : hypothèses des chiffres + une question pour faire commenter",
  "sources": ["url", "url"]}}"""


def choisir_sujet(creneau, e):
    """12 h : épisode suivant de la série ; 18 h : finance de marché liée à l'actualité du jour."""
    if creneau == "serie":
        if not e.get("file_serie"):
            prop = gemini.json_(f"""Propose la prochaine SÉRIE de 6 épisodes pour le TikTok « La Finance Expliquée »
(mécanismes financiers expliqués aux 18-30 ans). Sujets déjà faits, à ne pas refaire : {", ".join(e.get("publies", []))}.
Innove : des mécanismes que les jeunes ne connaissent pas mais qui font « wow » (finance d'entreprise, de marché, banque).
Réponds en JSON : {{"serie": "NOM EN MAJUSCULES (2-3 mots)", "episodes": [{{"sujet": "...", "detail": "une phrase"}}, ...6]}}""",
                                temperature=0.8)
            e["file_serie"] = [{"serie": prop["serie"], "sujet": x["sujet"], "detail": x.get("detail", "")}
                               for x in prop["episodes"][:6]]
        s = dict(e["file_serie"][0])
        n = e.get("episode_" + s["serie"], 0) + 1
        s["label"] = f"ÉP.{n:02d} · {s['sujet'][:16].upper()}"
        s["gauche"] = s["serie"][:24]
        s["suivant"] = e["file_serie"][1]["sujet"] if len(e["file_serie"]) > 1 else "une nouvelle série"
        return s
    consigne = f"""Trouve UN sujet de FINANCE DE MARCHÉ pour une vidéo TikTok d'une minute, lié à l'actualité des 3 derniers jours
(Bourse, taux, banque centrale, introduction en Bourse, résultats d'une grande entreprise, pétrole, or, devises, krach ou
record d'un indice…). Le fait d'actualité sert d'accroche, puis on explique le mécanisme de marché derrière (comment un
taux fait baisser la Bourse, ce qu'est une vente à découvert, pourquoi l'or monte quand ça va mal…).
Pas de crypto, pas de conseil d'achat, pas de politique partisane. Déjà publiés : {", ".join(e.get("publies", [])[-60:])}.
Réponds en JSON : {{"sujet": "...", "detail": "le fait d'actualité précis avec sa date et ses chiffres", "theme": "2 mots en majuscules"}}"""
    try:
        prop = gemini.json_(consigne, temperature=0.8, recherche=True)
        prop["actu"] = True
    except gemini.ErreurGemini:
        print("Recherche Google saturée : sujet de marché intemporel.")
        prop = gemini.json_(consigne.replace("lié à l'actualité des 3 derniers jours", "intemporel (pas d'actualité datée)")
                            .replace("Le fait d'actualité sert d'accroche", "Une situation concrète sert d'accroche"),
                            temperature=0.8)
    return {"sujet": prop["sujet"], "detail": prop.get("detail", ""), "serie": None,
            "label": (prop.get("theme") or "MARCHÉS").upper()[:24], "gauche": "FINANCE DE MARCHÉ"}


def _mots(t):
    return len(re.findall(r"[\wÀ-ÿ'’-]+", t or ""))


def nb_mots(s):
    return sum(_mots(ph.get("voix")) for sc in s.get("scenes", []) for ph in sc.get("phrases", []))


def valide(s):
    scenes = s.get("scenes") or []
    if not 5 <= len(scenes) <= 9:
        return f"{len(scenes)} scènes"
    for sc in scenes:
        if not sc.get("phrases") or not all(ph.get("voix") for ph in sc["phrases"]):
            return "scène sans phrase"
    return ""


def _ecran_fidele(ph):
    """Les sous-titres disent exactement ce que dit la voix (nombres mis à part)."""
    from .controle_voix import comparer
    return comparer(ph["voix"], R.sans_marques(ph.get("ecran") or ""))[0] <= 0.08


def _forme(s):
    """Gemini renvoie parfois une liste au lieu de l'objet demandé."""
    if isinstance(s, list):
        if len(s) == 1 and isinstance(s[0], dict) and s[0].get("scenes"):
            return s[0]
        return {"scenes": [x for x in s if isinstance(x, dict)]}
    return s if isinstance(s, dict) else {}


def ecrire(sujet, e):
    C.CLE_2_EN_PREMIER = True   # la 2e clé Gemini d'abord : le quota du Média Français reste aux posts
    prompt = _prompt(sujet, e)
    try:
        s = gemini.json_(prompt, temperature=0.6, recherche=True)
    except gemini.ErreurGemini as ex:
        print(f"Recherche Google saturée ({ex}) : script écrit sans recherche.")
        s = gemini.json_(prompt, temperature=0.6)
    s = _forme(s)
    for _ in range(3):   # réécritures gratuites (Gemini) tant que la longueur n'est pas bonne
        n, err = nb_mots(s), valide(s)
        if MOTS_MIN <= n <= MOTS_MAX and not err:
            break
        neuf = gemini.json_(f"""Ce script de vidéo a un problème : {err or f"{n} mots de voix"}. Réécris-le pour qu'il ait 6 à 8
scènes et que la voix fasse ENTRE 162 ET 174 MOTS au total (ajoute ou retire des phrases courtes, garde le sens,
garde les champs, garde « ecran » identique à « voix » avec les nombres en chiffres). Réponds uniquement avec le JSON complet.
{json.dumps(s, ensure_ascii=False)}""", temperature=0.3)
        neuf = _forme(neuf)
        s = {**s, **neuf} if neuf.get("scenes") else s     # légende et sources gardées si la réécriture les oublie
    if valide(s):
        raise RuntimeError("script invalide : " + valide(s))
    for sc in s["scenes"]:
        for ph in sc["phrases"]:
            ph["voix"] = texte_pour_voix(en_lettres(ph["voix"]))
    phrases = [ph for sc in s["scenes"] for ph in sc["phrases"]]
    faux = [i for i, ph in enumerate(phrases) if not _ecran_fidele(ph)]
    if faux:
        try:
            rep = gemini.json_("""Pour chaque phrase « voix », écris « ecran » : EXACTEMENT les mêmes mots dans le même ordre, sauf
les nombres, écrits en chiffres (« 213 000 € », « 31,4 % », « 3,6 milliards $ »), et 1 mot-clé entouré [+mot] ou [-mot].
Réponds en JSON : {"ecrans": ["...", ...]} dans le même ordre.
""" + json.dumps([phrases[i]["voix"] for i in faux], ensure_ascii=False), temperature=0.1)
            for i, t in zip(faux, rep["ecrans"] if isinstance(rep, dict) else rep):
                phrases[i]["ecran"] = t
        except (gemini.ErreurGemini, KeyError, TypeError) as ex:
            print("Sous-titres non réécrits :", ex)
        for i in faux:
            if not _ecran_fidele(phrases[i]):
                phrases[i]["ecran"] = phrases[i]["voix"]     # toujours juste, nombres en lettres
        print(f"Sous-titres réalignés sur la voix : {len(faux)} phrases")
    print(f"Script : {nb_mots(s)} mots, {len(s['scenes'])} scènes")
    return s


def texte_voix(script):
    return texte_pour_voix(" ".join(ph["voix"].strip() for sc in script["scenes"] for ph in sc["phrases"]))


def en_lettres(t):
    """Filet de sécurité : les chiffres oubliés dans la voix sont écrits en lettres."""
    try:
        from num2words import num2words
    except ImportError:
        return t
    t = t.replace("M€", " millions d'euros").replace("k€", " mille euros").replace("€", " euros").replace("$", " dollars").replace("%", " pour cent")

    def rempl(m):
        brut = m.group(0).replace("\u202f", "").replace(" ", "")
        if "," in brut:
            ent, dec = brut.split(",", 1)
            return f"{num2words(int(ent), lang='fr')} virgule {num2words(int(dec), lang='fr')}"
        return num2words(int(brut), lang="fr")
    t = re.sub(r"\d[\d\u202f ]*(?:,\d+)?", lambda m: rempl(m) + " ", t)
    t = re.sub(r"(millions?|milliards?) euros", r"\1 d'euros", re.sub(r" {2,}", " ", t))
    t = re.sub(r"(millions?|milliards?) dollars", r"\1 de dollars", t)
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
    reserve_serie = 0 if creneau == "serie" else math.ceil(jours * 2 / 7) * 1100   # série : week-end seulement
    return restant - nb_car >= marge + reserve_serie, restant, limite


def voix_id():
    if re.fullmatch(r"[A-Za-z0-9]{20}", VOIX):
        return VOIX
    r = _eleven("/v1/voices")
    r.raise_for_status()
    for v in r.json().get("voices", []):
        if VOIX.lower() in (v.get("name") or "").lower():
            return v["voice_id"]
    raise RuntimeError(f"voix « {VOIX} » absente de My Voices")


def texte_pour_voix(texte):
    """Apostrophes droites et espaces propres : évite que « c’est » soit lu « C… est »."""
    t = texte.replace("’", "'").replace("‘", "'").replace("ʼ", "'")
    t = re.sub(r"\s*'\s*", "'", t)
    t = re.sub(r"\s+([,.…])", r"\1", t)
    return re.sub(r"[ \u00a0\u202f]{2,}", " ", t).strip()


def generer_voix(texte, dossier, vitesse=1.0):
    """Voix de synthèse avec les temps de chaque lettre.
    Un refus (4xx) ne coûte aucun crédit : on retombe alors sur eleven_v3 en français forcé."""
    essais = []
    for modele in (MODELE_TTS, MODELE_SECOURS):
        corps = {"model_id": modele, "voice_settings": dict(REGLAGES[modele])}
        if modele == "eleven_v3":
            corps["language_code"] = "fr"
        else:
            corps["voice_settings"]["speed"] = round(vitesse, 3)
        essais.append(corps)
    derniere = ""
    for corps in essais:
        r = _eleven(f"/v1/text-to-speech/{voix_id()}/with-timestamps", methode="POST", timeout=240,
                    json={"text": texte_pour_voix(texte), **corps})
        if r.ok:
            print(f"Voix générée avec {corps['model_id']}")
            break
        derniere = f"{corps['model_id']} → {r.status_code} : {r.text[:200]}"
        print("ElevenLabs refuse :", derniere)
        if r.status_code >= 500 or r.status_code in (401, 429):
            break
    else:
        raise RuntimeError(f"ElevenLabs : {derniere}")
    if not r.ok:
        raise RuntimeError(f"ElevenLabs : {derniere}")
    d = r.json()
    mp3 = os.path.join(dossier, "voix.mp3")
    with open(mp3, "wb") as f:
        f.write(base64.b64decode(d["audio_base64"]))
    al = d.get("alignment") or d.get("normalized_alignment") or {}
    return mp3, al.get("character_start_times_seconds", []), al.get("character_end_times_seconds", [])


def vitesse_pour(nb, e):
    """Vitesse ElevenLabs (0,9-1,1) pour que nb mots durent ~62,8 s."""
    duree_prevue = nb / e.get("mots_par_s", MOTS_PAR_S)
    return max(0.9, min(1.1, duree_prevue / DUREE_CIBLE))


def ffmpeg():
    return R.ffmpeg()


def vers_wav(mp3, wav, tempo=1.0):
    filtre = ["-af", f"atempo={tempo:.4f}"] if abs(tempo - 1) > 0.001 else []
    subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-i", mp3, *filtre, "-ac", "1", "-ar", "44100", wav], check=True)
    with wave.open(wav) as w:
        return w.getnframes() / w.getframerate()


# --------------------------------------------------------------------------- bruitages
def respirer(wav, script, texte, debuts, fins, cible=DUREE_CIBLE):
    """Ajoute de vrais silences entre les phrases (plus longs entre deux scènes), coupés au creux du son.
    Leur longueur s'adapte pour finir entre 1:01 et 1:05 : on ne presse ni n'étire plus la voix. Retourne (debuts, fins, durée)."""
    with wave.open(wav) as w:
        sr = w.getframerate()
        son = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).copy()
    coupes, pos = [], 0
    for i, sc in enumerate(script["scenes"]):
        for j, ph in enumerate(sc["phrases"]):
            v = ph["voix"].strip()
            d = texte.find(v, pos)
            if d < 0:
                continue
            if d > 0:
                coupes.append((d, 1.7 if j == 0 else 1.0))
            pos = d + len(v)
    if not coupes:
        return debuts, fins, len(son) / sr
    unite = max(0.10, min(0.42, (cible - 0.5 - len(son) / sr) / sum(p for _, p in coupes)))
    morceaux, avant, ajouts = [], 0, []
    for car, poids in coupes:
        a, b = fins[max(0, car - 2)], debuts[min(car, len(debuts) - 1)]     # fin du dernier signe … début du mot suivant
        a, b = max(avant, int((min(a, b) - 0.06) * sr)), int((max(a, b) + 0.02) * sr)
        pas, coupe = int(0.01 * sr), b
        if b - a > 2 * pas:
            blocs = [np.abs(son[k:k + pas].astype(np.float32)).mean() for k in range(a, b - pas, pas)]
            coupe = a + pas * int(np.argmin(blocs)) + pas // 2
        fondu = min(int(0.008 * sr), max(1, coupe - avant))
        m = son[avant:coupe].astype(np.float32)
        m[-fondu:] *= np.linspace(1, 0, fondu)
        silence = int(unite * poids * sr)
        morceaux += [m, np.zeros(silence, dtype=np.float32)]
        ajouts.append((car, silence / sr))
        avant = coupe
    morceaux.append(son[avant:].astype(np.float32))
    tout = np.concatenate(morceaux).astype(np.int16)
    with wave.open(wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(tout.tobytes())
    decale, n, k = 0.0, 0, []
    for c in range(len(debuts)):
        while n < len(ajouts) and ajouts[n][0] <= c:
            decale += ajouts[n][1]
            n += 1
        k.append(decale)
    print(f"Silences ajoutés : {sum(x for _, x in ajouts):.1f} s en {len(ajouts)} pauses")
    return [d + x for d, x in zip(debuts, k)], [f + x for f, x in zip(fins, k)], len(tout) / sr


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



# --------------------------------------------------------------------------- envoi
def _poster(url, **k):
    """Envoi Telegram : une coupure réseau ne fait plus perdre la vidéo (24/12), on réessaie."""
    for essai in range(5):
        try:
            return requests.post(url, **k)
        except requests.ConnectionError:
            if essai == 4:
                raise RuntimeError("Telegram injoignable après 5 essais") from None
            print("Coupure réseau vers Telegram, nouvel essai…")
            time.sleep(10 * (essai + 1))


def envoyer_telegram(video, script, sujet, restant, limite):
    jeton = C.TELEGRAM_TOKEN
    from . import prive
    chat = prive.telegram_chat()
    if not jeton or not chat:
        print("Telegram non configuré : vidéo gardée en artefact.")
        return
    base = f"https://api.telegram.org/bot{jeton}"
    titre = f"🎬 Vidéo finance prête : {script.get('titre', sujet['sujet'])}"
    with open(video, "rb") as f:
        contenu = f.read()
    r = _poster(base + "/sendVideo", data={"chat_id": chat, "caption": titre[:1000], "supports_streaming": True},
                files={"video": ("finance.mp4", contenu, "video/mp4")}, timeout=300)
    if not r.ok:
        print("sendVideo :", r.text[:300])

    def message(**k):
        # La vidéo est déjà partie : un texte qui ne passe pas ne doit plus faire échouer le run
        # (sinon la série n'avance pas et la même vidéo est refaite au run suivant — 23 et 24/12).
        try:
            _poster(base + "/sendMessage", **k)
        except (RuntimeError, requests.RequestException) as err:
            print("Message Telegram non envoyé (vidéo déjà envoyée) :", err)

    legende = script.get("legende", "").strip() + "\n\n" + " ".join(script.get("hashtags", [])[:5])
    message(json={"chat_id": chat, "text": "📋 Légende à coller :\n\n" + legende}, timeout=30)
    message(json={"chat_id": chat, "text": "📌 Commentaire à épingler :\n\n"
                                                + script.get("commentaire", "").strip()}, timeout=30)
    if sujet.get("alerte_voix"):
        message(json={"chat_id": chat, "text": "⚠️ Écoute avant de poster, mots peut-être mal dits :\n"
                                               + "\n".join(sujet["alerte_voix"])}, timeout=30)
    sources = "\n".join(script.get("sources", [])[:4])
    message(json={"chat_id": chat, "disable_web_page_preview": True,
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
    for n in ("voix.mp3", "script.json", "pret.json"):
        try:
            os.remove(os.path.join(ATTENTE, n))
        except OSError:
            pass


def produire(creneau):
    e = charger()
    attente = _voix_en_attente(creneau)
    if attente:
        print("Voix déjà payée lors d'un essai raté : réutilisée (0 crédit).")
        produire_video(creneau, e, attente["sujet"], attente["script"], os.path.join(ATTENTE, "voix.mp3"),
                       attente["debuts"], attente["fins"], attente["sujet"].get("vitesse", 1.0))
        return
    try:        # script déjà écrit (par Claude) : aucun besoin de Gemini
        with open(os.path.join(ATTENTE, "pret.json"), encoding="utf-8") as f:
            pret = json.load(f)
    except (OSError, ValueError):
        pret = {}
    if pret.get("creneau") == creneau:
        sujet, script = pret["sujet"], pret["script"]
        print(f"Sujet : {sujet['sujet']} (script prêt, {nb_mots(script)} mots)")
    else:
        sujet = choisir_sujet(creneau, e)
        print(f"Sujet : {sujet['sujet']} ({sujet.get('label')})")
        script = ecrire(sujet, e)
    texte = texte_voix(script)
    ok, restant, limite = assez_de_credits(len(texte), creneau)
    if not ok:
        print(f"Crédits ElevenLabs insuffisants avec la marge ({restant}/{limite}) : vidéo sautée.")
        from . import prospection as P
        P.dire(P.charger(), f"⏸️ Vidéo finance ({creneau}) sautée : il reste {restant} crédits ElevenLabs sur {limite}, "
                            f"je garde la marge de sécurité.")
        return
    vitesse = 1.0     # débit naturel : la durée se règle avec les silences
    with tempfile.TemporaryDirectory() as dossier:
        mp3, debuts, fins = generer_voix(texte, dossier, vitesse)
        controle = controle_voix.controler(mp3, texte)
        if controle and controle[0] > ABIMES_MAX and assez_de_credits(len(texte), creneau)[0]:
            print("Trop de mots abîmés : seconde prise.")
            autre = os.path.join(dossier, "prise2")
            os.makedirs(autre)
            prise2 = generer_voix(texte, autre, vitesse)
            controle2 = controle_voix.controler(prise2[0], texte)
            if controle2 and controle2[0] < controle[0]:
                (mp3, debuts, fins), controle = prise2, controle2
        if controle and controle[0] > ABIMES_MAX:
            sujet["alerte_voix"] = [f"« {a or '…'} » → « {b or 'rien'} »" for a, b in controle[1][:6]]
        sujet["vitesse"] = vitesse
        _mettre_de_cote(creneau, sujet, script, mp3, debuts, fins)
        produire_video(creneau, e, sujet, script, mp3, debuts, fins, vitesse)


def produire_video(creneau, e, sujet, script, mp3, debuts, fins, vitesse=1.0):
    for sc in script["scenes"]:   # même texte que celui envoyé à la voix, pour caler les sous-titres
        for ph in sc["phrases"]:
            ph["voix"] = texte_pour_voix(ph["voix"])
    texte = texte_voix(script)
    with tempfile.TemporaryDirectory() as dossier:
        wav = os.path.join(dossier, "voix.wav")
        brute = vers_wav(mp3, wav)
        # recalibrage du débit de la voix pour les prochaines vidéos
        if brute > 20:
            mesure = nb_mots(script) / brute * vitesse
            e["mots_par_s"] = round(0.5 * e.get("mots_par_s", MOTS_PAR_S) + 0.5 * mesure, 3)
        tempo = 1.0
        if brute > DUREE_MAX - 3:
            tempo = min(1.08, brute / (DUREE_MAX - 3.4))     # garde au moins 3 s de silences
        # les débuts et fins ci-dessous sont déjà à la bonne échelle : « caler » reçoit donc un tempo de 1
        vers_wav(mp3, wav, tempo)
        debuts, fins, duree_voix = respirer(wav, script, texte, [x / tempo for x in debuts], [x / tempo for x in fins])
        duree = min(max(DUREE_MIN, duree_voix + 0.5), max(DUREE_MAX, duree_voix + 0.3))
        R.caler(script, texte, debuts, fins)
        video = os.path.join(dossier, "image.mp4")
        sons = R.rendre(script, sujet.get("gauche") or (sujet.get("serie") or "LA FINANCE EXPLIQUÉE")[:24],
                        sujet.get("label", ""), duree, video)
        with wave.open(wav) as w:
            voixs = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        mix = np.zeros(int(duree * 44100), dtype=np.float32)
        mix[:min(len(mix), len(voixs))] += voixs[:len(mix)]
        mix += bruitages(sons, duree)[:len(mix)] * 0.55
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
    print(f"Vidéo : {duree:.1f} s (voix {duree_voix:.1f} s) · {nb_mots(script)} mots · vitesse {vitesse:.3f} · tempo {tempo:.3f}")
    for sc in script["scenes"]:   # champs de travail retirés avant la sauvegarde
        for ph in sc["phrases"]:
            ph.pop("_vm", None)
            ph.pop("_ecran", None)
    restant, limite, _ = credits()
    envoyer_telegram(sortie, script, sujet, restant, limite)
    e.setdefault("publies", []).append(script.get("titre", sujet["sujet"]))
    if creneau == "serie" and e.get("file_serie"):
        fait = e["file_serie"].pop(0)
        e["episode_" + fait["serie"]] = e.get("episode_" + fait["serie"], 0) + 1
    with open(os.path.join(RACINE, "finance_derniere.json"), "w", encoding="utf-8") as f:
        json.dump({"sujet": sujet, "script": script}, f, ensure_ascii=False, indent=1)
    sauver(e)
    _vider_attente()
