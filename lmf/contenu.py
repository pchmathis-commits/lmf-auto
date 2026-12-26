"""Rédaction des carrousels et des actus, avec garde-fous."""
import json
import os
import re
import xml.etree.ElementTree as ET
from urllib.parse import quote

import requests

from . import config as C
from . import gemini

STYLE = """Tu écris pour Le Média Français, un compte Instagram de 210 000 abonnés (plus de 70 % de 18-34 ans)
qui raconte l'histoire et le patrimoine de la France en carrousels.

LA FORMULE QUI MARCHE (tirée des posts du compte à 500 000 vues et plus) :
- Partir de quelque chose que le lecteur connaît ou utilise : un objet, un geste, un mot, une habitude,
  une chose célèbre dans le monde. Lui révéler l'origine française cachée ou l'histoire derrière.
- Couverture : ne JAMAIS nommer le sujet (« ce Français », « cet homme », « cet objet »…). La réponse arrive dans
  les slides, jamais sur la couverture.
- LA COUVERTURE DOIT CONTENIR UN LIEN INATTENDU OU UN CHOC : une GUERRE, une ARMÉE, NAPOLÉON ou un grand personnage,
  un MONTANT ou un CHIFFRE précis, un SECRET, un RECORD, un INTERDIT, un CONFLIT. Ce sont nos meilleurs posts :
  « Cet objet dans ta cuisine existe grâce aux armées de Napoléon » (68K vues), « Le crayon de ton enfance a été
  inventé à cause d'une guerre » (42K). Le « tu » seul ne suffit pas : c'est le lien inattendu qui fait cliquer.
- FORMULES USÉES, INTERDITES (elles font des flops, 5 000 à 15 000 vues) : « … que le monde entier utilise »,
  « … que tu utilises tous les jours », « … que tu utilises encore », « tu l'utilises sans le savoir »,
  « ce mot / ce symbole / cette unité que… », « Ce Français a inventé le … le plus populaire ».
- Exemples de couvertures qui ont cartonné (pour le TON uniquement, ne reprends jamais ces sujets) :
  « Ce Français a inventé l'objet le plus vendu de l'histoire » ; « Pourquoi dit-on que le roi d'Espagne est français ? » ;
  « Le pire embouteillage de France a donné naissance à une invention militaire » ; « Ce geste que les serveurs font sans vous
  le dire… c'est une loi » ; « Le président est co-prince d'Andorre ».
- CE QUI FAIT LE PLUS S'ABONNER (abonnés gagnés par post) : la langue française (« Ces mots français qui n'existent
  dans aucune autre langue », « Quand un avion est en détresse, le pilote crie… en français », « Pourquoi dit-on allô ? »)
  et un héros français méconnu montré en portrait, avec une couverture du type
  « Grâce à lui, … », « L'homme dont le nom est devenu… », « Ce Français a inventé… ». Quand le sujet est une personne,
  la couverture parle de lui sans le nommer et son image est son portrait.
- PUBLIC : surtout des hommes (75 %), plus de 70 % de 18 à 34 ans. Ce qui les accroche : marques et objets célèbres, automobile, sport,
  géopolitique, armée, records, rivalité France / grandes puissances.
- LE NOM DU SUJET EST OBLIGATOIRE DANS LE POST : seule la couverture garde le mystère. La personne, le lieu ou l'objet
  est nommé clairement dès la slide 2 ou 3 (en rouge). Quand le sujet est une femme, elle est nommée et mise en avant
  (jamais « une personne », « un scientifique » pour la désigner).
- L'IMAGE DE COUVERTURE NE DOIT PAS DÉVOILER LA RÉPONSE : si la réponse est un monument, un tableau, un objet ou une
  marque célèbre et reconnaissable, la couverture montre autre chose (le Français méconnu, un tableau d'époque, un détail).
- À ÉVITER (ça a fait des flops) : les sujets lointains et explicatifs (« comment X est devenu… », « pourquoi la France
  envoie des fusées… »), les couvertures qui donnent déjà la réponse, le ton scolaire, les sujets juridiques ou
  institutionnels abstraits (droit de grâce : flop).
- ACCROCHES QUI MARCHENT (nos meilleurs posts) : un SECRET (« le fonds secret de l'État… »), un MONTANT ou un
  CHIFFRE CHOC dès les premiers mots (« 6 millions d'euros pour… », « 15 654 milliards… »), un PROJET GÉANT ou MILITAIRE,
  un RAPPORT DE FORCE chiffré avec un verbe d'action : un PETIT chiffre français face à un chiffre ÉNORME (notre record :
  « En 1982, 800 légionnaires français font face à 80 000 soldats » : 287K vues, +908 abonnés ; « En 1978, 405
  parachutistes français sautent au milieu de 3 000 rebelles » : 143K ; « En 1991, 10 000 soldats français écrasent
  2 divisions en 48 h » : 159K), ou un EXPLOIT IMPOSSIBLE (« 8 commandos renversent un empereur sans tirer une seule
  balle » : 81K). La couverture contient toujours un chiffre ET une action ou une tension, jamais un titre descriptif.
- FORMAT QUI CONVERTIT LE PLUS (record : +400 abonnés en un jour, les légionnaires face à l'armée israélienne) :
  le DUEL, une unité, une arme ou un exploit français comparé à une force étrangère célèbre, avec des faits et des
  chiffres précis des deux côtés, sans parti pris politique ; et Kolwezi (+156) : un rapport de force chiffré.
  Toujours vrai et vérifiable : le chiffre ou le secret est expliqué dans le post.
- RÈGLE D'OR : LE POST DONNE TOUJOURS LA RÉPONSE. Le lecteur doit repartir en sachant exactement QUOI, QUI, OÙ :
  le nom de la commune, de la personne, de l'objet, la condition exacte, le mot exact, le chiffre exact.
  INTERDIT dans les slides et les actus : « une commune bretonne », « certaines conditions », « une langue »,
  « un mystérieux… » sans dire lequel. Si on ne connaît pas l'info précise, on ne fait pas le post.
Style : phrases courtes, percutantes, faciles à lire sur téléphone, en français impeccable.
Jamais de vulgarité, jamais de parti pris politique, jamais d'emoji dans les slides."""

USEE = re.compile(r"(monde entier utilise|tu utilises|que tu (utilises|envoies|portes|manges|bois|dis)|"
                  r"utilises? (tous les jours|encore|sans le savoir)|quotidiennement|le plus populaire au monde)", re.I)
VAGUE = re.compile(r"\b(une|un|cette|ce|certaines?|certains) (commune|village|ville|r[ée]gion|langue|conditions?|"
                   r"personne|homme|femme|entreprise|lieu|d[ée]partement|mot|objet)\b(?! (de|du|d'|des|nomm|appel))", re.I)

# Familles en rotation (poids = fréquence relative quand le programme choisit lui-même un sujet).
# Les poids vivent dans data/poids_familles.json : Claude les ajuste chaque samedi d'après les stats de la
# semaine (vues + abonnés gagnés). Ce qui marche monte, ce qui marche peu descend ou disparaît (poids 0).
# Liste de secours si le fichier est absent ou illisible :
_FAMILLES_SECOURS = [
    ("L'État français comme tu ne le connais pas : président, institutions, lois, territoires", 5),
    ("La France dans la culture pop : films, anime, jeux vidéo, séries", 4),
    ("Armée, défense et souveraineté", 4),
    ("La France face au monde", 3),
]


def _charger_familles():
    try:
        with open(os.path.join(os.path.dirname(__file__), "..", "data", "poids_familles.json"), encoding="utf-8") as f:
            lignes = json.load(f)["familles"]
        familles = [(l["famille"], int(l["poids"])) for l in lignes if int(l.get("poids", 0)) > 0]
        if familles:
            return familles
    except Exception as e:
        print(f"poids_familles.json illisible ({e}) : liste de secours.")
    return _FAMILLES_SECOURS


FAMILLES = _charger_familles()

THEMES_TON_MOIS = ["personnage historique français", "château français", "ville française", "plat régional français",
                   "roi ou reine de France", "invention française", "monument français", "région française",
                   "écrivain français", "village français", "fromage français", "île française"]


def tendances():
    """Ce qui marche en ce moment : recherches Google en France aujourd'hui + posts des concurrents qui ont
    surperformé dans la dernière veille. Sert à choisir des sujets dans l'air du temps."""
    import glob
    import xml.etree.ElementTree as ET
    import requests as rq
    lignes = []
    try:
        r = rq.get("https://trends.google.com/trending/rss?geo=FR", timeout=20,
                   headers={"User-Agent": "Mozilla/5.0"})
        titres = [i.findtext("title") for i in ET.fromstring(r.content).iter("item")][:20]
        if titres:
            lignes.append("Recherches Google les plus fortes en France aujourd'hui : " + ", ".join(t for t in titres if t))
    except Exception as e:
        print(f"Google Trends indisponible : {e}")
    try:
        fichiers = sorted(glob.glob(os.path.join(os.path.dirname(__file__), "..", "data", "veille", "*.json")))
        if fichiers:
            with open(fichiers[-1], encoding="utf-8") as f:
                posts = json.load(f).get("concurrents", [])
            top = sorted(posts, key=lambda p: p.get("x_mediane", 0), reverse=True)[:8]
            if top:
                # sans les noms des comptes : on ne retient que le THÈME, et ces sujets précis sont interdits
                lignes.append("Sujets qui ont très bien marché chez d'autres comptes cette semaine. Ils sont INTERDITS "
                              "pour nous (ni le même sujet, ni la même anecdote, ni la même accroche) : inspire-toi "
                              "seulement du THÈME général qui intéresse le public.\n" + "\n".join(
                                  f"- {p['legende'][:150]}" for p in top))
    except Exception as e:
        print(f"Veille illisible : {e}")
    return "\n".join(lignes)


def proposer_sujet_tendance(titres_existants):
    """Sujet de carrousel inspiré des tendances du moment, traité à la manière du Média Français."""
    tend = tendances()
    if not tend:
        return None
    deja = "\n".join(f"- {t}" for t in titres_existants[-150:])
    prompt = f"""{STYLE}

{tend}

Propose UN sujet de carrousel du Média Français qui surfe sur une de ces tendances ou s'en inspire
(un angle histoire, patrimoine, armée, souveraineté, marque ou record français lié à ce dont les gens parlent),
pour un public d'hommes de 18-34 ans. JAMAIS le même sujet ni la même anecdote qu'un autre compte : notre propre sujet, surprenant et vérifiable.
Ne cite jamais d'autre compte Instagram ou média, ni dans les slides ni dans la légende.
Sujets interdits : {", ".join(C.SUJETS_INTERDITS)} ; pas de politique, pas de drame récent exploité.
Différent de ces sujets déjà traités :
{deja}

Utilise la recherche Google pour rassembler 8 à 12 faits précis et vérifiés, avec leurs sources (URL).
Réponds uniquement en JSON :
{{"famille": "Tendance", "sujet": "...", "couverture": "...", "faits": "- fait 1\\n- fait 2 ...", "sources": "url1 ; url2"}}"""
    try:
        sujet = gemini.json_(prompt, temperature=0.8, recherche=True)
    except gemini.ErreurGemini:
        return None
    # garde-fou anti-copie : si le sujet ressemble trop à un post concurrent de la semaine, on l'écarte
    mots_sujet = _mots(sujet.get("sujet", "") + " " + sujet.get("couverture", ""))
    for ligne in tend.splitlines():
        if ligne.startswith("- ") and mots_sujet:
            commun = mots_sujet & _mots(ligne)
            if len(commun) >= 2 and len(commun) / len(mots_sujet) >= 0.25:
                print(f"Sujet écarté (trop proche d'un post concurrent) : {sujet.get('sujet')}")
                return None
    return sujet


def famille_du_jour(n):
    """Choisit une famille selon une rotation pondérée (n = numéro du créneau)."""
    # répartit chaque famille régulièrement dans la roue (pas deux fois la même d'affilée)
    places = sorted(((k + 0.5) / poids, i) for i, (f, poids) in enumerate(FAMILLES) for k in range(poids))
    roue = [FAMILLES[i][0] for _, i in places]
    return roue[n % len(roue)]


# ---------------------------------------------------------------------------
# Carrousels
# ---------------------------------------------------------------------------
ANGLES = [      # accroche conseillée, à tour de rôle pour ne pas s'user (Mathis, 26/12)
    "UN SECRET : ce que presque personne ne sait, gardé, caché ou interdit",
    "UN DESTIN : quelqu'un que tout condamnait et qui a fait l'impossible",
    "UNE FORTUNE OU UN HÉRITAGE : une somme, un legs, une condition étonnante",
    "LIBRE : un chiffre, un duel ou un lien inattendu. N'écris pas le mot « secret »",
]


def angle_du_jour(n):
    return ANGLES[n % len(ANGLES)]


def rediger_carrousel(fiche):
    n = C.SLIDES_PAR_CARROUSEL - 2
    angle = (f"ANGLE DE COUVERTURE CONSEILLÉ : {fiche['angle']}. Seulement si les faits le permettent vraiment ; "
             "sinon prends l'angle le plus fort. Ne force jamais, n'invente rien.\n") if fiche.get("angle") else ""
    prompt = f"""{STYLE}

Rédige un carrousel de {C.SLIDES_PAR_CARROUSEL} slides sur ce sujet.

SUJET : {fiche.get('sujet')}
COUVERTURE SUGGÉRÉE : {fiche.get('couverture', '')}
{angle}FAITS VÉRIFIÉS (tu ne dois utiliser QUE ces faits, aucun autre chiffre, nom ou date) :
{fiche.get('faits')}

Règles :
- Couverture : 6 à 12 mots MAXIMUM (4 lignes à l'écran au plus), une seule idée choc qui garde la réponse secrète.
  Exemples de longueur : « Ce Français a inventé l'objet le plus vendu de l'histoire » ; « Ce geste des serveurs… c'est une loi ».
- Puis exactement {n} slides de texte : une idée par slide, {C.MOTS_MAX_PAR_SLIDE} mots maximum, qui se suivent comme une histoire.
- La dernière slide de texte conclut avec une chute marquante.
- Pour chaque slide, 1 ou 2 mots importants à mettre en rouge (copiés exactement depuis le texte).
- Pour chaque slide, une requête d'image : si la slide montre une personne, un lieu, un monument, un objet ou une
  œuvre PRÉCIS, mets EXACTEMENT le titre de son article Wikipédia en français (ex. « Pierre Charles L'Enfant »,
  « Pont du Gard », « Château de Chambord », « Mobylette ») : le robot prendra son image officielle. Sinon, une
  requête Wikimedia Commons concrète (en anglais si c'est plus courant), sans mots abstraits. Chaque slide a une requête DIFFÉRENTE
  (jamais deux fois la même), pour que chaque slide ait sa propre photo.
- Images : jamais d'animal, d'objet générique ou de photo d'illustration « stock ». Toujours le vrai lieu, la vraie
  personne, le vrai objet ou un document d'époque.
- Si le sujet tourne autour d'une personne précise : l'image de la COUVERTURE est son portrait (« Prénom Nom portrait »)
  et "portrait" vaut true. Sinon "portrait" vaut false.
- Une question finale courte pour faire réagir en commentaire (ex. « Et toi, tu le savais ? »).
- Une légende Instagram de 2 à 4 phrases qui donne envie de lire, puis « Envoie ce post à quelqu'un qui… ».
- 5 hashtags pertinents.

Réponds uniquement en JSON :
{{"nom_sujet": "le nom exact de la personne, du lieu ou de l'objet dont parle le post",
  "couverture": {{"texte": "...", "rouges": ["..."], "image": "...", "portrait": false}},
  "slides": [{{"texte": "...", "rouges": ["..."], "image": "..."}}],
  "question_finale": {{"texte": "...", "rouges": ["..."]}},
  "legende": "...", "hashtags": "#... #..."}}"""
    contenu = gemini.json_(prompt, temperature=0.7)
    contenu["slides"] = contenu.get("slides", [])[:n]
    if len(contenu["slides"]) < n:
        raise ValueError(f"Gemini a rendu {len(contenu['slides'])} slides au lieu de {n}")
    return contenu


def _normal(t):
    import unicodedata
    t = unicodedata.normalize("NFD", (t or "").lower())
    return "".join(ch for ch in t if unicodedata.category(ch) != "Mn")


REPONSE_DONNEE = re.compile(r"(c['’]est (la|le|l['’]|les|un|une) )|(\bc['’]est\b.*$)", re.I)


def controler_carrousel(c):
    """Garde-fous : la couverture ne donne pas la réponse ; le nom du sujet apparaît bien dans les slides."""
    nom = (c.get("nom_sujet") or "").strip()
    couv = c["couverture"]["texte"]
    mots_nom = [m for m in re.findall(r"[\wÀ-ÿ'-]{4,}", nom)]
    revele = bool(re.search(r"c['’]est (la france|lui|elle|la|le|l['’])", couv, re.I)) or any(
        _normal(m) in _normal(couv) for m in mots_nom if m[:1].isupper())
    usee = bool(USEE.search(couv))
    if revele or usee:
        try:
            nouveau = gemini.texte(
                "Réécris cette accroche de couverture Instagram en 12 mots maximum pour qu'elle garde le MYSTÈRE : "
                f"ne cite pas « {nom} », ne donne pas la réponse, finis par un suspense (« … »). "
                "Elle doit contenir un lien inattendu tiré du sujet (une guerre, une armée, Napoléon ou un grand "
                "personnage, un montant, un secret, un record), et JAMAIS « que le monde entier utilise », "
                "« que tu utilises », « tous les jours », « quotidiennement ». "
                "Réponds uniquement avec la phrase.\nAccroche : " + couv, temperature=0.5).strip().strip('"«» ')
            if 3 <= len(nouveau.split()) <= 14 and not USEE.search(nouveau) and not any(_normal(m) in _normal(nouveau) for m in mots_nom if m[:1].isupper()):
                c["couverture"]["texte"] = nouveau
                c["couverture"]["rouges"] = [w for w in c["couverture"].get("rouges", []) if _normal(w) in _normal(nouveau)]
        except Exception:
            pass
    # Règle d'or : pas de formulation vague (« une commune », « certaines conditions »…) sans la réponse
    vagues = [i for i, sl in enumerate(c["slides"]) if VAGUE.search(sl.get("texte", ""))]
    if vagues:
        try:
            r = gemini.json_(f"""Voici les slides d'un carrousel Instagram (JSON) :
{json.dumps(c["slides"], ensure_ascii=False)}
Les slides {vagues} restent vagues (« une commune », « certaines conditions », « une langue »…) au lieu de donner
l'information. Réécris UNIQUEMENT ces slides pour qu'elles donnent le nom, le lieu, la condition ou le mot exact
(16 mots maximum, mots rouges copiés du texte). Garde les autres telles quelles.
Réponds en JSON : {{"slides": [...]}} (toutes les slides, dans l'ordre).""", temperature=0.3)
            if len(r.get("slides", [])) == len(c["slides"]):
                c["slides"] = r["slides"]
        except Exception:
            pass
    if nom and mots_nom:
        cle = max(mots_nom, key=len)
        if not any(_normal(cle) in _normal(sl["texte"]) for sl in c["slides"]):
            i = 1 if len(c["slides"]) > 1 else 0
            t = c["slides"][i]["texte"]
            c["slides"][i]["texte"] = f"{nom} : " + (t[:1].lower() + t[1:] if t[:2].istitle() else t)
            c["slides"][i]["rouges"] = list(c["slides"][i].get("rouges", [])) + [nom]
    return c


def verifier(textes, contexte):
    """Garde-fou : vérification de chaque affirmation par recherche Google.

    Renvoie (ok: bool, rapport: str). Au moindre doute, ok = False.
    """
    if not C.VERIFICATION_AUTO:
        return True, "Vérification automatique désactivée : relis le post avant l'heure de publication."
    lignes = "\n".join(f"{i + 1}. {t}" for i, t in enumerate(textes))
    prompt = f"""Tu es vérificateur de faits pour un média d'histoire. Contexte : {contexte}

Vérifie CHAQUE affirmation ci-dessous avec une recherche Google (dates, chiffres, noms, lieux, liens de cause).
{lignes}

Pour chaque ligne, réponds exactement : numéro | OK ou DOUTE ou FAUX | justification courte.
- OK seulement si des sources fiables confirment clairement.
- DOUTE si c'est discuté, approximatif, ou une anecdote non sourcée présentée comme un fait.
- FAUX si c'est contredit.
Termine par une dernière ligne : VERDICT: OK (tout est OK) ou VERDICT: A_VERIFIER."""
    try:
        rapport = gemini.texte(prompt, recherche=True, temperature=0.1)
    except gemini.ErreurGemini as e:
        return False, f"Vérification impossible : {e}"
    problemes = [l for l in rapport.splitlines() if re.search(r"\|\s*(DOUTE|FAUX)\s*\|", l)]
    ok = "VERDICT: OK" in rapport.upper().replace(" :", ":") and not problemes
    resume = "Tout est confirmé." if ok else ("\n".join(problemes) or rapport[-500:])
    return ok, resume


# --- Anti-doublon de sujet et marques prospectées -------------------------------------------------
_MOTS_COMMUNS = {"france", "français", "française", "françaises", "paris", "histoire", "monde", "guerre", "grande",
                 "petit", "petite", "comment", "pourquoi", "cette", "celui", "celle", "leurs", "avant", "après",
                 "depuis", "pendant", "jamais", "toujours", "secret", "secrète", "incroyable", "vraie", "vraiment"}


def _mots_cles(texte):
    mots = re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ'-]+", texte or "")
    return {m.lower().strip("'-") for m in mots if len(m) >= 5 and m.lower() not in _MOTS_COMMUNS}


def trop_proche(sujet, titres, n=120):
    """Vrai si le sujet reprend au moins 2 mots-clés d'un sujet récent (ex. « Palais Farnèse » 3 fois en 4 jours)."""
    cle = _mots_cles(sujet)
    for t in (titres or [])[-n:]:
        if len(cle & _mots_cles(t)) >= 2:
            return t
    return None


def marques_prospectees():
    """Organisations contactées ou à contacter en prospection : jamais de post gratuit sur elles."""
    noms = []
    base = os.path.join(os.path.dirname(__file__), "..", "data")
    for fichier, cle in (("prospection.json", "contacts"), ("prospects_claude.json", "prospects")):
        try:
            with open(os.path.join(base, fichier), encoding="utf-8") as f:
                noms += [x.get("organisation", "") for x in json.load(f).get(cle, [])]
        except (OSError, ValueError, AttributeError):
            pass
    vus, propres = set(), []
    for n in noms:
        n = re.sub(r"\s*\(.*?\)", "", n or "").strip()
        if len(n) >= 3 and n.lower() not in vus:
            vus.add(n.lower())
            propres.append(n)
    return propres


def cite_une_marque_prospectee(texte):
    t = (texte or "").lower()
    for n in marques_prospectees():
        mots = [m for m in re.findall(r"[a-zà-öø-ÿ0-9]+", n.lower()) if len(m) >= 4
                and m not in {"office", "tourisme", "ville", "groupe", "maison", "atelier", "région", "département",
                              "château", "france", "paris", "communauté", "mairie"}]
        if mots and all(re.search(r"\b" + re.escape(m) + r"\b", t) for m in mots):
            return n
    return None


def proposer_sujet(titres_existants, famille=None):
    """Quand la banque de sujets est vide : propose un nouveau sujet sourcé."""
    deja = "\n".join(f"- {t}" for t in titres_existants[-150:])
    famille = famille or famille_du_jour(len(titres_existants))
    prompt = f"""{STYLE}

Propose UN nouveau sujet de carrousel dans cette famille : {famille}.
Il doit être surprenant, vérifiable, sans polémique, et différent de ces sujets déjà traités :
{deja}

Sujets interdits : {", ".join(C.SUJETS_INTERDITS)}.
N'écris JAMAIS sur une de ces marques ou organisations (ce sont des clients potentiels : aucun post gratuit sur elles) :
{", ".join(marques_prospectees()[:250]) or "(aucune)"}.
Utilise la recherche Google pour rassembler 8 à 12 faits précis et vérifiés, avec leurs sources (URL).

Réponds uniquement en JSON :
{{"famille": "...", "sujet": "...", "couverture": "...", "faits": "- fait 1\\n- fait 2 ...", "sources": "url1 ; url2"}}"""
    try:
        return gemini.json_(prompt, temperature=0.9, recherche=True)
    except gemini.ErreurGemini:
        # quota de recherche Google épuisé : on demande des faits très établis, sans recherche
        return gemini.json_(prompt.replace("Utilise la recherche Google pour rassembler",
                                           "Sans recherche, rassemble uniquement des faits très connus et certains :"),
                            temperature=0.6)


# Série hebdomadaire « Ton département = … » : un épisode = une région (8 départements max), un thème.
THEMES_REGION = ["sa spécialité culinaire culte", "son personnage célèbre", "son monument incontournable",
                 "son record ou sa bizarrerie", "son mot ou son expression typique", "sa marque ou son produit célèbre"]
REGIONS = ("Hauts-de-France, Normandie, Bretagne, Île-de-France, Grand Est, Pays de la Loire, Centre-Val de Loire, "
           "Bourgogne-Franche-Comté, Nouvelle-Aquitaine, Auvergne-Rhône-Alpes, Occitanie, Provence-Alpes-Côte d'Azur, "
           "Corse, Outre-mer")


def rediger_departement(episode):
    """Série hebdomadaire « Ta région = … » : toute la France dans un seul carrousel (chacun y trouve son coin)."""
    theme = THEMES_REGION[episode % len(THEMES_REGION)]
    prompt = f"""{STYLE}

Écris l'épisode {episode + 1} de la série « TA RÉGION = … » : pour chaque région de France, {theme}.
Régions, dans cet ordre : {REGIONS}.
Un élément réel, connu et vérifiable par région, nommé précisément.

- Couverture (10 mots max) : donne envie de chercher sa région, sans donner de réponse. Ex. de ton : « Chaque région
  a {theme}… tu connais la tienne ? »
- Puis exactement 8 slides : 7 slides de 2 régions chacune, au format « BRETAGNE : X. NORMANDIE : Y. » (16 mots max),
  les mots rouges = les deux réponses ; et une 8e slide de conclusion qui pose une question (« Laquelle manque ? »).
- Image de chaque slide : une requête Wikimedia Commons du premier élément de la slide.
- Question finale : « Et dans ta région, on dit quoi ? » ou adaptée au thème.
- Légende : 2 phrases, puis « Identifie quelqu'un de ta région 👇 », puis « Épisode {episode + 1} : abonne-toi pour la suite. »

Réponds uniquement en JSON :
{{"nom_sujet": "", "couverture": {{"texte": "...", "rouges": ["..."], "image": "map of France regions", "portrait": false}},
  "slides": [{{"texte": "...", "rouges": ["..."], "image": "..."}}],
  "question_finale": {{"texte": "...", "rouges": ["..."]}},
  "legende": "...", "hashtags": "#... #..."}}"""
    contenu = gemini.json_(prompt, temperature=0.6)
    contenu["slides"] = contenu.get("slides", [])[:8]
    if len(contenu["slides"]) < 6:
        raise ValueError("Épisode « Ta région » incomplet")
    contenu["sujet"] = f"Ton département – Ta région = {theme} (épisode {episode + 1})"
    return contenu


def rediger_ton_mois(titres_existants):
    """Format « Ton mois de naissance = ton … » : 12 réponses, 2 par slide."""
    deja = "\n".join(f"- {t}" for t in titres_existants[-150:])
    prompt = f"""{STYLE}

Crée un carrousel « TON MOIS DE NAISSANCE = TON … » (format jeu, fait pour être partagé entre amis).
Choisis UN thème parmi : {", ".join(THEMES_TON_MOIS)}, qui ne figure pas déjà ici :
{deja}

Pour chacun des 12 mois, associe un élément réel et connu de ce thème (un nom précis, pas d'invention).
Regroupe-les par 2 : 6 slides (janvier-février, mars-avril, etc.), au format « JANVIER : X. FÉVRIER : Y. »
Couverture : « TON MOIS = TON … » (5 mots maximum). Pour chaque slide, le mot rouge = les deux réponses.
Image de chaque slide : une requête Wikimedia Commons pour le PREMIER élément de la slide.
Légende : 2 phrases, puis « Identifie quelqu'un et dis-nous ce que tu as eu 👇 ».

Réponds uniquement en JSON :
{{"theme": "...", "couverture": {{"texte": "...", "rouges": ["..."], "image": "..."}},
  "slides": [{{"texte": "...", "rouges": ["..."], "image": "..."}}],
  "question_finale": {{"texte": "Et toi, tu as eu quoi ?", "rouges": ["quoi"]}},
  "legende": "...", "hashtags": "#... #..."}}"""
    contenu = gemini.json_(prompt, temperature=0.9)
    contenu["slides"] = contenu.get("slides", [])[:6]
    if len(contenu["slides"]) < 6:
        raise ValueError("Format Ton mois incomplet")
    return contenu


# ---------------------------------------------------------------------------
# Images
# ---------------------------------------------------------------------------
def choisir_images(requetes, candidats_par_slide, sujet, strict=False):
    """Demande à Gemini de choisir, pour chaque slide, l'image la plus pertinente."""
    blocs = []
    for i, (req, cands) in enumerate(zip(requetes, candidats_par_slide)):
        options = "\n".join(f"   {j}: {c['titre']} — {c['description'][:120]}" for j, c in enumerate(cands)) or "   (aucune)"
        blocs.append(f"Slide {i} (recherche « {req} ») :\n{options}")
    prompt = f"""Sujet du carrousel : {sujet}
Pour chaque slide, choisis l'image qui illustre le mieux le texte (personnage, lieu ou objet exact).
Réponds -1 si aucune ne convient (image hors sujet, animal, photo d'illustration générique, anachronique, logo, document illisible). Dans le doute, -1.
{"STRICT : l'image doit montrer EXACTEMENT le lieu, l'objet ou la personne de l'information (pas une vue générale de la ville ou du pays, pas un tableau ancien d'un lieu voisin). Sinon -1." if strict else ""}
{chr(10).join(blocs)}

Réponds uniquement en JSON : {{"choix": [index_slide0, index_slide1, ...]}}"""
    try:
        choix = gemini.json_(prompt, temperature=0.1, modele=C.GEMINI_MODELE_LEGER).get("choix", [])
    except Exception:
        choix = []
    resultat = []
    for i, cands in enumerate(candidats_par_slide):
        j = choix[i] if i < len(choix) and isinstance(choix[i], int) else (-1 if strict else (0 if cands else -1))
        resultat.append(cands[j] if 0 <= j < len(cands) else None)
    return resultat


# ---------------------------------------------------------------------------
# Actualité locale
# ---------------------------------------------------------------------------
def _mots(t):
    return {m for m in re.findall(r"[a-zà-ÿ]{5,}", (t or "").lower())}


DEJA_PUBLIES = []   # titres des actus déjà publiées (remplis par actualites), pour éviter les doublons de sujet


def actualites(liens_deja_utilises):
    """Articles du jour, sans ceux déjà utilisés — ni le même lien, ni la même histoire reprise par un autre média."""
    vus, titres_vus = set(), []
    DEJA_PUBLIES.clear()
    for x in liens_deja_utilises:
        lien, _, titre = str(x).partition(" | ")
        vus.add(lien.strip())
        if titre:
            titres_vus.append(_mots(titre))
            DEJA_PUBLIES.append(titre.strip())
    articles = []
    for q in C.REQUETES_ACTU:
        url = f"https://news.google.com/rss/search?q={quote(q + ' when:1d')}&hl=fr&gl=FR&ceid=FR:fr"
        try:
            racine = ET.fromstring(requests.get(url, timeout=60).content)
        except Exception:
            continue
        for item in racine.iter("item"):
            lien = item.findtext("link", "")
            titre = item.findtext("title", "")
            if lien in vus or re.search(C.ACTU_INTERDITE, titre, re.I):
                continue
            m = _mots(titre)
            if any(len(m & t) >= 3 or (m and len(m & t) / len(m) >= 0.4) for t in titres_vus):
                continue  # même histoire déjà traitée
            src = item.findtext("source", "")
            if re.search(r"sortir ?[àa] ?paris|sortiraparis", src, re.I):
                continue   # surtout des articles intemporels (« le saviez-vous »), pas des actus
            vus.add(lien)
            titres_vus.append(m)
            articles.append({
                "titre": titre,
                "lien": lien,
                "source": item.findtext("source", ""),
                "resume": re.sub(r"<[^>]+>", " ", item.findtext("description", ""))[:300],
            })
    return articles[:40]


def rediger_actu(articles):
    """Choisit l'actu la plus forte, va chercher les faits précis, puis écrit un post qui DONNE l'info.
    Si l'info précise (qui, quoi, où) est introuvable, l'actu est écartée et on passe à la suivante."""
    liste = "\n".join(f"{i}. {a['titre']} ({a['source']}) — {a['resume']}" for i, a in enumerate(articles))
    tend = tendances()
    choix = gemini.json_(f"""{STYLE}

{tend}

Voici des actualités françaises récentes. Classe les 3 MEILLEURES pour notre audience (hommes 18-34 ans), de la
meilleure à la moins bonne.
UNE ACTU = UN ÉVÉNEMENT QUI VIENT DE SE PRODUIRE (ou qui est annoncé pour bientôt) : une décision, une vente, un record,
une découverte, un chiffre publié cette semaine. ÉCARTE TOUJOURS les articles intemporels déguisés en actu : « le
saviez-vous », anecdote historique, guide, liste, visite, rappel d'un fait connu (ex. « la Samaritaine a été imaginée
par Frantz Jourdain », « le château de Disneyland s'inspire du Mont-Saint-Michel », « le palais présidentiel est
l'Élysée ») : ce ne sont pas des actus. Dans le doute, écarte. PRIORITÉ : patrimoine (monument ou lieu connu, trésor, vente ou sauvetage
étonnant), découverte spectaculaire, fierté française (exploit, record, savoir-faire, armée et défense, rivalité
France / monde), histoire insolite avec un vrai enjeu.
ÉCARTE TOUJOURS la finance et le réglementaire : banques, amendes et sanctions, dette, impôts, taxes, épargne, bilans et
résultats d'entreprise, dotations et subventions (ACPR, dette publique, Trenitalia, Loto du patrimoine : 0 à 4 abonnés).
TEST OBLIGATOIRE pour chaque actu : « Un Français qui n'habite PAS cette région s'en soucie-t-il ? » Oui seulement
s'il y a un MONTANT d'argent marquant, un INSOLITE fort, un RECORD, l'ARMÉE / la défense, un CONFLIT ou une
célébrité (ex. une église vendue 107 500 € sur Leboncoin : 60K vues ; DJ Snake à Chambord : 35K). Sinon, écarte-la,
même si elle est jolie (une fête de village, Jeanne d'Arc dans un village, un chantier : moins de 10K vues).
Écarte aussi l'argent sans enjeu concret (épargne retraite, contrôle fiscal générique : 8 à 11K vues).
À ÉVITER (flops) : petit fait local sans enjeu, fossiles et fouilles archéologiques ordinaires (sauf découverte
vraiment spectaculaire, comme un temple romain entier), règlements, travaux, restaurations, anniversaires
d'institutions, sujets administratifs ou morbides. Interdit : {", ".join(C.SUJETS_INTERDITS)}.
HORS SUJET, À ÉCARTER TOUJOURS : ce qui ne se passe pas EN FRANCE et ne concerne pas directement la France
(un Français, une entreprise française, un territoire français) ; la politique étrangère et les dirigeants étrangers
(ex. Meloni) ; les lancements de produits, de voitures ou de modèles commerciaux (ex. une Renault vendue en Italie) ;
la politique française et les polémiques.
NOS MEILLEURES ACTUS RÉCENTES (le niveau à viser) : le gîte de l'île Louët face au château du Taureau complet en
quelques heures (35K vues), Fort Boyard menacé par les vagues (28K), record d'audience de France–Afrique du Sud sur
TF1 (27K) : un lieu ou un symbole français connu, un chiffre, une histoire qui se raconte.
DÉJÀ PUBLIÉ récemment : n'en reprends JAMAIS le sujet, même raconté par un autre média ou sous un autre angle
(ex. GTA 6 / Rockstar / Bibliothèque nationale de France publié deux fois : interdit) :
{chr(10).join("- " + t for t in DEJA_PUBLIES[-60:]) or "- (rien)"}
Si aucune ne convient, réponds {{"indices": []}}.

{liste}

Réponds en JSON : {{"indices": [0, 3, 5]}}""", temperature=0.3)
    for idx in [i for i in choix.get("indices", []) if isinstance(i, int) and 0 <= i < len(articles)][:3]:
        art = articles[idx]
        try:
            faits = gemini.texte(f"""Rassemble les faits précis et vérifiés de cette actualité française : « {art['titre']} »
({art['source']}). Il me faut OBLIGATOIREMENT : le lieu exact (commune et département), les noms, le chiffre exact,
la chose exacte (le mot, la condition, l'objet…). Liste à puces, uniquement ce que disent les sources.""",
                                 recherche=True, temperature=0.1, rapide=True)
        except gemini.ErreurGemini:
            faits = art["resume"]
        a = gemini.json_(f"""{STYLE}

ACTU : {art['titre']} ({art['source']}) — {art['resume']}
FAITS :
{faits}

Rédige un post en une seule image :
- etiquette : « Actu · » + région ou ville (ex. « Actu · Bretagne »)
- titre : une phrase de 15 à 30 mots, avec les majuscules normales du français, factuelle, qui DONNE l'information :
  le nom de la commune ou du lieu, la chose exacte, le chiffre. Jamais « une commune », « certaines conditions »…
  1 à 3 mots ou chiffres importants à mettre en rouge.
- lieu_exact : la commune ou le lieu précis ; info_cle : la chose précise que le lecteur apprend. Si les faits ne les
  donnent pas, mets "" (le post sera alors abandonné).
- 2 requêtes d'image Wikimedia Commons qui montrent EXACTEMENT le sujet (l'objet, le bâtiment, le lieu précis de
  l'info, la personne) : 1) le plus précis, 2) le lieu exact de l'info. Jamais une région en général.
- legende : 2 à 3 phrases qui donnent tous les détails (où, quoi, combien, qui), puis « Source : <média> ».

Réponds uniquement en JSON :
{{"etiquette": "...", "titre": "...", "rouges": ["..."], "lieu_exact": "...", "info_cle": "...",
  "images": ["...", "..."], "legende": "...", "hashtags": "#..."}}""", temperature=0.4)
        if not a.get("lieu_exact") or not a.get("info_cle") or VAGUE.search(a.get("titre", "")):
            print(f"Actu écartée (info trop vague) : {art['titre']}")
            continue
        a["index"] = idx
        return a
    return {"index": -1}


# ---------------------------------------------------------------------------
# Actu racontée en carrousel
# ---------------------------------------------------------------------------
def rediger_actu_carrousel(articles):
    """Choisit l'actu locale la plus insolite et la raconte en 6 slides avec suspense."""
    liste = "\n".join(f"{i}. {a['titre']} ({a['source']}) — {a['resume']}" for i, a in enumerate(articles))
    choix = gemini.json_(f"""{STYLE}

Voici des actualités françaises récentes. Choisis LA plus INSOLITE et LOCALE (un village, une ville, un
personnage, une découverte, un record, une histoire décalée) qui peut se raconter comme une histoire avec du
suspense. À ÉVITER : travaux, restaurations, anniversaires d'institutions, sujets administratifs ou morbides.
Interdit : {", ".join(C.SUJETS_INTERDITS)}. Si aucune ne convient, réponds {{"index": -1}}.

{liste}

Réponds en JSON : {{"index": 0, "recherche": "requête pour retrouver cette histoire sur le web"}}""", temperature=0.4)
    idx = choix.get("index", -1)
    if not isinstance(idx, int) or not 0 <= idx < len(articles):
        return None, None
    art = articles[idx]
    try:
        faits = gemini.texte(f"""Rassemble les faits précis et vérifiés de cette actualité française (qui, où, quand,
comment, chiffres, contexte historique ou local, réactions) : « {art['titre']} » ({art['source']}).
Recherche : {choix.get('recherche', art['titre'])}. Liste à puces, 8 à 14 faits, uniquement ce que disent les sources.""",
                             recherche=True, temperature=0.2)
    except gemini.ErreurGemini:
        faits = art["resume"]  # sans recherche : on s'en tient au résumé de l'article
    c = gemini.json_(f"""{STYLE}

Raconte cette actualité en carrousel Instagram de 7 slides : couverture + 5 slides de récit + slide finale.
ACTU : {art['titre']} ({art['source']})
FAITS (n'utilise QUE ceux-là) :
{faits}

Règles :
- Couverture : 6 à 12 mots, une accroche qui intrigue SANS donner la fin de l'histoire.
- 5 slides de récit, {C.MOTS_MAX_PAR_SLIDE} mots maximum chacune, qui font monter la curiosité slide après slide
  (contexte → l'élément surprenant → le détail fou → le rebondissement → la chute). Le lieu exact est cité dès la slide 1,
  et la chute DONNE la réponse précise (le nom, la condition, le chiffre) : jamais de mystère non résolu.
- 1 ou 2 mots en rouge par slide (copiés exactement du texte).
- Une requête d'image DIFFÉRENTE par slide : de préférence le titre EXACT de l'article Wikipédia français du lieu, de la
  commune ou du monument (le robot prendra son image officielle), sinon un monument ou paysage du département (jamais une photo de presse, jamais d'animal ni d'image générique).
- Slide finale : un appel à s'abonner court et donnant-donnant, ex. « Abonne-toi : chaque jour, une pépite de France ».
- Région ou ville pour l'étiquette (ex. « Bretagne »).
- Légende : 2 à 3 phrases, puis « Source : {art['source']} ».

Réponds uniquement en JSON :
{{"nom_sujet": "lieu ou personne principale", "region": "...",
  "couverture": {{"texte": "...", "rouges": ["..."], "image": "...", "portrait": false}},
  "slides": [{{"texte": "...", "rouges": ["..."], "image": "..."}}],
  "question_finale": {{"texte": "...", "rouges": ["..."]}},
  "legende": "...", "hashtags": "#... #..."}}""", temperature=0.6)
    c["slides"] = c.get("slides", [])[:5]
    if len(c["slides"]) < 4:
        raise ValueError("Récit trop court")
    return art, c


# ---------------------------------------------------------------------------
# Modification d'un post préparé, d'après la consigne de Mathis (bouton « Modifier » sur Telegram)
# ---------------------------------------------------------------------------
def modifier_contenu(donnees, consigne):
    contenu_actuel = donnees.get("c") if donnees.get("genre") == "carrousel" else donnees.get("a")
    prompt = f"""{STYLE}

Voici le contenu JSON d'un post Instagram du Média Français, prêt à être publié :
{json.dumps(contenu_actuel, ensure_ascii=False)[:12000]}

Mathis n'est pas satisfait. Sa consigne : « {consigne} »

- Si la consigne demande clairement un AUTRE SUJET (« change de sujet », « autre actu », « pas intéressant »…),
  réponds {{"nouveau_sujet": true}}.
- Sinon, applique la consigne et renvoie le contenu modifié dans EXACTEMENT la même structure JSON, en gardant tel quel
  tout ce que la consigne ne concerne pas. Mêmes règles : couverture de 6 à 12 mots, {C.MOTS_MAX_PAR_SLIDE} mots
  maximum par slide, mots en rouge copiés exactement du texte, requêtes d'image Wikimedia concrètes et différentes
  (si la consigne parle d'une image, change la requête d'image concernée). N'invente aucun fait.
- NUMÉROTATION DES SLIDES (très important) : « slide 1 » = la COUVERTURE (champ "couverture"),
  « slide 2 » = slides[0], « slide 3 » = slides[1], etc. La « première slide » = la couverture.
- Ne change JAMAIS la requête d'image ("image") d'une slide si la consigne ne parle pas de SA photo :
  recopie-la à l'identique, caractère pour caractère (sinon la photo change alors que Mathis ne l'a pas demandé).
- Taille du texte : si la consigne demande un texte plus gros ou plus petit, ajoute ou ajuste le champ "taille"
  sur l'élément concerné uniquement (1.25 = plus gros, 1.4 = beaucoup plus gros, 0.85 = plus petit ; entre 0.7
  et 1.5), sans toucher à son texte ni à son image.

Réponds uniquement en JSON : {{"nouveau_sujet": false, "contenu": {{...}}}}"""
    r = gemini.json_(prompt, temperature=0.5)
    if donnees.get("genre") == "carrousel" and r.get("contenu") and not r["contenu"].get("slides"):
        r["contenu"] = None  # réponse incomplète : on refera un post neuf
    return r
