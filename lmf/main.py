"""Point d'entrée : python -m lmf.main <commande>

Commandes :
  carrousel        crée un carrousel, le met en ligne et envoie le mail de validation
  actu             crée un post d'actualité en une image (même chose)
  actu_carrousel   raconte une actu locale insolite en carrousel de 7 slides
  preparer         prépare tous les posts et les prospects du lendemain, aperçus sur Telegram
  modifier         refait un post selon une consigne (MODIF_ID, MODIF_CONSIGNE)
  notifier         renvoie au Sheet le dernier post créé (si l'envoi du mail a échoué)
  publier          publie les posts arrivés à échéance (ou validés)
  prolonger-jeton  prolonge le jeton Instagram (chaque semaine)
  tester           vérifie Gemini, le Sheet et Instagram
  demo             génère un carrousel d'exemple sans rien publier
"""
import datetime as dt
import json
import os
import random
import re
import sys
import traceback
import uuid
import zoneinfo

from . import config as C
from . import contenu, images, render

PARIS = zoneinfo.ZoneInfo("Europe/Paris")
RACINE = os.path.join(os.path.dirname(__file__), "..")
OUT = os.path.join(RACINE, "out", "post.json")


class SansImage(Exception):
    """Pas de vraie photo de fond : on préfère ne pas publier."""


# Quand on prépare les posts la veille : date « simulée » de création, heure de publication, pas de mail.
CONTEXTE = {"quand": None, "prevu": None, "silencieux": False, "image_libre": False}


def _maintenant():
    return dt.datetime.now(PARIS)


def _quand():
    return CONTEXTE["quand"] or _maintenant()


def _prevu():
    return CONTEXTE["prevu"] or (_maintenant() + dt.timedelta(minutes=C.DELAI_AVANT_PUBLICATION_MIN))


def _id(type_):
    base = (CONTEXTE["prevu"] or _maintenant()).strftime("%Y%m%d-%H%M")
    # Identifiant unique : jamais deux lignes avec le même id dans le Sheet (sinon un post modifié
    # pouvait être republié en boucle, car le Sheet marquait « Publié » l'ancienne ligne au lieu de la nouvelle).
    return f"{base}-{'c' if type_ == 'carrousel' else 'a'}{uuid.uuid4().hex[:8]}"


def _dossier(post_id):
    return os.path.join(RACINE, "out", "posts", post_id)


def _url(post_id, fichier, sans_reseau=False):
    chemin = os.path.join(_dossier(post_id), fichier)
    return chemin if sans_reseau else images.mettre_en_ligne(chemin)


def _sauver(post):
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(post, f, ensure_ascii=False, indent=2)
    print(f"Post prêt : {post['id']} · {post['titre']} · vérification : {post['verification_ok']}")


def _legende(base, hashtags, credits):
    credits = sorted({c for c in credits if c})
    appel = f"👉 Abonne-toi à {C.COMPTE} : chaque jour, une histoire de France que tu ne connais pas."
    txt = base.strip() + "\n\n" + appel + "\n\n" + (hashtags or "").strip()
    if credits:
        txt += "\n\nCrédits photos : " + " · ".join(credits)
    return txt[:2200]


# ---------------------------------------------------------------------------
def creer_carrousel(fiche, ligne_sujet=None, sans_reseau=False, sans_mise_en_ligne=False, c=None, photos_avant=None):
    post_id = _id("carrousel")
    claude = bool(fiche.get("ecrit_par_claude"))   # réserve écrite et vérifiée par Claude : zéro appel Gemini
    c = c or contenu.rediger_carrousel(fiche)
    if not claude:
        c = contenu.controler_carrousel(c)
    donnees = {"genre": "carrousel", "c": c,
               "fiche": {k: fiche.get(k) for k in ("sujet", "famille", "etiquette", "prefixe_legende", "sources",
                                                    "couverture", "faits") if fiche.get(k)}}
    if not claude and len(c["couverture"]["texte"].split()) > 11:  # garde-fou : couverture trop longue (on ne voit plus la photo)
        try:
            court = contenu.gemini.texte(
                "Raccourcis cette accroche Instagram à 10 mots maximum, même sens, garde le chiffre et le mystère, "
                "réponds uniquement avec la phrase : " + c["couverture"]["texte"], temperature=0.3).strip().strip('"«» ')
            if 3 <= len(court.split()) <= 11:
                c["couverture"]["texte"] = court
        except Exception:
            pass
    textes = [c["couverture"]["texte"]] + [s["texte"] for s in c["slides"]]

    contexte = fiche.get("sujet", "")
    if fiche.get("famille") == "Ton mois":
        contexte = ("Jeu « ton mois de naissance = ton … » : l'association mois → élément est un jeu, pas une affirmation. "
                    "Vérifie seulement que chaque élément cité existe réellement et appartient bien au thème.")
    ok, rapport = (True, "Écrit et vérifié par Claude (réserve)") if claude else contenu.verifier(textes, contexte)

    requetes = [c["couverture"].get("image", fiche["sujet"])] + [s.get("image", fiche["sujet"]) for s in c["slides"]]
    # Modification : on garde la même photo pour chaque slide dont la requête d'image n'a pas changé
    # (avant, toutes les photos étaient recherchées à nouveau et pouvaient changer, ex. un chien en slide 2).
    gardees = [None] * len(requetes)
    for i, av in enumerate(photos_avant or []):
        if i < len(requetes) and av and av.get("requete") == requetes[i]:
            gardees[i] = av
    a_chercher = [i for i in range(len(requetes)) if not gardees[i]]
    cands = [[] for _ in requetes]
    choix = [None] * len(requetes)
    rejetees = set()
    if not sans_reseau and a_chercher:
        from . import wiki
        titres_vus = set()
        for i in list(a_chercher):   # 1) l'image officielle de l'article Wikipédia exact (sûre, et sans appel Gemini)
            cle = requetes[i].strip().lower()
            if cle in titres_vus:    # même sujet sur deux slides : la 2e passe par la recherche (photo différente)
                continue
            titres_vus.add(cle)
            img = wiki.image_exacte(requetes[i], "autre", verifier=False)
            if img and img["url"] not in {c["url"] for c in choix if c}:
                choix[i] = {"url": img["url"], "credit": img["credit"]}
                a_chercher.remove(i)
    if not sans_reseau and a_chercher:   # 2) sinon la recherche habituelle
        for i in a_chercher:
            cands[i] = images.candidats(requetes[i])
        try:
            sous = contenu.choisir_images([requetes[i] for i in a_chercher], [cands[i] for i in a_chercher], fiche["sujet"])
        except Exception as ex:   # quota Gemini vide : on prend la 1re image trouvée pour cette requête précise
            print(f"Choix d'images sans Gemini ({ex})")
            sous = [cands[i][0] if cands[i] else None for i in a_chercher]
        for i, ch in zip(a_chercher, sous):
            choix[i] = ch
            if ch is None and cands[i]:
                rejetees.add(i)   # Gemini a jugé toutes ces images hors sujet : on ne les reprend pas en secours
    for i, av in enumerate(gardees):
        if av:
            choix[i] = {"url": av["url"], "credit": av.get("credit", "")}

    # Une image différente et nette par slide : jamais deux fois la même photo dans un carrousel.
    deja, photos, credits = set(), [], []
    # Secours : des images du SUJET lui-même (jamais les images rejetées d'une autre slide, d'où les photos sans rapport)
    reserve = []
    if not sans_reseau:
        try:
            sujet_img = c.get("nom_sujet") or fiche["sujet"]
            rc = images.candidats(sujet_img)
            ok = contenu.choisir_images([sujet_img] * len(rc), [[x] for x in rc], fiche["sujet"], strict=True)
            reserve = [x for x in ok if x]
        except Exception as ex:
            print(f"Réserve d'images du sujet indisponible : {ex}")

    utilisees = []

    empreintes = []

    def _empreinte(im):   # « hash visuel » 16×16 : reconnaît la même photo même sous une autre adresse ou taille
        g = im.convert("L").resize((16, 16))
        px = list(g.getdata())
        m = sum(px) / len(px)
        return [p > m for p in px]

    def _essayer(candidat):
        if not candidat or candidat["url"] in deja:
            return None
        deja.add(candidat["url"])
        try:
            im = images.telecharger(candidat["url"])
        except Exception:
            return None
        if min(im.size) < 700:  # trop petite : elle serait floue en 1080 × 1350
            return None
        h = _empreinte(im)
        if any(sum(a != b for a, b in zip(h, x)) <= 25 for x in empreintes):   # quasi identique à une photo déjà prise
            return None
        empreintes.append(h)
        credits.append(candidat["credit"])
        utilisees[-1] = candidat
        return im

    manquantes = []
    for i, ch in enumerate(choix):
        utilisees.append(None)
        img = _essayer(ch)
        if not img and not cands[i] and not sans_reseau:  # photo déjà prise ou indisponible : on en cherche une autre
            try:
                cands[i] = images.candidats(requetes[i])
            except Exception:
                cands[i] = []
        for autre in (cands[i] if not img and i not in rejetees else []):
            img = img or _essayer(autre)
        for autre in (reserve if not img else []):
            img = img or _essayer(autre)
        if not img:
            manquantes.append(i)
        photos.append(img or images.fond_uni())
    donnees["photos"] = [{"requete": requetes[i], "url": u["url"], "credit": u.get("credit", "")} if u else None
                         for i, u in enumerate(utilisees)]
    if not sans_reseau and (0 in manquantes or len(manquantes) > 1):
        raise SansImage(f"{len(manquantes)} slide(s) sans photo, dont la couverture" if 0 in manquantes
                        else f"{len(manquantes)} slides sans photo")

    dossier = _dossier(post_id)
    fichiers = []
    if c["couverture"].get("portrait") and choix and choix[0]:
        photos[0] = photos[0].convert("L").convert("RGB")  # portrait d'archive en noir et blanc
    slides = [render.slide_couverture(photos[0], c["couverture"]["texte"], c["couverture"].get("rouges"),
                                      etiquette=fiche.get("etiquette"), echelle=c["couverture"].get("taille", 1))]
    for k, (photo, s) in enumerate(zip(photos[1:], c["slides"])):
        img = render.slide_texte(photo, s["texte"], s.get("rouges"), echelle=s.get("taille", 1))
        if k == 0 and getattr(C, "CTA_SLIDE_2", ""):
            render.etiquette(img, C.CTA_SLIDE_2)   # rappel d'abonnement discret, en haut de la 2e slide
        slides.append(img)
    q = c.get("question_finale") or {"texte": "Et toi, tu le savais ?", "rouges": ["savais"]}
    slides.append(render.slide_finale(q["texte"], q.get("rouges")))
    for i, img in enumerate(slides, 1):
        nom = f"{i:02d}.jpg"
        render.enregistrer(img, os.path.join(dossier, nom))
        fichiers.append(nom)

    post = {
        "id": post_id, "type": "Carrousel", "titre": c["couverture"]["texte"],
        "images": [_url(post_id, f, sans_reseau or sans_mise_en_ligne) for f in fichiers],
        "legende": _legende((fiche.get("prefixe_legende", "") + c.get("legende", "")), c.get("hashtags", ""), credits),
        "verification_ok": ok, "verification": rapport,
        "lien_source": fiche.get("sources", ""), "ligne_sujet": ligne_sujet,
        "publication_prevue": _prevu().isoformat(),
        "silencieux": CONTEXTE["silencieux"], "donnees": json.dumps(donnees, ensure_ascii=False)[:45000],
    }
    _sauver(post)
    return post


def _ton_mois_aujourdhui():
    """Une fois par semaine : le premier carrousel du dimanche."""
    m = _quand()
    return m.weekday() == 6 and m.hour < 11


def _departement_aujourdhui():
    """Une fois par semaine : le premier carrousel du mercredi."""
    m = _quand()
    return m.weekday() == 2 and m.hour < 11


def _serie_ce_soir():
    """Le carrousel du soir (après 16 h) est un épisode de la série « Les Français cachés »."""
    return C.SERIE_ACTIVE and _quand().hour >= 16


def commande_carrousel():
    from . import sheet
    # « Ton département » et « Ton mois » retirés le 25/11 (illisibles, scores en chute : 277K → 32K).
    if _serie_ce_soir():
        try:
            return _episode_serie(sheet)
        except Exception as e:  # si la série échoue, on publie quand même un carrousel de la banque
            print(f"Série « Les Français cachés » impossible ({e}) : carrousel de la banque à la place.")
    _carrousel_banque(sheet)


def _episode_serie(sheet):
    titres = sheet.titres_sujets()
    n = sum(1 for t in titres if str(t).startswith("[Les Français cachés #")) + 1
    sujet = None
    # 1) d'abord les épisodes préparés et vérifiés (data/francais_caches.json)
    try:
        with open(os.path.join(RACINE, "data", "francais_caches.json"), encoding="utf-8") as f:
            prets = json.load(f)
        deja = " ".join(str(t) for t in titres)
        sujet = next((dict(x) for x in prets if x["sujet"] not in deja), None)
    except Exception as e:
        print(f"Banque de la série illisible : {e}")
    # 2) sinon, Gemini en trouve un nouveau
    for essai in range(3 if not sujet else 0):
        try:
            sujet = contenu.proposer_sujet(titres, famille=contenu.FAMILLES[0][0])
            if sujet.get("sujet") and sujet.get("faits"):
                break
        except Exception as e:
            print(f"Proposition de sujet ratée (essai {essai + 1}) : {e}")
            sujet = None
    if not sujet:
        raise RuntimeError("aucun sujet trouvé")
    if True:
        sujet["sujet"] = f"[Les Français cachés #{n}] " + sujet.get("sujet", "")
        sujet["statut"] = "Utilisé"
        sujet["row"] = sheet.ajouter_sujet(sujet)
        sujet["etiquette"] = f"LES FRANÇAIS CACHÉS #{n}"
        sujet["prefixe_legende"] = f"Les Français cachés · épisode {n}\n\n"
        post = creer_carrousel(sujet, sujet["row"])
        post["legende"] = post["legende"].replace("👉 Abonne-toi", f"👉 Épisode {n + 1} demain soir. Abonne-toi", 1)
        sheet.ajouter_post(post)


def _carrousel_banque(sheet):
    """Choix du sujet : 1 carrousel sur 3 surfe sur les tendances ; les 2 autres suivent les familles
    pondérées de data/poids_familles.json (ajustées chaque samedi d'après les stats). La banque du
    Sheet ne sert plus qu'en secours."""
    titres = sheet.titres_sujets()
    sujet = None
    if len(titres) % 3 == 0:
        try:
            sujet = contenu.proposer_sujet_tendance(titres)
        except Exception as e:
            print(f"Sujet tendance impossible ({e}).")
    def _refus(s):
        if not (s and s.get("sujet")):
            return None
        proche = contenu.trop_proche(s["sujet"], titres)
        if proche:
            return f"trop proche d'un sujet récent (« {proche} »)"
        marque = contenu.cite_une_marque_prospectee(s["sujet"] + " " + s.get("faits", "")[:400])
        if marque:
            return "parle d'une marque contactée en prospection (pas de post gratuit)"
        return None
    if sujet and _refus(sujet):
        print(f"Sujet tendance écarté : {_refus(sujet)}")
        sujet = None
    for essai in range(3 if not (sujet and sujet.get("faits")) else 0):
        try:
            sujet = contenu.proposer_sujet(titres)
            raison = _refus(sujet)
            if raison:
                print(f"Sujet « {sujet.get('sujet')} » écarté : {raison}")
                titres = titres + [sujet.get("sujet", "")]
                sujet = None
                continue
            if sujet.get("sujet") and sujet.get("faits"):
                break
        except Exception as e:
            print(f"Sujet de famille impossible (essai {essai + 1}) : {e}")
            sujet = None
    if sujet and sujet.get("sujet") and sujet.get("faits"):
        sujet["statut"] = "Utilisé"
        sujet["row"] = sheet.ajouter_sujet(sujet)
        sujet["angle"] = contenu.angle_du_jour(len(titres))
        sheet.ajouter_post(creer_carrousel(sujet, sujet["row"]))
        return
    sujet = sheet.prendre_sujet()
    if not sujet:
        raise RuntimeError("aucun sujet trouvé (familles, tendances et banque vides)")
    try:
        post = creer_carrousel(sujet, sujet.get("row"))
        sheet.ajouter_post(post)
        sheet.marquer_sujet(sujet.get("row"), "Utilisé")
    except Exception:
        sheet.marquer_sujet(sujet.get("row"), "Disponible")  # on le remet dans la banque
        raise


def commande_actu():
    from . import sheet
    articles = contenu.actualites(sheet.liens_utilises())
    if not articles:
        print("Aucune actualité trouvée.")
        return
    for essai in range(3):
        a = contenu.rediger_actu(articles)
        idx = a.get("index", -1)
        if not isinstance(idx, int) or not 0 <= idx < len(articles):
            print("Aucune actualité adaptée aujourd'hui (garde-fou).")
            return
        art = articles[idx]
        try:
            sheet.ajouter_post(creer_actu(a, art))
            return
        except SansImage:
            print(f"Pas de photo pour « {a['titre']} » : actu suivante.")
            articles = articles[:idx] + articles[idx + 1:]
    raise SansImage("aucune des actus du jour n'a de vraie photo")


def creer_actu(a, art):
    ok, rapport = contenu.verifier([a["titre"]], f"Actualité : {art['titre']} ({art['source']})")
    photo, credits = _image_actu(a)
    if not credits:
        raise SansImage("pas de photo exacte pour cette actu")
    post_id = _id("actu")
    img = render.slide_actu(photo, a["titre"], a.get("rouges"), credit=credits[0] if credits else None)
    render.enregistrer(img, os.path.join(_dossier(post_id), "01.jpg"))
    post = {
        "id": post_id, "type": "Actu", "titre": a["titre"],
        "images": [_url(post_id, "01.jpg")],
        "legende": _legende(a.get("legende", ""), a.get("hashtags", ""), credits),
        "verification_ok": ok, "verification": rapport,
        "lien_source": f"{art['lien']} | {art['titre']} {a['titre']}", "ligne_sujet": None,
        "publication_prevue": _prevu().isoformat(),
        "silencieux": CONTEXTE["silencieux"],
        "donnees": json.dumps({"genre": "actu", "a": a, "art": art}, ensure_ascii=False)[:45000],
    }
    _sauver(post)
    return post


def _image_actu(a):
    """Image de fond d'une actu : uniquement une image qui montre EXACTEMENT le sujet ou le lieu de l'info.
    Sinon un fond sobre à la charte : mieux vaut pas d'image qu'une image fausse."""
    requetes = [q for q in (a.get("images") or []) + [a.get("image", "")] if q][:3]
    for q in requetes:
        try:
            cands = images.candidats(q)
        except Exception:
            continue
        if not cands:
            continue
        ch = contenu.choisir_images([q], [cands], f"{a['titre']} (lieu : {a.get('lieu_exact', '')})",
                                    strict=not CONTEXTE.get("image_libre"))[0]
        if ch:
            try:
                return images.telecharger(ch["url"]), [ch["credit"]]
            except Exception:
                pass
    print("Pas d'image exacte pour l'actu : fond sobre.")
    return images.fond_uni(), []


def commande_actu_carrousel():
    from . import sheet
    articles = contenu.actualites(sheet.liens_utilises())
    if not articles:
        print("Aucune actualité trouvée.")
        return
    art, c = contenu.rediger_actu_carrousel(articles)
    if not c:
        print("Aucune actu assez insolite : actu classique à la place.")
        return commande_actu()
    region = (c.get("region") or "").strip()
    fiche = {"sujet": art["titre"], "famille": "Actu carrousel",
             "etiquette": f"ACTU · {region.upper()}" if region else "ACTU",
             "sources": f"{art['lien']} | {art['titre']} {c['couverture']['texte']}"}
    post = creer_carrousel(fiche, c=c)
    sheet.ajouter_post(post)


# ---------------------------------------------------------------------------
# Préparation la veille + aperçus Telegram
# ---------------------------------------------------------------------------
def commande_reel():
    """Reel automatique (format du jour : anecdote, ville ou Français oublié), avec aperçu Telegram."""
    from . import reels, sheet
    prevu = _prevu()
    post = reels.creer(_id("reel").replace("-a", "-r", 1), prevu, format_=os.environ.get("REEL_FORMAT") or None)
    post["silencieux"] = CONTEXTE["silencieux"]
    sheet.ajouter_post({k: v for k, v in post.items() if k != "fichier_local"})
    _sauver(post)


def commande_reel_test():
    """Fabrique un Reel et l'envoie sur Telegram SANS l'ajouter au planning (jamais publié)."""
    from . import prospection as P, reels
    e = P.charger()
    prevu = _maintenant() + dt.timedelta(days=1)
    post = reels.creer(_id("reel").replace("-a", "-r", 1), prevu, format_=os.environ.get("REEL_FORMAT") or None)
    reels.envoyer_video(e.get("telegram_chat"), post["fichier_local"],
                        f"🧪 Reel TEST (pas programmé, rien ne sera publié)\n{post['titre']}\n"
                        f"Relecture : {'OK' if post['verification_ok'] else 'doute — ' + post['verification'][:300]}\n\n"
                        f"{post['legende']}", [])


TYPES = {"carrousel": "commande_carrousel", "actu": "commande_actu", "actu_carrousel": "commande_actu_carrousel",
         "reel": "commande_reel", "reserve": "commande_carrousel_reserve"}

RESERVE = os.path.join(RACINE, "data", "carrousels_reserve.json")


def commande_carrousel_reserve():
    """Secours : un carrousel écrit à l'avance par Claude (data/carrousels_reserve.json), utilisé quand la
    génération échoue (quota Gemini vide). Zéro appel Gemini. Chaque carrousel ne sert qu'une fois.
    « photos » : photos déjà choisies et vues par Claude (une par slide). Un carrousel qui échoue n'est PAS marqué
    « Utilisé » : on passe tout de suite au suivant, il resservira une fois ses photos corrigées."""
    from . import sheet
    with open(RESERVE, encoding="utf-8") as f:
        reserve = json.load(f)["carrousels"]
    titres = {t.strip().lower() for t in sheet.titres_sujets()}
    # Audit du 2/01/2027 : les faits d'après 1946 font 5 fois plus de vues que le Moyen Âge → d'abord eux, le Moyen Âge en dernier
    def rang(r):
        famille = str(r["fiche"].get("famille", ""))
        return 0 if famille.startswith("La France moderne") else 2 if famille.startswith("Moyen Âge") else 1
    reserve = sorted((r for r in reserve if not r.get("attente")), key=rang)     # « attente » : photos pas encore choisies
    for r in reserve:
        fiche = dict(r["fiche"], ecrit_par_claude=True)
        if fiche["sujet"].strip().lower() in titres:
            continue
        try:
            post = creer_carrousel(fiche, c=r["c"], photos_avant=r.get("photos"))
        except Exception as ex:
            print(f"Réserve, carrousel passé (photos à revoir) : {fiche['sujet']} ({type(ex).__name__})")
            if os.path.exists(OUT):
                os.remove(OUT)
            continue
        fiche["statut"] = "Utilisé"
        post["ligne_sujet"] = sheet.ajouter_sujet({k: v for k, v in fiche.items() if k != "ecrit_par_claude"})
        sheet.ajouter_post(post)
        return
    raise RuntimeError("réserve de carrousels épuisée : Claude doit la remplir")


def apercu_telegram(e, post):
    """Envoie les slides puis un message avec les boutons Valider / Modifier / Supprimer."""
    from . import prospection as P
    if not e.get("telegram_chat"):
        return
    if post.get("type") == "Reel":
        from . import reels
        heure = dt.datetime.fromisoformat(post["publication_prevue"]).astimezone(PARIS).strftime("%H:%M")
        ok = post.get("verification_ok", True)
        doute = "" if ok else "\n⚠️ La relecture a un doute : il ne partira qu'avec « Valider »."
        reels.envoyer_video(e["telegram_chat"], post.get("fichier_local") or post["images"][0],
                            f"🕘 {heure} · Reel\n{post['titre']}{doute}\n\n{post.get('legende', '')}",
                            [*([] if ok else [{"text": "✅ Valider", "callback_data": f"v:{post['id']}"}]),
                             {"text": "✏️ Modifier", "callback_data": f"m:{post['id']}"},
                             {"text": "🗑 Supprimer", "callback_data": f"s:{post['id']}"}])
        return
    imgs = [u for u in post.get("images", []) if str(u).startswith("http")]
    if any("/releases/download/" in u for u in imgs):   # Telegram ne lit pas ces adresses : on les remet en ligne
        imgs = [images.url_publiable(u) for u in imgs]
    if len(imgs) >= 2:
        P.tg("sendMediaGroup", chat_id=e["telegram_chat"], media=[{"type": "photo", "media": u} for u in imgs[:10]])
    elif imgs:
        P.tg("sendPhoto", chat_id=e["telegram_chat"], photo=imgs[0])
    heure = dt.datetime.fromisoformat(post["publication_prevue"]).astimezone(PARIS).strftime("%H:%M")
    ok = post.get("verification_ok", True)
    doute = "" if ok else "\n⚠️ La relecture a un doute : il ne partira qu'avec « Valider »."
    texte = f"🕘 {heure} · {post['type']}\n{post['titre']}{doute}\n\n{post.get('legende', '')[:900]}"
    P.tg("sendMessage", chat_id=e["telegram_chat"], text=texte[:4000], disable_web_page_preview=True,
         reply_markup={"inline_keyboard": [[
             *([] if ok else [{"text": "✅ Valider", "callback_data": f"v:{post['id']}"}]),
             {"text": "✏️ Modifier", "callback_data": f"m:{post['id']}"},
             {"text": "🗑 Supprimer", "callback_data": f"s:{post['id']}"}]]})


def _creer(type_, prevu):
    """Crée un post du type demandé pour l'heure `prevu`, sans mail. Renvoie le post ou None."""
    CONTEXTE.update(quand=prevu - dt.timedelta(minutes=C.DELAI_AVANT_PUBLICATION_MIN), prevu=prevu, silencieux=True)
    if os.path.exists(OUT):
        os.remove(OUT)
    globals()[TYPES[type_]]()
    if not os.path.exists(OUT):
        return None
    with open(OUT, encoding="utf-8") as f:
        return json.load(f)


def commande_preparer():
    from . import prospection as P
    demain = (_maintenant() + dt.timedelta(days=1)).date()
    e = P.charger()
    bilan, rates, creneaux_rates = [], 0, []
    # Le Reel est préparé EN DERNIER : il consomme beaucoup de quota Gemini ; s'il en manque, seul lui saute.
    for heure, type_ in sorted(C.planning(demain), key=lambda x: x[1] == "reel"):
        hh, mm = map(int, heure.split(":"))
        prevu = dt.datetime.combine(demain, dt.time(hh, mm), PARIS)
        try:
            post, derniere = None, None
            # un 2e essai en secours (pas pour le Reel : il essaie déjà jusqu'à 3 sujets lui-même)
            # si tout échoue (quota Gemini vide), un carrousel de la réserve écrite par Claude prend la place
            for essai in ([type_] if type_ == "reel" else [type_, type_, "reserve"] if type_ == "carrousel"
                          else ["reserve", "carrousel", "carrousel"] if type_ == "reserve"
                          else [type_, "actu", "reserve"]):
                try:
                    post = _creer(essai, prevu)
                except Exception as ex:
                    derniere = ex
                    traceback.print_exc()
                    print(f"{essai} raté ({ex}), nouvel essai…")
                if post:
                    break
            if not post:
                raise RuntimeError(str(derniere) if derniere else "aucun sujet adapté trouvé")
            apercu_telegram(e, post)
            bilan.append(f"✅ {heure} · {post['type']}")
        except Exception as ex:
            traceback.print_exc()
            rates += 1
            creneaux_rates.append({"heure": heure, "type": type_})
            bilan.append(f"❌ {heure} · {type_} : {str(ex)[:150]}")
    CONTEXTE.update(quand=None, prevu=None, silencieux=False)
    _ecrire_rates({"date": demain.isoformat(), "creneaux": creneaux_rates})
    try:
        from . import reels
        reels.nettoyer()
    except Exception:
        pass
    nb_prospects = 0
    if demain.weekday() < 5 and C.PROSPECTION_ACTIVE and e["active"] and demain.isoformat() not in e["jours_generes"] \
            and not P.jour_off(demain):
        try:
            C.CLE_2_EN_PREMIER = True
            avant = len(e["contacts"])
            P.generer_du_jour(e, jour=demain, apercus=False)   # plus d'aperçu mail par mail sur Telegram (Mathis, 23/12)
            nb_prospects = len(e["contacts"]) - avant
        except Exception as ex:
            traceback.print_exc()
            P.dire(e, f"⚠️ Prospects de demain ratés : {ex}")
    # message court (Mathis, 27/12) : les posts en une ligne, le détail seulement s'il y en a un de raté
    prets = sum(b.startswith("✅") for b in bilan)
    P.dire(e, f"📋 Demain ({demain.strftime('%d/%m')}) : {prets} post(s) prêt(s)"
              + "".join("\n" + b for b in bilan if b.startswith("❌"))
              + "\n\n" + P.texte_preparation(e, demain))
    P.sauver(e)


RATES = os.path.join(os.path.dirname(__file__), "..", "data", "rates_du_jour.json")


def _ecrire_rates(etat):
    with open(RATES, "w", encoding="utf-8") as f:
        json.dump(etat, f, ensure_ascii=False, indent=1)


def commande_rattrapage():
    """Vers 9 h 15 (quota Gemini rechargé) : recrée les créneaux ratés la veille au soir, À LEUR HEURE PRÉVUE.
    Un créneau dont l'heure est passée est oublié : jamais décalé, pour ne pas gêner les posts du jour (Mathis, 24/12)."""
    from . import prospection as P
    try:
        with open(RATES, encoding="utf-8") as f:
            etat = json.load(f)
    except (OSError, ValueError):
        print("Rien à rattraper.")
        return
    aujourd = _maintenant().date()
    if etat.get("date") != aujourd.isoformat() or not etat.get("creneaux"):
        print("Rien à rattraper aujourd'hui.")
        return
    e = P.charger()
    bilan, restants = [], []
    for c in etat["creneaux"]:
        hh, mm = map(int, c["heure"].split(":"))
        prevu = dt.datetime.combine(aujourd, dt.time(hh, mm), PARIS)
        if prevu < _maintenant() + dt.timedelta(minutes=25):
            print(f"{c['heure']} · {c['type']} : heure passée, post oublié")
            continue
        types = {"reel": ["reel"], "reserve": ["reserve", "carrousel"]}.get(c["type"], [c["type"], "reserve"])
        post = None
        for t in types:
            try:
                post = _creer(t, prevu)
            except Exception as ex:
                traceback.print_exc()
                print(f"{t} raté au rattrapage ({ex})")
            if post:
                break
        if post:
            apercu_telegram(e, post)
            bilan.append(f"✅ {c['heure']} · {post['type']}")
        else:
            restants.append(c)
            bilan.append(f"❌ {c['heure']} · {c['type']} : toujours impossible")
    CONTEXTE.update(quand=None, prevu=None, silencieux=False)
    _ecrire_rates({"date": aujourd.isoformat(), "creneaux": restants})
    if bilan:
        P.dire(e, "🔁 Posts ratés hier soir, refaits à leur heure :\n" + "\n".join(bilan))
    P.sauver(e)


def commande_modifier():
    from . import prospection as P
    from . import sheet
    pid = os.environ.get("MODIF_ID", "").strip()
    consigne = os.environ.get("MODIF_CONSIGNE", "").strip()
    e = P.charger()
    row = sheet.appel("getPost", id=pid)
    if not row:
        P.dire(e, f"Post {pid} introuvable.")
        return
    if row.get("statut") in ("Publié", "Publication en cours", "Supprimé", "Remplacé"):
        P.dire(e, f"Ce post est déjà « {row['statut']} », je ne le modifie pas.")
        return
    prevu = dt.datetime.fromisoformat(str(row["prevue"]).replace("Z", "+00:00")).astimezone(PARIS)
    CONTEXTE.update(quand=prevu - dt.timedelta(minutes=C.DELAI_AVANT_PUBLICATION_MIN), prevu=prevu, silencieux=True,
                    image_libre=bool(re.search(r"photo|image|visuel|illustration", consigne, re.I)))
    try:
        d = json.loads(row.get("donnees") or "{}")
    except ValueError:
        d = {}
    post = None
    try:
        post = _refaire(d, row, consigne, prevu)
    except SansImage as ex:
        P.dire(e, f"🖼 Aucune photo trouvée pour cette version ({ex}). L'ancien post reste prévu : "
                  "supprime-le avec 🗑 si tu n'en veux pas, ou redemande avec une autre photo.")
        return
    if not post:
        P.dire(e, "Je n'ai pas réussi à refaire ce post. L'ancien reste prévu : supprime-le si tu n'en veux pas.")
        return
    sheet.maj_post(pid, statut="Remplacé")
    P.dire(e, "✏️ Voici la nouvelle version (l'ancienne est annulée) :")
    apercu_telegram(e, post)
    P.sauver(e)


def _refaire(d, row, consigne, prevu):
    from . import sheet
    post = None
    if d.get("genre") == "reel":
        from . import reels
        post = reels.creer(_id("reel").replace("-a", "-r", 1), prevu, consigne=consigne, donnees_avant=d)
        sheet.ajouter_post({k: v for k, v in post.items() if k != "fichier_local"})
        return post
    if d:
        r = contenu.modifier_contenu(d, consigne)
        if not r.get("nouveau_sujet") and r.get("contenu"):
            if d["genre"] == "carrousel":
                fiche = d.get("fiche", {})
                post = creer_carrousel(fiche, c=r["contenu"], photos_avant=d.get("photos"))
                if str(fiche.get("etiquette", "")).startswith("LES FRANÇAIS CACHÉS #"):
                    n = int(fiche["etiquette"].split("#")[-1])
                    post["legende"] = post["legende"].replace("👉 Abonne-toi", f"👉 Épisode {n + 1} demain soir. Abonne-toi", 1)
            else:
                post = creer_actu(r["contenu"], d["art"])
            sheet.ajouter_post(post)
    if not post:  # nouveau sujet demandé (ou pas de données) : on refait un post du même type
        type_ = "actu" if row.get("type") == "Actu" else (
            "actu_carrousel" if d.get("fiche", {}).get("famille") == "Actu carrousel" else "carrousel")
        post = _creer(type_, prevu)
    return post


def commande_notifier():
    from . import sheet
    if not os.path.exists(OUT):
        print("Rien à notifier.")
        return
    with open(OUT, encoding="utf-8") as f:
        post = json.load(f)
    sheet.ajouter_post(post)
    os.remove(OUT)
    print(f"Mail envoyé pour {post['id']}")


def commande_publier():
    from . import instagram, sheet
    faits = set()
    for p in sheet.posts_a_publier():
        # Garde-fou anti-doublon : si cette légende est déjà en ligne sur Instagram (ou vient d'être publiée
        # dans ce passage), on ne republie JAMAIS, on marque juste la ligne « Publié ».
        cle = instagram.cle_legende(p["legende"])
        deja = "déjà publié dans ce passage" if cle in faits else instagram.deja_publie(p["legende"])
        if deja:
            sheet.maj_post(p["id"], statut="Publié", lien_instagram=deja if deja.startswith("http") else "", erreur="")
            print(f"Déjà sur Instagram, pas de republication : {p['id']}")
            continue
        faits.add(cle)
        sheet.maj_post(p["id"], statut="Publication en cours")
        try:
            if p["type"] == "Carrousel":
                lien = instagram.publier_carrousel(p["images"], p["legende"])
            elif p["type"] == "Reel":
                _short_youtube(p)   # YouTube d'abord : indépendant d'Instagram (garde-fou anti-doublon intégré)
                lien = instagram.publier_reel(p["images"][0], p["legende"])
            else:
                lien = instagram.publier_image(p["images"][0], p["legende"])
            sheet.maj_post(p["id"], statut="Publié", lien_instagram=lien, erreur="")
            print(f"Publié : {p['id']} → {lien}")
        except Exception as e:
            sheet.maj_post(p["id"], statut="Erreur", erreur=str(e)[:400])
            print(f"Erreur sur {p['id']} : {e}")


def _short_youtube(p):
    """Publie le Reel en YouTube Short (si les secrets YouTube sont en place) et prévient sur Telegram."""
    from . import youtube
    if not youtube.actif():
        return
    from . import prospection as P
    e = P.charger()
    try:
        desc = p["legende"].replace(f"Abonne-toi à {C.COMPTE}", "Abonne-toi à la chaîne") + \
            f"\n\nInstagram : instagram.com/{C.COMPTE.lstrip('@')}"
        lien = youtube.publier_short(p["images"][0], youtube.titre_short(p.get("titre", ""), p["legende"]), desc,
                                     youtube.tags_depuis(p["legende"]))
        P.dire(e, f"▶️ Short YouTube en ligne : {lien}")
    except Exception as ex:
        print(f"YouTube : {ex}")
        P.dire(e, f"⚠️ Short YouTube raté : {str(ex)[:300]}")


def commande_youtube_test():
    from . import youtube
    if not youtube.actif():
        print("Secrets YouTube absents (YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN).")
        sys.exit(1)
    print(f"✅ Connecté à la chaîne YouTube : « {youtube.chaine()['nom']} »")


def commande_tester():
    from . import gemini, instagram, sheet
    print("Gemini :", gemini.texte("Réponds juste : OK")[:20])
    print("Sheet :", "OK" if sheet.titres_sujets() is not None else "?")
    print("Instagram :", instagram.tester())


def commande_demo():
    """Carrousel d'exemple, sans Sheet ni publication (utile pour régler la DA)."""
    fiche = {
        "sujet": "La France est le pays qui a le plus de fuseaux horaires au monde",
        "couverture": "Le pays qui a le plus de fuseaux horaires n'est ni la Russie ni les USA… c'est la France",
        "faits": "- La France compte 12 fuseaux horaires, 13 avec la Terre Adélie.\n"
                 "- La Russie en compte 11, les États-Unis 11 avec leurs territoires.\n"
                 "- La métropole n'a qu'un seul fuseau horaire.\n"
                 "- Territoires : Polynésie française, Nouvelle-Calédonie, Guyane, La Réunion, Saint-Pierre-et-Miquelon…\n"
                 "- En hiver, à midi à Paris, il est 22 h à Nouméa et 1 h à Tahiti.\n"
                 "- La France possède le 2e espace maritime du monde, après les États-Unis.",
        "sources": "https://www.timeanddate.com/time/country-with-the-most-time-zones.html",
    }
    creer_carrousel(fiche, sans_mise_en_ligne=True)


COMMANDES = {
    "carrousel": commande_carrousel, "actu": commande_actu, "notifier": commande_notifier,
    "actu_carrousel": commande_actu_carrousel, "preparer": commande_preparer, "rattrapage": commande_rattrapage, "modifier": commande_modifier,
    "publier": commande_publier, "tester": commande_tester, "demo": commande_demo,
    "reel": commande_reel, "reel-test": commande_reel_test, "youtube-test": commande_youtube_test,
    "prolonger-jeton": lambda: __import__("lmf.instagram", fromlist=["x"]).prolonger_jeton(),
    "paris": lambda: __import__("lmf.paris", fromlist=["x"]).publier_du_jour(),
    "paris-test": lambda: __import__("lmf.paris", fromlist=["x"]).publier_du_jour(test=True),
    "finance": lambda: __import__("lmf.finance", fromlist=["x"]).produire(
        (sys.argv[2] if len(sys.argv) > 2 else os.environ.get("FINANCE_CRENEAU", "serie"))),
}

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd not in COMMANDES:
        print(__doc__)
        sys.exit(1)
    try:
        COMMANDES[cmd]()
    except Exception:
        traceback.print_exc()
        sys.exit(1)
