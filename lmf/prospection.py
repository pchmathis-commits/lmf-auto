"""Prospection automatique : trouve des partenaires, leur écrit, suit les réponses.

- du lundi au vendredi, 3 mails par jour (réglages dans config.py) ;
- l'adresse est cherchée sur le site officiel de chaque cible (jamais devinée) ;
- chaque mail est écrit pour la cible, avec le media kit en pièce jointe ;
- une relance au bout de 7 jours sans réponse ;
- les réponses arrivent sur Telegram avec un résumé et un brouillon :
  réponds « ok » pour l'envoyer, ou écris ce qu'il faut changer (rien ne part sans « ok »).

Lancé toutes les heures (8 h – 20 h) par l'horloge du Sheet : tâche « Prospection »
L'état (contacts, envois, réponses) est gardé dans le dépôt PRIVÉ lmf-prive (prive/prospection.json).
"""
import datetime as dt
import email
import email.utils
import html
import imaplib
import json
import os
import random
import re
import smtplib
import ssl
import sys
import time
from email.header import decode_header, make_header
from email.message import EmailMessage
from urllib.parse import urljoin, urlparse
from zoneinfo import ZoneInfo

import requests

from . import config as C
from . import gemini
from . import prive

PARIS = ZoneInfo("Europe/Paris")
RACINE = os.path.join(os.path.dirname(__file__), "..")
FICHIER_ETAT = prive.chemin("prospection.json")
NAVIGATEUR = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                            "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
              "Accept-Language": "fr-FR,fr;q=0.9"}
MESSAGERIES_PERSO = {"gmail.com", "hotmail.com", "hotmail.fr", "outlook.com", "outlook.fr", "yahoo.fr",
                     "yahoo.com", "orange.fr", "free.fr", "wanadoo.fr", "sfr.fr", "laposte.net", "icloud.com"}
BONNES = ["presse", "press", "partenariat", "partenaires", "partnership", "partner", "communication", "com",
          "marketing", "media", "medias", "influence", "relationspresse", "rp", "brand", "marque", "mecenat"]
MOYENNES = ["contact", "info", "infos", "bonjour", "hello", "accueil", "information", "direction"]
INTERDITES = ["rgpd", "dpo", "privacy", "donnees", "cnil", "recrut", "job", "emploi", "candidat", "rh", "sav",
              "noreply", "no-reply", "nepasrepondre", "webmaster", "factur", "compta", "commande", "support",
              "abuse", "postmaster", "billing", "invoice", "service-client", "serviceclient", "reservation"]
# Boîtes lues par un accueil ou un service sans lien avec la com : en tout dernier recours seulement.
FAIBLES = ["reception", "accueil", "boutique", "shop", "store", "booking", "resa", "sejour", "sejours", "groupe",
           "billetterie", "ticket", "visite", "visites", "hotel", "restaurant", "vente", "ventes", "sales", "order"]
# Jamais : boîtes techniques.
TECHNIQUES = ["bug", "dev", "tech", "it", "informatique", "helpdesk", "hotline", "admin", "web", "site", "test"]
MOTS_PAGES = ["contact", "presse", "press", "media", "partenari", "partner", "mentions", "legal",
              "qui-sommes", "about", "a-propos", "apropos", "equipe", "communication"]
CHEMINS = ["contact", "nous-contacter", "contactez-nous", "contact-us", "presse", "espace-presse", "press",
           "presse-medias", "medias", "fr/contact", "fr/presse", "mentions-legales", "fr/mentions-legales",
           "partenariats", "partenaires", "espace-pro", "professionnels", "groupes"]
RECHERCHE = {"hs": False}   # la recherche Google de Gemini est coupée pour la journée dès qu'elle échoue


# --------------------------------------------------------------------------
# État
# --------------------------------------------------------------------------
def charger():
    try:
        with open(FICHIER_ETAT, encoding="utf-8") as f:
            e = json.load(f)
    except FileNotFoundError:   # dépôt privé inaccessible : surtout ne rien envoyer (sinon on réécrirait à tout le monde)
        e = {"_absent": True}
    e.setdefault("active", True)
    e.setdefault("telegram_chat", None)
    e.setdefault("telegram_offset", 0)
    e.setdefault("telegram_messages", {})
    e.setdefault("jours_generes", [])
    e.setdefault("contacts", [])
    e.setdefault("mails_traites", [])
    e.setdefault("mails_divers", {})   # id court -> Message-ID (rien d'autre : le dépôt est public)
    e.setdefault("brouillons", {})
    e.setdefault("mails_depuis", None)
    return e


def sauver(e):
    if e.get("_absent"):
        return
    e["mails_traites"] = e["mails_traites"][-500:]
    e["jours_generes"] = e["jours_generes"][-60:]
    if len(e["mails_divers"]) > 80:
        e["mails_divers"] = dict(list(e["mails_divers"].items())[-80:])
    if len(e["telegram_messages"]) > 300:
        e["telegram_messages"] = dict(list(e["telegram_messages"].items())[-300:])
    with open(FICHIER_ETAT, "w", encoding="utf-8") as f:
        json.dump(e, f, ensure_ascii=False, indent=1)


def jour_off(jour=None):
    """Jour férié choisi par Mathis : ni envoi, ni relance, ni préparation de mails."""
    jour = jour or maintenant().date()
    return jour.isoformat() in getattr(C, "JOURS_SANS_PROSPECTION", [])


def maintenant():
    return dt.datetime.now(PARIS)


def iso(d):
    return d.isoformat(timespec="minutes")


def lire_date(s):
    return dt.datetime.fromisoformat(s)


def domaine_base(domaine):
    domaine = (domaine or "").lower().split(":")[0]
    if domaine.startswith("www."):
        domaine = domaine[4:]
    parties = domaine.split(".")
    if len(parties) >= 3 and parties[-2] in ("gouv", "co", "com", "asso", "org"):
        return ".".join(parties[-3:])
    return ".".join(parties[-2:])


def domaine_mail(adresse):
    return adresse.split("@")[-1].lower().strip(">").strip()


# --------------------------------------------------------------------------
# Telegram
# --------------------------------------------------------------------------
def tg(methode, **params):
    if not C.TELEGRAM_TOKEN:
        return None
    try:
        r = requests.post(f"https://api.telegram.org/bot{C.TELEGRAM_TOKEN}/{methode}", json=params, timeout=40)
        return r.json()
    except Exception as ex:
        print(f"Telegram : {type(ex).__name__}")
        return None


def dire(e, texte, lien=None, boutons=None):
    """Envoie un message Telegram ; `lien` = (id_contact, type) pour savoir à quoi il répond ;
    `boutons` = [(libellé, données), …] affichés sous le message."""
    if not e.get("telegram_chat"):
        print("(Telegram pas encore relié)")
        return None
    extra = {"reply_markup": {"inline_keyboard": [[{"text": t, "callback_data": d} for t, d in boutons]]}} if boutons else {}
    rep = tg("sendMessage", chat_id=e["telegram_chat"], text=texte[:4000], disable_web_page_preview=True, **extra)
    if rep and rep.get("ok") and lien:
        e["telegram_messages"][str(rep["result"]["message_id"])] = {"contact": lien[0], "type": lien[1]}
    return rep


def contact(e, cid):
    return next((c for c in e["contacts"] if c["id"] == cid), None)


def _mises_a_jour(e):
    """Messages Telegram à traiter. Depuis l'étape 6, c'est le Sheet (horloge, toutes les 5 min) qui lit Telegram
    et nous transmet la file ; sinon on lit Telegram directement."""
    if C.SHEET_URL and C.SHEET_SECRET:
        try:
            from . import sheet
            file = sheet.appel("tgInbox")
            if file is not None:
                return file
        except Exception as ex:
            print(f"File Telegram du Sheet indisponible ({ex}), lecture directe.")
    rep = tg("getUpdates", offset=e["telegram_offset"] + 1, timeout=0)
    if not rep or not rep.get("ok"):
        return []
    for u in rep["result"]:
        e["telegram_offset"] = max(e["telegram_offset"], u["update_id"])
    return rep["result"]


def _action_synthetique(e, u):
    """Boutons des aperçus de prospection, relayés par le Sheet."""
    if "bouton" in u:
        action, _, cid = u["bouton"].partition(":")
        c = contact(e, cid)
        if c and action == "ps":
            if c["statut"] == "planifié":
                c["statut"] = "annulé"
            else:
                dire(e, f"Trop tard, le mail à {c['organisation']} est déjà parti.")
        return True
    if "modif_prospect" in u:
        c = contact(e, u["modif_prospect"])
        if c:
            traiter_consigne(e, c, "apercu", "modif : " + u.get("texte", ""))
        return True
    return False


def lire_telegram(e):
    for u in _mises_a_jour(e):
        try:
            if _action_synthetique(e, u):
                continue
        except Exception as ex:
            dire(e, f"⚠️ Problème : {ex}")
            continue
        m = u.get("message")
        if not m or "text" not in m:
            continue
        chat = m["chat"]["id"]
        texte = m["text"].strip()
        if not e["telegram_chat"]:
            e["telegram_chat"] = chat
            dire(e, "✅ C'est relié ! Ici tu recevras :\n• l'aperçu de chaque mail avant envoi (réponds « stop » "
                    "à un aperçu pour l'annuler) ;\n• les réponses des contacts, avec un brouillon : réponds « ok » "
                    "pour l'envoyer, ou écris ce qu'il faut changer : rien ne part sans « ok ».\n\n"
                    "Commandes : /liste, /pause, /reprise")
            continue
        if chat != e["telegram_chat"]:
            continue  # quelqu'un d'autre : on ignore
        bas = texte.lower()
        if bas.startswith("/liste"):
            dire(e, resume_semaine(e))
            continue
        if bas.startswith("/pause"):
            e["active"] = False
            dire(e, "⏸ Prospection en pause : plus aucun nouveau mail (les réponses restent suivies). /reprise pour relancer.")
            continue
        if bas.startswith("/reprise"):
            e["active"] = True
            dire(e, "▶️ Prospection relancée.")
            continue
        cible = m.get("reply_to_message")
        lien = e["telegram_messages"].get(str(cible["message_id"])) if cible else None
        if lien and lien["type"] == "mail":
            try:
                traiter_mail(e, lien["contact"], texte)
            except Exception as ex:
                dire(e, f"⚠️ Problème : {ex}")
            continue
        if not lien:
            continue   # pas un message de prospection (ex. une consigne de modification de post) : on se tait
        c = contact(e, lien["contact"])
        if not c:
            continue
        try:
            traiter_consigne(e, c, lien["type"], texte)
        except Exception as ex:
            dire(e, f"⚠️ Problème : {ex}")


def traiter_consigne(e, c, type_, texte):
    bas = texte.lower().strip(" .!")
    if type_ == "apercu":
        if bas in ("stop", "annule", "annuler", "non", "supprime", "supprimer"):
            if c["statut"] == "planifié":
                c["statut"] = "annulé"
                dire(e, f"🗑 Annulé : {c['organisation']}")
            elif c["statut"] == "annulé":
                pass  # déjà annulé (stop envoyé deux fois)
            else:
                dire(e, f"Trop tard, le mail à {c['organisation']} est déjà parti.")
        elif bas.startswith("modif"):
            if c["statut"] != "planifié":
                dire(e, "Trop tard, il est déjà parti.")
                return
            m = rediger(c, c.get("contexte", ""), consigne=texte.split(":", 1)[-1].strip())
            c["objet"], c["corps"] = m["objet"], m["corps"]
            envoyer_apercu(e, c)
        else:
            dire(e, "Pour un aperçu : « stop » pour annuler, ou « modif : ta consigne » pour le réécrire.")
        return
    # type "reponse" : un contact nous a répondu
    if bas in ("ok", "oui", "go", "envoie", "envoyer", "valide"):
        corps = c.get("brouillon")
        if not corps:
            dire(e, "Je n'ai plus de brouillon pour ce contact, écris ta réponse.")
            return
    else:
        # Sécurité : rien ne part sans « ok ». Le texte de Mathis (consigne OU réponse rédigée) donne un brouillon.
        consigne = texte.split(":", 1)[-1].strip() if bas.startswith("modif") else texte
        b = brouillon_reponse(c, c.get("derniere_reponse", ""),
                              consigne="Voici ce que Mathis veut dire ou changer (consigne, ou réponse à remettre au propre "
                                       "sans en changer le sens) : " + consigne)
        c["brouillon"] = b["brouillon"]
        dire(e, f"✍️ Brouillon pour {c['organisation']} (rien n'est parti) :\n\n{b['brouillon']}\n\n"
                "👉 « ok » pour l'envoyer, sinon écris ce qu'il faut changer.", (c["id"], "reponse"))
        return
    envoyer_reponse(c, corps)
    c["brouillon"] = None
    c.pop("derniere_reponse", None)  # on ne garde pas leurs messages dans le suivi
    c["statut"] = "en discussion"
    dire(e, f"✅ Réponse envoyée à {c['organisation']} ({c['repondre_a']}).")


def resume_semaine(e):
    debut = maintenant() - dt.timedelta(days=7)
    recents = [c for c in e["contacts"] if lire_date(c["cree_le"]) >= debut]
    lignes = [f"📊 7 derniers jours : {len(recents)} contacts"]
    for c in recents[-20:]:
        lignes.append(f"• {c['organisation']} — {c['statut']}")
    enc = [c for c in e["contacts"] if c["statut"] in ("répondu", "en discussion")]
    if enc:
        lignes.append("\n💬 En discussion : " + ", ".join(c["organisation"] for c in enc[-10:]))
    if not e["active"]:
        lignes.append("\n⏸ (en pause)")
    return "\n".join(lignes)


# --------------------------------------------------------------------------
# Mails (Zimbra : SMTP pour envoyer, IMAP pour lire)
# --------------------------------------------------------------------------
def _smtp():
    ctx = ssl.create_default_context()
    try:
        s = smtplib.SMTP_SSL(C.MAIL_SERVEUR, 465, context=ctx, timeout=60)
    except (OSError, smtplib.SMTPException):
        s = smtplib.SMTP(C.MAIL_SERVEUR, 587, timeout=60)
        s.starttls(context=ctx)
    s.login(C.MAIL_UTILISATEUR, C.MAIL_MOT_DE_PASSE)
    return s


def _ranger_dans_envoyes(msg):
    try:
        im = imaplib.IMAP4_SSL(C.MAIL_SERVEUR, 993)
        im.login(C.MAIL_UTILISATEUR, C.MAIL_MOT_DE_PASSE)
        for dossier in ("Sent", "Envoyés", "INBOX.Sent", "Sent Items"):
            typ, _ = im.append(f'"{dossier}"', "\\Seen", imaplib.Time2Internaldate(time.time()), msg.as_bytes())
            if typ == "OK":
                break
        im.logout()
    except Exception as ex:
        print(f"Copie dans « Envoyés » impossible : {ex}")


def envoyer(dest, objet, corps, piece_jointe=False, en_reponse_a=None, references=None, expediteur=None):
    def _ligne(x):   # un en-tête ne doit contenir aucun retour à la ligne (objets et References repliés sur plusieurs lignes)
        return " ".join(str(x).split()) if x else x
    objet, dest = _ligne(objet), _ligne(dest)
    en_reponse_a, references = _ligne(en_reponse_a), _ligne(references)
    msg = EmailMessage()
    msg["From"] = email.utils.formataddr((expediteur or C.EXPEDITEUR_NOM, C.MAIL_UTILISATEUR))
    msg["To"] = dest
    msg["Subject"] = objet
    msg["Date"] = email.utils.formatdate(localtime=True)
    msg["Message-ID"] = email.utils.make_msgid(domain=domaine_mail(C.MAIL_UTILISATEUR))
    if en_reponse_a:
        msg["In-Reply-To"] = en_reponse_a
        msg["References"] = " ".join(x for x in [references, en_reponse_a] if x)
    msg.set_content(corps)
    if piece_jointe and os.path.exists(C.MEDIA_KIT):
        with open(C.MEDIA_KIT, "rb") as f:
            msg.add_attachment(f.read(), maintype="application", subtype="pdf",
                               filename="Media Kit – Le Média Français.pdf")
    s = _smtp()
    s.send_message(msg)
    s.quit()
    _ranger_dans_envoyes(msg)
    return msg["Message-ID"]


def envoyer_reponse(c, corps):
    objet = c.get("objet_reponse") or c["objet"]
    if not objet.lower().startswith("re"):
        objet = "Re: " + objet
    kit = (not c.get("kit_envoye") and "parts de votre société" not in corps   # pas de media kit sur une proposition media for equity
           and c.get("famille") not in ("com", "equity"))                                     # ni sur l'offre « com IA »
    mid = envoyer(c["repondre_a"], objet, corps, piece_jointe=kit, en_reponse_a=c.get("reponse_id"),
                  references=c.get("message_id"), expediteur=_expediteur(c))
    c["kit_envoye"] = bool(c.get("kit_envoye") or kit)
    c.setdefault("echanges", []).append({"le": iso(maintenant()), "sens": "envoyé", "id": mid})


def _decoder(valeur):
    try:
        return str(make_header(decode_header(valeur or "")))
    except Exception:
        return valeur or ""


def _texte(msg):
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain" and "attachment" not in str(part.get("Content-Disposition")):
                return part.get_payload(decode=True).decode(part.get_content_charset() or "utf-8", "replace")
        for part in msg.walk():
            if part.get_content_type() == "text/html":
                brut = part.get_payload(decode=True).decode(part.get_content_charset() or "utf-8", "replace")
                return html.unescape(re.sub(r"<[^>]+>", " ", brut))
        return ""
    brut = msg.get_payload(decode=True) or b""
    t = brut.decode(msg.get_content_charset() or "utf-8", "replace")
    return html.unescape(re.sub(r"<[^>]+>", " ", t)) if msg.get_content_type() == "text/html" else t


def _sans_citation(t):
    lignes = []
    for l in t.splitlines():
        if re.match(r"^\s*>", l):
            continue
        if re.match(r"^\s*(Le .{1,120} a écrit|On .{1,120} wrote|-----\s*Original|De\s*:|From\s*:)", l):
            break
        lignes.append(l)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lignes)).strip()


def lire_reponses(e):
    envoyes = [c for c in e["contacts"] if c.get("message_id")]
    if not e["mails_depuis"]:
        e["mails_depuis"] = iso(maintenant())  # on ne remonte pas les vieux mails à l'activation
    depuis_activation = lire_date(e["mails_depuis"])
    par_id = {}
    for c in envoyes:
        par_id[c["message_id"]] = c
        if c.get("relance_id"):
            par_id[c["relance_id"]] = c
        for x in c.get("echanges", []):
            par_id[x["id"]] = c
    im = imaplib.IMAP4_SSL(C.MAIL_SERVEUR, 993)
    im.login(C.MAIL_UTILISATEUR, C.MAIL_MOT_DE_PASSE)
    im.select("INBOX", readonly=True)
    depuis = (maintenant() - dt.timedelta(days=12)).strftime("%d-%b-%Y")
    typ, data = im.search(None, f'(SINCE "{depuis}")')
    for num in (data[0].split() if typ == "OK" else [])[-200:]:
        typ, brut = im.fetch(num, "(BODY.PEEK[])")
        if typ != "OK" or not brut or not isinstance(brut[0], tuple):
            continue
        msg = email.message_from_bytes(brut[0][1])
        mid = (msg.get("Message-ID") or "").strip()
        if not mid or mid in e["mails_traites"]:
            continue
        e["mails_traites"].append(mid)
        exp = email.utils.parseaddr(msg.get("From", ""))[1].lower()
        if exp == C.MAIL_UTILISATEUR.lower():
            continue
        refs = (msg.get("In-Reply-To", "") + " " + msg.get("References", "")).split()
        corps = _texte(msg)
        c = next((par_id[r] for r in refs if r in par_id), None)
        # rebond (adresse qui n'existe pas)
        if re.search(r"mailer-daemon|postmaster", exp) or "delivery status notification" in msg.get("Subject", "").lower():
            c = c or next((x for x in envoyes if x["email"].lower() in corps.lower()), None)
            if c and c["statut"] in ("envoyé", "relancé"):
                c["statut"] = "adresse invalide"
                dire(e, f"↩️ Adresse invalide pour {c['organisation']} ({c['email']}). Je passe à d'autres cibles.")
            continue
        if not c:
            c = next((x for x in envoyes if x["email"].lower() == exp), None)
        if not c:
            d = domaine_base(domaine_mail(exp))
            if d not in {domaine_base(x) for x in MESSAGERIES_PERSO}:
                c = next((x for x in reversed(envoyes) if domaine_base(domaine_mail(x["email"])) == d), None)
        if not c:
            try:
                quand = email.utils.parsedate_to_datetime(msg.get("Date"))
            except Exception:
                quand = None
            if quand and quand.tzinfo and quand < depuis_activation:
                continue
            signaler_mail(e, msg, exp, mid, corps)
            continue
        objet = _decoder(msg.get("Subject"))
        auto = (msg.get("Auto-Submitted", "no").lower() != "no" or msg.get("X-Autoreply") or msg.get("X-Autorespond")
                or re.search(r"absence|out of office|automatic reply|réponse automatique|autoreply|congés", objet, re.I))
        if auto:
            continue  # message d'absence : on ne compte pas comme une réponse
        texte = _sans_citation(corps)[:3000]
        c["repondre_a"] = exp
        c["reponse_id"] = mid
        c["objet_reponse"] = objet
        c["derniere_reponse"] = texte
        c.setdefault("echanges", []).append({"le": iso(maintenant()), "sens": "reçu", "id": mid})
        if re.fullmatch(r"\W*stop\W*", texte.strip().split("\n")[0], re.I):
            c["statut"] = "stop"
            dire(e, f"🚫 {c['organisation']} a répondu STOP : plus aucun mail ne leur sera envoyé.")
            continue
        c["statut"] = "répondu" if c["statut"] != "en discussion" else c["statut"]
        try:
            b = brouillon_reponse(c, texte)
        except Exception as ex:
            b = {"resume": "(résumé indisponible)", "brouillon": None}
            print(type(ex).__name__)
        c["brouillon"] = b.get("brouillon")
        message = (f"📩 {c['organisation']} a répondu ({exp})\n\n🧭 {b.get('resume', '')}\n\n"
                   f"— Leur message —\n{texte[:1500]}\n\n")
        if c["brouillon"]:
            message += (f"✍️ Brouillon de réponse :\n\n{c['brouillon']}\n\n"
                        "👉 Réponds à CE message : « ok » pour l'envoyer, ou écris ce qu'il faut changer. "
                        "Rien ne part sans « ok ».")
        else:
            message += "👉 Réponds à CE message avec ce que tu veux dire : je te montre le mail avant, rien ne part sans « ok »."
        dire(e, message, (c["id"], "reponse"))
    im.logout()


def _est_masse(msg, exp):
    """Newsletters, notifications, pubs, spams : pas de message Telegram."""
    if msg.get("List-Unsubscribe") or msg.get("List-Id"):
        return True
    if (msg.get("Precedence", "").lower() in ("bulk", "list", "junk")
            or msg.get("X-Spam-Flag", "").lower() == "yes"
            or msg.get("Auto-Submitted", "no").lower() != "no"):
        return True
    return bool(re.search(r"no-?reply|ne-?pas-?repondre|newsletter|notification|mailer|news@|marketing@|"
                          r"bounce|alert|digest", exp))


def signaler_mail(e, msg, exp, mid, corps):
    if _est_masse(msg, exp):
        return
    nom = email.utils.parseaddr(msg.get("From", ""))[0] or exp
    objet = _decoder(msg.get("Subject"))
    apercu = re.sub(r"\s+", " ", _sans_citation(corps)).strip()[:500]
    cle = f"m{random.randint(10000, 99999)}"
    e["mails_divers"][cle] = mid
    dire(e, f"✉️ Nouveau mail de {nom} <{exp}>\nObjet : {objet}\n\n{apercu}\n\n"
            "👉 Réponds à CE message : « brouillon », ou écris ce que tu veux répondre. Je te montre le mail avant, rien ne part sans « ok ».",
         (cle, "mail"))


def _relire_mail(mid):
    im = imaplib.IMAP4_SSL(C.MAIL_SERVEUR, 993)
    im.login(C.MAIL_UTILISATEUR, C.MAIL_MOT_DE_PASSE)
    im.select("INBOX", readonly=True)
    typ, data = im.search(None, f'(HEADER Message-ID "{mid}")')
    msg = None
    if typ == "OK" and data[0]:
        typ, brut = im.fetch(data[0].split()[-1], "(BODY.PEEK[])")
        if typ == "OK" and brut and isinstance(brut[0], tuple):
            msg = email.message_from_bytes(brut[0][1])
    im.logout()
    if not msg:
        raise RuntimeError("mail introuvable dans la boîte (supprimé ou déplacé ?)")
    return msg


def traiter_mail(e, cle, texte):
    mid = e["mails_divers"].get(cle)
    if not mid:
        dire(e, "Je ne retrouve plus ce mail.")
        return
    msg = _relire_mail(mid)
    exp = email.utils.parseaddr(msg.get("From", ""))[1]
    objet = _decoder(msg.get("Subject"))
    bas = texte.lower().strip(" .!")
    if bas not in ("ok", "oui", "go", "envoie", "envoyer", "valide"):
        # Sécurité : rien ne part sans « ok ». Tout autre texte (consigne ou réponse rédigée) donne un brouillon.
        if bas.startswith("brouillon") or bas.startswith("modif"):
            consigne = texte.split(":", 1)[-1].strip() if ":" in texte else ""
        else:
            consigne = ("voici ce que Mathis veut dire ou changer (consigne, ou réponse à remettre au propre "
                        "sans en changer le sens) : " + texte)
        if e["brouillons"].get(cle):
            consigne += "\nBrouillon précédent à reprendre : " + e["brouillons"][cle][:1500]
        prompt = f"""Mathis Pouchol, fondateur du Média Français (média Instagram de 210 000 abonnés sur l'histoire et le
patrimoine français), a reçu ce mail de {exp} (objet : {objet}) :
\"\"\"{_sans_citation(_texte(msg))[:3000]}\"\"\"

Informations utiles si c'est une demande de partenariat :
{C.CHIFFRES}

Écris sa réponse : précise, courtoise, 30 à 140 mots ; s'il manque une information, pose la question au lieu d'inventer.
Termine par « Bien cordialement, » puis :
{C.SIGNATURE}
{REGLES_STYLE}
{('Consigne de Mathis : ' + consigne) if consigne else ''}
Réponds en JSON : {{"brouillon": "..."}}"""
        b = gemini.json_(prompt, temperature=0.5)["brouillon"]
        e["brouillons"][cle] = b
        dire(e, f"✍️ Brouillon pour {exp} (rien n'est parti) :\n\n{b}\n\n"
                "👉 « ok » pour l'envoyer, sinon écris ce qu'il faut changer.", (cle, "mail"))
        return
    corps = e["brouillons"].get(cle)
    if not corps:
        dire(e, "Pas de brouillon pour ce mail : écris ce que tu veux répondre, je te prépare un brouillon.")
        return
    if not objet.lower().startswith("re"):
        objet = "Re: " + objet
    envoyer(exp, objet, corps, en_reponse_a=mid, references=msg.get("References"))
    e["brouillons"].pop(cle, None)
    dire(e, f"✅ Réponse envoyée à {exp}.")


# --------------------------------------------------------------------------
# Recherche des cibles et des adresses
# --------------------------------------------------------------------------
def deja_vus(e):
    noms = [x.lower() for x in C.EXCLUS] + [c["organisation"].lower() for c in e["contacts"]]
    domaines = {domaine_base(urlparse(c["site"]).netloc) for c in e["contacts"] if c.get("site")}
    return noms, domaines


def quotas_du_jour():
    n_terr = round(C.MAILS_PAR_JOUR * getattr(C, "PART_TERRITOIRES", 0))
    reste = C.MAILS_PAR_JOUR - n_terr
    n_t = round(reste * C.PART_TOURISME)
    return {"territoire": n_terr, "tourisme": n_t, "industrie": reste - n_t}


# ---------------------------------------------------------------------------
# Liste des exposants du MIF Expo 2026 : prioritaire tant qu'il en reste
# ---------------------------------------------------------------------------
MIF_URL = ("https://www.mifexpo.fr/wp-admin/admin-ajax.php?lang=fr&action=ajax_search_exposants&pavillon_id=NaN"
           "&region_id=NaN&secteur_id=NaN&salon_id=952944&actionsearch=true")
MIF_POIDS = {"80": 3, "92": 3, "95": 3, "96": 3, "98": 3, "97": 2, "62": 3, "68": 3, "69": 4, "66": 2, "67": 1,
             "38": 1, "48": 2, "108": 4, "93": 2, "94": 1, "103": 1, "72": 1}
MIF_MOTS = re.compile(r"knife|knives|couteau|coutell|watch|horlog|pipe|whisk|rum\b|beer|bière|brasser|cognac|calvados|"
                      r"spirit|distill|moto|bike|vélo|velo|outdoor|hunting|chasse|navy|marine|military|militaire|"
                      r"aviation|guitar|billiard|leather|cuir|boots|bottes|béret|beret|\bhat|chapeau|denim|jeans|"
                      r"tourism|tourist|attractivit", re.I)
MIF_EXCLUS = re.compile(r"women|baby|bébé|child|enfant|lingerie|makeup", re.I)


def cibles_mif(e):
    """Exposants du MIF Expo 2026 qui parlent à notre public, du plus pertinent au moins pertinent.
    La liste est téléchargée une fois puis gardée dans le suivi (data/prospection.json)."""
    if e.get("cibles_mif"):
        return e["cibles_mif"]
    # Liste figée (relevée le 21/11 : depuis la fin du salon, le site du MIF n'affiche plus les sites web des
    # exposants, et il bloque souvent les serveurs de GitHub) : 260 exposants, du plus pertinent au moins pertinent.
    fige = os.path.join(RACINE, "data", "mif_exposants.json")
    heritage = os.path.join(RACINE, "data", "marques_heritage.json")
    groupes = os.path.join(RACINE, "data", "marques_mif_groupes.json")
    if os.path.exists(fige):
        with open(fige, encoding="utf-8") as f:
            liste = json.load(f)
        # Marques patrimoine / outdoor / horlogerie (audit du 28/11) : contactées en premier
        if os.path.exists(heritage):
            with open(heritage, encoding="utf-8") as f:
                liste = json.load(f) + liste
        # Semaine du 08/12 : grands groupes français et marques qui fabriquent en France, en alternance, encore avant
        grands = os.path.join(RACINE, "data", "grands_groupes.json")
        a = json.load(open(grands, encoding="utf-8")) if os.path.exists(grands) else []
        b = json.load(open(groupes, encoding="utf-8")) if os.path.exists(groupes) else []
        melange = [x for paire in zip(a, b) for x in paire] + a[len(b):] + b[len(a):]
        liste = melange + liste
        print(f"Liste MIF Expo + marques patrimoine (figée) : {len(liste)} cibles")
        return liste
    page = requests.get(MIF_URL, headers=NAVIGATEUR, timeout=60).text
    liste = []
    for bloc in re.split(r'(?=<div data-exposantid=)', page)[1:]:
        nom = html.unescape((re.search(r'data-name="([^"]*)"', bloc) or [None, ""])[1]).strip()
        site = (re.search(r'class="exposants-site">\s*<a href="([^"]+)"', bloc) or [None, ""])[1].strip()
        produits = html.unescape((re.search(r'data-produits="([^"]*)"', bloc) or [None, ""])[1])
        desc = html.unescape((re.search(r'data-produits-desc="([^"]*)"', bloc) or [None, ""])[1])
        secteurs = re.findall(r"##(\d+)##", (re.search(r'data-secteurs="([^"]*)"', bloc) or [None, ""])[1])
        if not nom or not re.match(r"^https?://(www\.)?[a-z0-9-]+(\.[a-z0-9-]+)*\.[a-z]{2,}(/|$)", site, re.I):
            continue
        note = sum(MIF_POIDS.get(x, 0) for x in secteurs) + (4 if MIF_MOTS.search(produits + " " + desc) else 0) \
            - (4 if MIF_EXCLUS.search(produits) else 0)
        if note >= 5:
            liste.append({"organisation": nom.title() if nom.isupper() else nom, "site": site, "note": note,
                          "type": "marque exposante au MIF Expo 2026", "famille": "mif",
                          "idee": f"Marque exposante au MIF Expo 2026 (salon du Made in France, Paris). Produits : {produits[:200]}"})
    liste.sort(key=lambda x: -x["note"])
    if liste:
        e["cibles_mif"] = liste
    print(f"Liste MIF Expo : {len(liste)} exposants retenus")
    return liste


def prochaines_cibles_mif(e, nb):
    noms, domaines = deja_vus(e)
    domaines |= set(e.get("mif_essayes", []))   # exposants déjà explorés sans adresse fiable : on ne les retente pas
    exclus = [x.lower() for x in C.EXCLUS]
    choisies = []
    for c in cibles_mif(e):
        d = domaine_base(urlparse(c["site"]).netloc)
        nom = c["organisation"].lower()
        if d in domaines or nom in noms or any(x in nom or nom in x for x in exclus):
            continue
        choisies.append(dict(c))
        if len(choisies) >= nb:
            break
    return choisies


def proposer_cibles(e, nb=20):
    jour = maintenant().toordinal()
    tour = [C.CATEGORIES_TOURISME[(jour * 3 + i) % len(C.CATEGORIES_TOURISME)] for i in range(3)]
    indu = [C.CATEGORIES_INDUSTRIE[(jour * 2 + i) % len(C.CATEGORIES_INDUSTRIE)] for i in range(2)]
    nb_t = round(nb * 0.6)
    noms, _ = deja_vus(e)
    prompt = f"""Tu aides le média Instagram « Le Média Français » (histoire, patrimoine, savoir-faire et marques
françaises ; 210 000 abonnés, plus de 70 % de 18-34 ans, 75 % d'hommes) à trouver des partenaires qui paient
des posts sponsorisés ou des campagnes.

Propose {nb} organisations françaises différentes :
- {nb_t} dans le TOURISME et le PATRIMOINE, réparties entre :
{chr(10).join('  - ' + x for x in tour)}
- {nb - nb_t} dans l'INDUSTRIE, réparties entre :
{chr(10).join('  - ' + x for x in indu)}

Règles :
- organisations qui existent vraiment, actives aujourd'hui, avec un site officiel et un budget communication ;
- EN PRIORITÉ celles qui travaillent déjà avec des créateurs de contenu ou des médias Instagram (posts sponsorisés,
  campagnes d'influence, accueils d'influenceurs, offices de tourisme qui invitent des créateurs) : ce sont
  elles qui répondent ;
- pas de musée national, d'association, de festival culturel ni de maison d'édition ;
- privilégie les tailles moyennes et les acteurs régionaux (plus de chances de réponse) aux géants mondiaux ;
- évite toute organisation en difficulté financière connue, controversée, politique ou religieuse ;
- n'en propose AUCUNE de cette liste (déjà contactées) : {', '.join(sorted(set(noms)))[:3500]}

Réponds en JSON : {{"cibles": [{{"organisation": "...", "famille": "tourisme ou industrie", "type": "...",
"site": "https://... (page d'accueil officielle)",
"idee": "une idée de contenu en une phrase qui ferait le lien entre eux et l'histoire de France"}}]}}"""
    r = gemini.json_(prompt, temperature=0.9)
    cibles = r.get("cibles", [])
    for c in cibles:
        c["famille"] = "industrie" if "indus" in str(c.get("famille", "")).lower() else "tourisme"
    return cibles


TYPES_TERRITOIRES = [   # 3 différents chaque jour, en rotation
    "office de tourisme d'une petite ou moyenne ville française (moins de 50 000 habitants) au riche patrimoine",
    "mairie d'une petite ville ou d'un village de caractère (moins de 30 000 habitants) : Plus Beaux Villages de France, Petites Cités de Caractère, villes d'art et d'histoire",
    "communauté de communes ou communauté d'agglomération qui fait la promotion touristique de son territoire",
    "parc naturel régional",
    "Grand Site de France ou site touristique majeur géré par une collectivité ou un syndicat mixte",
    "agence d'attractivité ou comité départemental du tourisme",
    "office de tourisme d'une grande ville ou d'une ville moyenne (50 000 à 300 000 habitants)",
    "station touristique (mer, montagne, thermale) gérée par une commune ou un office de tourisme",
]


def proposer_territoires(e, nb=20):
    """Villes, offices de tourisme, intercommunalités, parcs… (cible du 14/12)."""
    jour = maintenant().toordinal()
    types = [TYPES_TERRITOIRES[(jour * 3 + i) % len(TYPES_TERRITOIRES)] for i in range(3)]
    noms, _ = deja_vus(e)
    prompt = f"""Le média Instagram « Le Média Français » (histoire et patrimoine de la France ; 210 000 abonnés) cherche
des territoires français à mettre en avant : villes, villages, offices de tourisme, collectivités.

Propose {nb} organisations françaises différentes, réparties entre :
{chr(10).join('- ' + x for x in types)}

Règles :
- organisations publiques ou parapubliques qui existent vraiment, avec un site officiel (le vrai domaine) ;
- partout en France métropolitaine et outre-mer, varie les régions ;
- privilégie les petites et moyennes villes, les villages de caractère et les territoires qui ont une histoire forte ;
- n'en propose AUCUNE de cette liste (déjà contactées) : {', '.join(sorted(set(noms)))[:3500]}

Réponds en JSON : {{"cibles": [{{"organisation": "...", "type": "...", "commune": "ville principale",
"population": nombre d'habitants de la commune (entier) ou null pour un parc, un département, une intercommunalité,
"site": "https://... (page d'accueil officielle)",
"idee": "ce qui rend ce territoire intéressant pour l'histoire de France, en une phrase"}}]}}"""
    try:
        r = gemini.json_(prompt, temperature=0.9, recherche=True)
    except Exception as ex:
        print(f"Territoires avec recherche ratés : {ex}")
        r = gemini.json_(prompt, temperature=0.9)
    cibles = r.get("cibles", [])
    for c in cibles:
        c["famille"] = "territoire"
        try:
            c["population"] = int(c.get("population")) if c.get("population") not in (None, "", "null") else None
        except (TypeError, ValueError):
            c["population"] = None
    return cibles


def _cfemail(code):
    try:
        k = int(code[:2], 16)
        return "".join(chr(int(code[i:i + 2], 16) ^ k) for i in range(2, len(code), 2))
    except ValueError:
        return ""


def _emails(html_brut):
    trouves = set()
    for code in re.findall(r'data-cfemail="([0-9a-fA-F]+)"', html_brut):
        trouves.add(_cfemail(code))
    t = html.unescape(html_brut)
    t = re.sub(r"\s*[\[\(\{]\s*(at|arobase)\s*[\]\)\}]\s*", "@", t, flags=re.I)
    t = re.sub(r"\s*[\[\(\{]\s*(dot|point)\s*[\]\)\}]\s*", ".", t, flags=re.I)
    for m in re.findall(r"mailto:([^\"'?>\s]+)", t, flags=re.I):
        trouves.add(m)
    for m in re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", t):
        trouves.add(m)
    propres = set()
    for a in trouves:
        a = re.sub(r"^(\\?u003[ce]|\\?x3[ce]|%3[ce]|3e|3c)+", "", a.strip(), flags=re.I)
        a = a.strip().strip(".").lower()
        if re.search(r"\.(png|jpe?g|gif|svg|webp|css|js)$", a) or "example" in a or "sentry" in a:
            continue
        if re.fullmatch(r"[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}", a):
            propres.add(a)
    return propres


def _texte_page(html_brut):
    t = re.sub(r"(?is)<(script|style|noscript|svg).*?</\1>", " ", html_brut)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


def _nominative(adresse):
    """prenom.nom@, p.nom@, prenom-nom@ : une vraie personne."""
    brut = adresse.split("@")[0].lower()
    return bool(re.fullmatch(r"[a-zà-ÿ]{1,20}[._-][a-zà-ÿ]{2,25}", brut)) and not any(
        x in brut.replace(".", "").replace("-", "").replace("_", "") for x in BONNES + MOYENNES + FAIBLES)


def _note(adresse):
    """5 = personne de la com (voir trouver_adresse), 4 = personne nommée, 3 = com/presse/marketing,
    2 = contact@/info@, 1 = autre, 0 = accueil/boutique/réservation, -1 = jamais."""
    brut = adresse.split("@")[0].lower()
    local = brut.replace(".", "").replace("-", "").replace("_", "")
    if any(x in local for x in INTERDITES) or any(re.match(rf"{x}(\b|[._-]|\d|$)", brut) for x in TECHNIQUES):
        return -1
    if any(local.startswith(x) or x in local for x in BONNES if len(x) > 3) or local in ("rp", "com"):
        return 3
    if _nominative(adresse):
        return 4
    if any(local.startswith(x) for x in FAIBLES):
        return 0
    if any(x in local for x in MOYENNES):
        return 2
    return 1


def _mx_ok(domaine):
    try:
        import dns.resolver
        return bool(dns.resolver.resolve(domaine, "MX", lifetime=10))
    except ImportError:
        return True
    except Exception:
        return False


def explorer_site(site):
    """Renvoie (adresses trouvées avec leur contexte, texte du site)."""
    if not site.startswith("http"):
        site = "https://" + site
    base = domaine_base(urlparse(site).netloc)
    vues, a_voir, textes, adresses = set(), [site], [], {}
    try:
        r = requests.get(site, headers=NAVIGATEUR, timeout=20)
        accueil = r.text
        site = r.url
    except requests.RequestException:
        return {}, ""
    liens = re.findall(r'<a[^>]+href="([^"#]+)"[^>]*>(.*?)</a>', accueil, flags=re.I | re.S)
    for href, txt in liens:
        cible = urljoin(site, href)
        etiquette = (href + " " + _texte_page(txt)).lower()
        if domaine_base(urlparse(cible).netloc) == base and any(m in etiquette for m in MOTS_PAGES):
            a_voir.append(cible)
    a_voir += [urljoin(site, "/" + ch) for ch in CHEMINS]
    try:  # plan du site : on y repère les pages contact / presse
        plan = requests.get(urljoin(site, "/sitemap.xml"), headers=NAVIGATEUR, timeout=8).text
        a_voir[1:1] = [u for u in re.findall(r"<loc>([^<]+)</loc>", plan)
                       if any(m in u.lower() for m in ("contact", "presse", "press", "partenai"))][:4]
    except requests.RequestException:
        pass
    pages = 0
    for url in a_voir:
        if url in vues or pages >= 9:
            continue
        vues.add(url)
        try:
            contenu = accueil if url == a_voir[0] else requests.get(url, headers=NAVIGATEUR, timeout=10).text
        except requests.RequestException:
            continue
        pages += 1
        texte = _texte_page(contenu)
        if url == a_voir[0] or len(textes) < 3:
            textes.append(texte[:2500])
        for a in _emails(contenu):
            d = domaine_base(domaine_mail(a))
            if d != base and base.split(".")[0] not in d and d.split(".")[0] not in base:
                continue  # adresse d'un autre site (agence, hébergeur…)
            i = texte.lower().find(a)
            ctx = texte[max(0, i - 300): i + 100] if i >= 0 else ""
            adresses.setdefault(a, ctx)
    return adresses, "\n\n".join(textes)[:6000]


def trouver_adresse(cible):
    adresses, texte = explorer_site(cible["site"])
    def note(a):
        n = _note(a)
        ctx = (adresses.get(a) or "").lower()
        local = a.split("@")[0]
        # une personne nommée, responsable com / marketing / presse / partenariats : c'est elle qu'on veut joindre
        if n >= 0 and _nominative(a) and re.search(r"communication|marketing|presse|press|partenariat|relations|"
                                                   r"influence|brand|digital|réseaux sociaux|social media", ctx):
            return 5
        if n == 4 and re.search(r"comptab|factur|recrut|ressources humaines|\brh\b|juridique|achat|logistique|sav", ctx):
            return 1  # une personne, mais pas du bon service
        return n
    notees = sorted(((note(a), a) for a in adresses), reverse=True)
    notees = [(n, a) for n, a in notees if n >= 0 and _mx_ok(domaine_mail(a))]
    # Bonne adresse sur le site (une personne, ou com/presse/marketing) : on la prend.
    if notees and notees[0][0] >= 3:
        a = notees[0][1]
        return a, adresses[a], texte
    # Sinon (seulement contact@, accueil@…), on cherche d'abord la personne de la com ; contact@ reste en secours.
    secours = (notees[0][1], adresses[notees[0][1]], texte) if notees else None
    # Dernier essai : recherche Google via Gemini, acceptée seulement si l'adresse est sur le domaine officiel
    if RECHERCHE["hs"]:
        return secours if secours and notees[0][0] >= 2 else (None, "", texte)
    try:
        base = domaine_base(urlparse(cible["site"]).netloc)
        r = gemini.json_(f"""Trouve l'adresse e-mail publique de la personne ou du service chargé de la communication,
du marketing, de la presse ou des partenariats de « {cible['organisation']} » (site officiel : {cible['site']}).
Idéalement une adresse nominative (prenom.nom@) d'un ou une responsable communication / marketing, publiée par
l'organisation (site, communiqué de presse, espace presse). Pas de contact@ ni info@. Si tu n'es pas certain, mets null.
Réponds en JSON : {{"email": "... ou null", "nom": "nom de la personne si l'adresse est nominative, sinon null"}}""",
                         temperature=0.1, recherche=True, rapide=True)
        a = (r.get("email") or "").lower().strip()
        meilleure = notees[0][0] if notees else -1
        if (a and domaine_base(domaine_mail(a)) == base and _note(a) > max(meilleure, 0)
                and _mx_ok(domaine_mail(a))):
            return a, f"Contact : {r.get('nom') or ''} {a}", texte
    except Exception as ex:
        print(f"Recherche d'adresse ratée : {type(ex).__name__}")
        if isinstance(ex, gemini.ErreurGemini):
            RECHERCHE["hs"] = True
    # contact@ / info@ acceptés en secours ; accueil@, boutique@, réservation@ : on passe à une autre cible
    if secours and notees[0][0] >= 2:
        return secours
    return None, "", texte


# --------------------------------------------------------------------------
# Rédaction
# --------------------------------------------------------------------------
REGLES_STYLE = """Style : français impeccable, vouvoiement, ton direct et chaleureux, phrases courtes, aucun emoji,
aucune formule creuse (« je me permets », « n'hésitez pas »), aucun superlatif gratuit.
N'invente RIEN sur l'organisation : n'utilise que ce qui figure dans le texte de leur site, ou des faits historiques
très connus et certains."""


def rediger(c, contexte, consigne=""):
    """Mail de collaboration « à l'ancienne » : Mathis se présente, le média, l'audience, la proposition, un appel."""
    t = (c.get("type", "") + " " + c.get("famille", "")).lower()
    pop = c.get("population")
    commune = any(x in t for x in ("mairie", "commune", "village", "petite cité", "ville"))
    monument = any(x in t for x in ("grand site", "monument", "château", "chateau", "abbaye", "site touristique",
                                    "parc naturel", "musée", "musee"))
    petite = (c.get("famille") == "territoire" and commune and not monument
              and (pop is None or pop < C.PETITE_COMMUNE))
    if petite:
        offre = ("venir découvrir la commune et raconter son histoire, son patrimoine et ce qui la rend unique à notre "
                 "communauté, en publications et en stories. Dis simplement que Mathis s'intéresse particulièrement à "
                 "la valorisation du patrimoine français, et présente la proposition comme une offre à construire "
                 "ensemble. Jamais de ton condescendant : ni « sauver », ni « petite commune », ni « méconnue », ni "
                 "« oubliée ». SANS AUCUN PRIX NI TARIF")
    elif any(x in t for x in ("mairie", "ville", "région", "region", "département", "departement", "ministère",
                            "ministere", "institution", "musée", "musee", "élysée", "elysee")):
        offre = ("une collaboration éditoriale : interview filmée d'un ou une responsable, reportage sur place ou "
                 "présence à l'un de leurs événements, avec publications et stories sur nos trois réseaux")
    elif any(x in t for x in ("tourisme", "office", "hôtel", "hotel", "château", "chateau", "site", "parc",
                              "destination", "station", "festival", "événement", "evenement")):
        offre = ("un partenariat : venir sur place (séjour, visite ou événement) et réaliser des publications et des "
                 "stories dédiées, relayées sur nos trois réseaux, pour faire découvrir la destination à notre public")
    else:
        offre = ("un partenariat de marque : des publications et des stories dédiées, relayées sur nos trois réseaux, "
                 "avec un lien ou un code promo pour mesurer les résultats, sur un format défini ensemble")
    prompt = f"""Écris un premier mail de demande de collaboration, à l'ancienne, clair et poli, de la part de
Mathis Pouchol, fondateur du « Le Média Français » (@lemediafrancais), média sur la France, son histoire et son
actualité. Le destinataire ne connaît pas le média : on se présente, on dit qui nous suit, on propose une
collaboration classique et on demande un appel. Aucune idée de carrousel, aucune anecdote historique.

Destinataire : {c['organisation']} ({c.get('type', '')}), adresse {c['email']}.
Contexte autour de l'adresse sur leur site : {c.get('contexte_adresse', '')[:400]}
Texte de leur site (uniquement pour comprendre qui ils sont et qui est leur clientèle) :
\"\"\"{contexte[:3000]}\"\"\"
{"Ils exposaient au MIF Expo 2026 (salon du Made in France) : tu peux dire en une demi-phrase qu'on a vu leur marque dans la liste des exposants, sans prétendre les avoir rencontrés." if c.get("famille") == "mif" else ""}
{"C'est une marque qui fabrique en France : si leur site le confirme, tu peux le dire en une demi-phrase (notre public est attaché au made in France)." if c.get("famille") == "heritage" else ""}

Structure (90 à 140 mots en tout) :
1. « Bonjour Madame Nom, » / « Bonjour Monsieur Nom, » UNIQUEMENT si le contexte nomme la personne derrière cette
   adresse, sinon « Bonjour, ».
2. « Je m'appelle Mathis Pouchol et j'ai fondé Le Média Français, un média sur la France, son histoire et son actualité. »
3. L'audience, une ou deux phrases, avec SEULEMENT ces chiffres :
   « 210 000 abonnés sur Instagram, 54 000 sur TikTok et 38 000 sur Threads », « plus de 70 % de notre audience a entre 18 et
   34 ans », « 75 % d'hommes » (si utile). Puis une courte phrase sur pourquoi ce public les intéresse (leur clientèle,
   d'après leur site), sans flatterie.
4. La proposition : {offre}. Adapte en une phrase à ce qu'ils font, sans inventer de détail.{"" if "SANS AUCUN PRIX" in offre else " Fais comprendre clairement, en quelques mots, qu'il s'agit d'un partenariat rémunéré construit sur mesure (ex. « dans le cadre d'un partenariat rémunéré, construit selon vos objectifs »), sans donner de prix."}
5. La preuve, une phrase : « Lors de notre dernière campagne, avec la Région Normandie, nous avons atteint 3,2 %
   d'engagement. » (AUCUN chiffre de vues.)
6. Facultatif, une phrase au plus : « En parallèle, nous pourrions aussi … » (un contenu sur leur histoire ou leur
   savoir-faire), présenté comme un à-côté.
7. « Seriez-vous disponible pour un appel la semaine prochaine ? » (ou une variante très proche).
8. « Bien cordialement, » (pas de signature, elle est ajoutée ensuite).

Aucun media kit, aucun prix, aucun autre chiffre que ceux ci-dessus. Pas de « unique », « fascinant », « mettre en
lumière », « valoriser », « au cœur de », « à travers », ni de tirets cadratins. Phrases simples, ton professionnel.
{REGLES_STYLE}
{('Consigne de Mathis pour cette version : ' + consigne) if consigne else ''}

Réponds en JSON : {{"corps": "...", "nom_contact": "Madame/Monsieur Nom ou null"}}"""
    m = gemini.json_(prompt, temperature=0.5)
    if c.get("famille") == "territoire":
        nom = (c.get("commune") if petite else None) or c["organisation"]
        m["objet"] = f"{nom} : son histoire racontée à 300 000 passionnés – Le Média Français"
    else:
        m["objet"] = "Proposition de collaboration – Le Média Français"
    m["corps"] = _avec_signature(m["corps"])
    return m


def _expediteur(c):
    return C.EXPEDITEUR_NOM_COM if c.get("famille") == "com" else C.EXPEDITEUR_NOM


def _avec_signature(corps, famille=None):
    """Coupe une éventuelle signature écrite par Gemini APRÈS « Bien cordialement » (jamais le corps du mail :
    « Je suis Mathis Pouchol… » doit rester !), puis ajoute la vraie signature."""
    corps = corps.strip()
    i = corps.rfind("Bien cordialement")
    if i >= 0:
        corps = corps[:i].rstrip() + "\n\nBien cordialement,"
    else:
        corps = re.sub(r"\n+Mathis Pouchol[^\n]*(\n[^\n]*){0,3}\s*\Z", "", corps).rstrip()
        corps = re.sub(r"\n+(très |bien )?cordialement,?\s*\Z", "", corps, flags=re.I).rstrip() + "\n\nBien cordialement,"
    if famille == "com":   # offre « com IA » : ton direct, signature personnelle Pendragon
        corps = re.sub(r"\n\nBien cordialement,\Z", "", corps).rstrip()
        corps = re.sub(r"\n+(bonne journée|belle journée|à bientôt),?\s*\Z", "", corps, flags=re.I).rstrip()
        return corps + "\n\nBonne journée,\n\n" + C.SIGNATURE_COM
    return corps + "\n\n" + C.SIGNATURE


def _tronque(corps):
    """Mail coupé : ni l'une ni l'autre des formules de fin (les mails « com IA » finissent par « Bonne journée, »)."""
    return not any(f in (corps or "") for f in ("Bien cordialement", "Bonne journée"))


EQUITY = """- ATTENTION, ce contact a reçu une proposition de MEDIA FOR EQUITY : une campagne sur nos comptes payée en parts de la société,
  jamais en cash. Ne donne aucun tarif, aucun pourcentage, aucune valorisation, ne parle pas du media kit : propose un appel
  de 15 minutes et dis que tout se définit ensemble ;
"""


def brouillon_reponse(c, leur_message, consigne=""):
    if c.get("famille") == "com":
        return gemini.json_(f"""Mathis Pouchol (fondateur du Média Français) a proposé à {c['organisation']} son offre « com IA » (Pendragon).
Son premier mail :
\"\"\"{c['corps'][:2000]}\"\"\"

Ils viennent de répondre :
\"\"\"{leur_message[:3000]}\"\"\"

L'offre :
{C.OFFRE_COM}

1. Résume leur réponse en une ou deux phrases pour Mathis (intérêt, question, demande, refus…).
2. Écris le brouillon de réponse de Mathis :
- répond précisément à ce qu'ils disent ou demandent ; ne promets rien qui ne soit pas dans l'offre ;
- s'ils demandent les tarifs, donne-les tels quels ;
- s'ils proposent un appel, accepte et propose « en début de semaine prochaine, après 18 h » sans date inventée ;
- s'il manque une information, pose la question au lieu d'inventer ;
- s'ils refusent, remercie en deux lignes et laisse la porte ouverte ; ne parle JAMAIS de media for equity ni de media kit ;
- 40 à 140 mots, ton humain et direct (pas de formules de politesse à rallonge), termine par « Bonne journée, » puis la signature :
{C.SIGNATURE_COM}
{REGLES_STYLE}
{('Consigne de Mathis : ' + consigne) if consigne else ''}

Réponds en JSON : {{"resume": "...", "brouillon": "..."}}""", temperature=0.5)
    prompt = f"""Mathis Pouchol (fondateur du Média Français) a écrit à {c['organisation']}.
Son premier mail :
\"\"\"{c['corps'][:2000]}\"\"\"

Ils viennent de répondre :
\"\"\"{leur_message[:3000]}\"\"\"

Informations utiles (media kit) :
{C.CHIFFRES}
Le media kit (PDF) sera joint automatiquement à cette réponse{" (déjà envoyé avant : ne le mentionne pas)" if c.get("kit_envoye") else " : écris simplement « Je vous joins notre media kit. » si c'est utile"}.
Process : brief → proposition de sujet et des textes, validés avant publication → publication avec story et
diffusion TikTok → bilan complet (vues, comptes touchés, engagement). Réponse sous 24 h.

1. Résume leur réponse en une ou deux phrases pour Mathis (intérêt, question, demande, refus…).
2. Écris le brouillon de réponse de Mathis :
- répond précisément à ce qu'ils disent ou demandent ;
- s'ils demandent les tarifs, donne les offres du media kit ;
- s'ils proposent un appel ou un rendez-vous, accepte et propose deux créneaux en semaine en fin de journée
  (après 18 h) sans date précise inventée : « en début de semaine prochaine, après 18 h » ;
- s'il manque une information que tu ne connais pas, pose la question au lieu d'inventer ;
- s'ils refusent PAR MANQUE DE BUDGET (pas de budget, budget bouclé, trésorerie, petite structure, « on garde votre
  contact » faute de moyens…){'' if c.get("famille") != "groupe" else ' — ne s applique pas ici : grand groupe, remercie simplement'} :
  remercie, puis propose clairement le media for equity en 2 ou 3 phrases : « Pour les marques qui n'ont pas de budget
  communication, je propose une autre formule : une campagne sur nos comptes, payée en parts de votre société plutôt
  qu'en cash. Vous ne dépensez rien, et nous devenons un partenaire qui a intérêt à votre croissance. » Termine par
  « Est-ce que ça pourrait vous intéresser ? Si oui, je vous envoie une courte présentation. » Ne joins pas le media kit
  dans ce cas, et commence le résumé pour Mathis par « 💡 MEDIA FOR EQUITY proposé (refus budget). » ;
{EQUITY if c.get("famille") == "equity" else ""}- s'ils refusent pour une autre raison (pas intéressés, hors cible), remercie en deux lignes et laisse la porte ouverte ;
- 40 à 140 mots, termine par « Bien cordialement, » puis la signature :
{C.SIGNATURE}
{REGLES_STYLE}
{('Consigne de Mathis : ' + consigne) if consigne else ''}

Réponds en JSON : {{"resume": "...", "brouillon": "..."}}"""
    return gemini.json_(prompt, temperature=0.5)


def envoyer_apercu(e, c):
    prevu = lire_date(c["prevu_le"])
    quand = ("demain " if prevu.date() > maintenant().date() else "") + prevu.strftime("%H:%M")
    dire(e, f"📤 {quand} → {c['organisation']} ({c['email']})\nObjet : {c['objet']}\n\n{c['corps']}",
         (c["id"], "apercu"),
         boutons=[("✏️ Modifier", f"pm:{c['id']}"), ("🗑 Supprimer", f"ps:{c['id']}")])


FICHIER_CLAUDE = prive.chemin("prospects_claude.json")


def _file_claude():
    try:
        with open(FICHIER_CLAUDE, encoding="utf-8") as f:
            return json.load(f).get("prospects", [])
    except (FileNotFoundError, json.JSONDecodeError, AttributeError):
        return []


def generer_du_jour(e, jour=None, apercus=True):
    """Prépare les mails d'un jour (par défaut aujourd'hui ; la veille au soir avec jour=demain)."""
    if e.get("_absent"):
        return []
    jour = jour or maintenant().date()
    noms, domaines = deja_vus(e)
    retenus, essais = [], 0
    # mails déjà préparés pour ce jour (ex. le quota est passé de 5 à 10 en cours de journée) : on complète
    deja = sum(1 for c in e["contacts"] if str(c.get("id", "")).startswith(jour.isoformat()))
    objectif = max(0, C.MAILS_PAR_JOUR - deja)
    heures = list(C.HEURES_ENVOI)[deja: C.MAILS_PAR_JOUR]
    quotas = quotas_du_jour()
    debut = time.time()

    def _planifier(c):
        hh, mm = map(int, heures[len(retenus)].split(":"))
        prevu = dt.datetime(jour.year, jour.month, jour.day, hh, mm, tzinfo=PARIS) + dt.timedelta(minutes=random.randint(0, 12))
        if prevu < maintenant() + dt.timedelta(minutes=30):
            prevu = maintenant() + dt.timedelta(minutes=30 + 40 * len(retenus))
        c["prevu_le"] = iso(prevu)
        c["jeton"] = f"{random.getrandbits(48):012x}"
        e["contacts"].append(c)
        retenus.append(c)
        if apercus:
            envoyer_apercu(e, c)
        print("   ✓ mail planifié")

    # 1) Mails recherchés et rédigés par Claude (prive/prospects_claude.json) : zéro appel Gemini.
    #    Le robot ne modifie jamais ce fichier : il saute simplement les contacts déjà présents.
    for p in _file_claude():
        if len(retenus) >= objectif:
            break
        adresse = (p.get("email") or "").strip().lower()
        site = p.get("site") or ("https://" + adresse.split("@")[-1] if "@" in adresse else "")
        d = domaine_base(urlparse(site if "//" in site else "https://" + site).netloc) if site else ""
        if not adresse or not p.get("corps") or not p.get("organisation"):
            continue
        agence = p.get("famille") == "agence"   # agences de talents : plusieurs interlocuteurs par agence (dédoublonné par adresse)
        if adresse in {x.get("email") for x in e["contacts"]}:
            continue
        if not agence and (d in domaines or p["organisation"].lower() in noms):
            continue
        if not _mx_ok(adresse.split("@")[-1]):
            print("   domaine sans serveur mail, ignoré")
            continue
        if not agence:
            domaines.add(d)
        print("→ cible suivante (file de Claude)")
        c = {"id": f"{jour.isoformat()}-{deja + len(retenus) + 1}-{random.randint(100, 999)}",
             "organisation": p["organisation"], "type": p.get("type", ""), "site": site,
             "idee": "", "famille": p.get("famille", "tourisme"), "email": adresse,
             "population": p.get("population"), "commune": p.get("commune"),
             "contexte_adresse": p.get("source_adresse", ""), "contexte": p.get("contexte", "")[:3000],
             "cree_le": iso(maintenant()), "statut": "planifié", "ecrit_par": "claude",
             "objet": p.get("objet") or "Proposition de collaboration – Le Média Français",
             "corps": _avec_signature(p["corps"], p.get("famille")), "nom_contact": p.get("nom_contact"), "repondre_a": adresse}
        if p.get("relance_jours"):
            c["relance_jours"] = int(p["relance_jours"])
        _planifier(c)
    mode = getattr(C, "PROSPECTION_GEMINI", True)
    if mode is False or (mode == "secours" and retenus):
        essais = 99   # la file de Claude a servi : pas de recherche Gemini, le quota reste pour les posts et les actus
    while len(retenus) < objectif and essais < 12 and time.time() - debut < 34 * 60:
        essais += 1
        try:
            # d'abord les exposants du MIF Expo, jusqu'à la fin de la liste ; ensuite les cibles proposées par Gemini
            cibles = []
            if sum(1 for x in retenus if x.get("famille") == "territoire") < quotas.get("territoire", 0):
                cibles = proposer_territoires(e)
            if not cibles:
                cibles = prochaines_cibles_mif(e, 15) if C.PRIORITE_MIF else []
            mif = bool(cibles)
            if not cibles:
                cibles = proposer_cibles(e)
        except Exception as ex:
            print(f"Propositions de cibles ratées : {ex}")
            mif = False
            try:
                cibles = proposer_cibles(e)
            except Exception:
                continue
        # 1) on écarte les déjà-vus, 2) on explore tous les sites en parallèle (bien plus rapide)
        a_explorer = []
        for cible in cibles:
            if not cible.get("site") or not cible.get("organisation"):
                continue
            d = domaine_base(urlparse(cible["site"] if "//" in cible["site"] else "https://" + cible["site"]).netloc)
            if d in domaines or cible["organisation"].lower() in noms:
                continue
            domaines.add(d)
            a_explorer.append(cible)
            if cible.get("famille") in ("mif", "heritage", "groupe"):
                e.setdefault("mif_essayes", []).append(d)
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=6) as pool:
            trouves = list(pool.map(trouver_adresse, a_explorer))
        for cible, (adresse, ctx, texte) in zip(a_explorer, trouves):
            if len(retenus) >= objectif or time.time() - debut > 34 * 60:
                break
            fam = cible.get("famille", "tourisme")
            if fam not in ("mif", "heritage", "groupe") and sum(1 for x in retenus if x.get("famille") == fam) >= quotas.get(fam, 0):
                continue  # quota du jour atteint pour cette famille (60 % tourisme, 40 % industrie)
            print("→ cible suivante")
            if not adresse:
                print("   pas d'adresse fiable, cible suivante")
                continue
            c = {"id": f"{jour.isoformat()}-{deja + len(retenus) + 1}-{random.randint(100, 999)}",
                 "organisation": cible["organisation"], "type": cible.get("type", ""), "site": cible["site"],
                 "idee": cible.get("idee", ""), "famille": cible.get("famille", "tourisme"), "email": adresse,
                 "population": cible.get("population"), "commune": cible.get("commune"), "contexte_adresse": ctx, "contexte": texte[:3000],
                 "cree_le": iso(maintenant()), "statut": "planifié"}
            try:
                m = rediger(c, texte)
            except Exception as ex:
                print(f"   rédaction ratée : {ex}")
                continue
            hh, mm = map(int, heures[len(retenus)].split(":"))
            prevu = dt.datetime(jour.year, jour.month, jour.day, hh, mm, tzinfo=PARIS) + dt.timedelta(minutes=random.randint(0, 12))
            if prevu < maintenant() + dt.timedelta(minutes=30):
                prevu = maintenant() + dt.timedelta(minutes=30 + 40 * len(retenus))
            c.update({"objet": m["objet"], "corps": m["corps"], "nom_contact": m.get("nom_contact"),
                      "prevu_le": iso(prevu), "repondre_a": adresse})
            c["jeton"] = f"{random.getrandbits(48):012x}"
            e["contacts"].append(c)
            retenus.append(c)
            if apercus:
                envoyer_apercu(e, c)
            print("   ✓ mail planifié")
    if jour.isoformat() not in e["jours_generes"]:
        e["jours_generes"].append(jour.isoformat())
    e.setdefault("jours_completes", []).append(jour.isoformat())
    cause = None
    if deja + len(retenus) < C.MAILS_PAR_JOUR:
        cause = ("la file préparée par Claude est épuisée" if essais == 99
                 else "pas assez d'adresses fiables trouvées")
        if apercus:
            dire(e, f"ℹ️ {jour.strftime('%d/%m')} : {deja + len(retenus)} mail(s) prêt(s) sur {C.MAILS_PAR_JOUR} : {cause}.")
    e["derniere_preparation"] = {"jour": jour.isoformat(), "cause": cause}
    return retenus


CATEGORIES = [("📣 Prospection Le Média Français", lambda f: f not in ("com", "equity")),
              ("🤖 Com IA Pendragon", lambda f: f == "com"),
              ("🤝 Media for equity", lambda f: f == "equity")]


def texte_preparation(e, jour):
    """Résumé des mails prévus pour `jour`, par catégorie (pour le message d'audit du soir)."""
    if jour_off(jour):
        return "📤 Prospection : en pause ce jour-là."
    prevus = [c for c in e["contacts"] if c.get("statut") == "planifié" and c.get("prevu_le")
              and lire_date(c["prevu_le"]).date() == jour]
    if not prevus:
        return "📤 Prospection : aucun mail prévu."
    prevus.sort(key=lambda c: c["prevu_le"])
    debut, fin = lire_date(prevus[0]["prevu_le"]).strftime("%H:%M"), lire_date(prevus[-1]["prevu_le"]).strftime("%H:%M")
    lignes = [f"📤 Prospection : {len(prevus)} mail(s) prévus sur {C.MAILS_PAR_JOUR}, de {debut} à {fin}."]
    prep = e.get("derniere_preparation") or {}
    if prep.get("jour") == jour.isoformat():
        lignes.append("⚠️ Préparation incomplète : " + prep["cause"] + "." if prep.get("cause") else "✅ Préparation sans problème.")
    for titre, test in CATEGORIES:
        noms = [c["organisation"] for c in prevus if test(c.get("famille"))]
        if noms:
            lignes.append(f"\n{titre} ({len(noms)}) :\n" + "\n".join("• " + n for n in noms))
    return "\n".join(lignes)


def annulations_du_mail(e):
    """Prospects annulés depuis le mail récap (bouton « Annuler »)."""
    try:
        from . import sheet
        annules = sheet.appel("cancelledProspects") or []
    except Exception as ex:
        print(f"Annulations illisibles : {ex}")
        return
    for a in annules:
        c = contact(e, a.get("pid"))
        if c and c.get("jeton") == a.get("t") and c["statut"] == "planifié":
            c["statut"] = "annulé"
            print("Un prospect annulé depuis le mail")


def envoyer_les_mails_dus(e):
    if jour_off():
        return
    for c in e["contacts"]:
        if c["statut"] == "planifié" and lire_date(c["prevu_le"]) <= maintenant():
            try:
                # pas de PDF au premier mail (une pièce jointe d'un inconnu fait monter le score de spam) :
                # le media kit part avec notre première réponse quand ils répondent
                c["message_id"] = envoyer(c["email"], c["objet"], c["corps"], piece_jointe=False,
                                          expediteur=_expediteur(c))
                c["statut"] = "envoyé"
                c["envoye_le"] = iso(maintenant())
                c.pop("contexte", None)
                print("Mail envoyé")
            except Exception as ex:
                c["statut"] = "erreur"
                c["erreur"] = str(ex)[:300]
                dire(e, f"⚠️ Envoi impossible à {c['organisation']} : {ex}")
            time.sleep(5)


def relancer(e):
    m = maintenant()
    if m.weekday() >= 5 or not (9 <= m.hour < 17) or jour_off():
        return
    reste = C.RELANCES_PAR_JOUR - sum((c.get("relance_le") or "")[:10] == m.date().isoformat() for c in e["contacts"])
    for c in sorted(e["contacts"], key=lambda x: x.get("envoye_le") or ""):
        if reste <= 0:
            break
        if c["statut"] != "envoyé" or not c.get("envoye_le"):
            continue
        if c.get("famille") == "com" and c.get("repare"):
            continue   # 21-23/12 : l'offre Pendragon a été remplacée par celle du média avant l'envoi, pas de relance
        if m - lire_date(c["envoye_le"]) < dt.timedelta(days=c.get("relance_jours") or C.RELANCE_APRES_JOURS):
            continue
        salut = f"Bonjour {c['nom_contact']}," if c.get("nom_contact") else "Bonjour,"
        if c.get("famille") == "com":
            corps = (f"{salut}\n\nJe remonte mon message de la semaine dernière, au cas où il serait passé sous la pile.\n\n"
                     "Si ce n'est pas le bon moment, ou pas la bonne personne, dites-le-moi simplement : "
                     "je ne vous relancerai pas.\n\n"
                     f"Bonne journée,\n\n{C.SIGNATURE_COM}")
        elif c.get("famille") == "equity":
            corps = (f"{salut}\n\nJe reviens vers vous au sujet de mon message de la semaine dernière : une campagne sur "
                     "Le Média Français, payée en parts de votre société plutôt qu'en cash.\n\n"
                     "Est-ce que l'idée mérite un appel de 15 minutes ? Si ce n'est pas le bon moment, dites-le-moi simplement.\n\n"
                     f"Bien cordialement,\n\n{C.SIGNATURE}")
        elif c.get("famille") == "agence":
            corps = (f"{salut}\n\nJe me permets de revenir vers vous au sujet de mon message de la semaine dernière : "
                     "je cherche une agence pour représenter Le Média Français (300 000 abonnés cumulés) "
                     "auprès des marques.\n\n"
                     "Auriez-vous 15 minutes pour en parler cette semaine ?\n\n"
                     f"Bien cordialement,\n\n{C.SIGNATURE}")
        else:
            corps = (f"{salut}\n\nJe reviens vers vous au sujet de ma proposition de collaboration avec "
                     "Le Média Français, envoyée la semaine dernière.\n\n"
                     "Seriez-vous disponible pour un court appel, ou pourriez-vous me mettre en relation avec la "
                     "personne en charge des partenariats ?\n\n"
                     f"Bien cordialement,\n\n{C.SIGNATURE}")
        try:
            c["relance_id"] = envoyer(c["email"], "Re: " + c["objet"], corps,
                                      en_reponse_a=c["message_id"], references=c["message_id"],
                                      expediteur=_expediteur(c))
            c["statut"] = "relancé"
            reste -= 1
            c["relance_le"] = iso(m)
        except Exception as ex:
            print(f"Relance ratée : {type(ex).__name__}")
        time.sleep(5)


# --------------------------------------------------------------------------
def reparer(e):
    """Mails coupés après « Je suis » (bug corrigé le 11/11) : on réécrit ceux qui sont prévus, et on envoie la
    version complète, avec un mot d'excuse, dans le même fil à ceux qui sont déjà partis."""
    m = maintenant()
    for c in e["contacts"]:
        c["email"] = re.sub(r"^(u003[ce]|x3[ce])+", "", c.get("email", ""))
        c["repondre_a"] = re.sub(r"^(u003[ce]|x3[ce])+", "", c.get("repondre_a", c["email"]))
        if c.get("ecrit_par") == "claude" or not _tronque(c.get("corps")) or c.get("repare"):
            continue   # un mail écrit par Claude n'est jamais réécrit
        try:
            if c["statut"] == "planifié":
                nouveau = rediger(c, c.get("contexte", ""))
                c["objet"], c["corps"] = nouveau["objet"], nouveau["corps"]
                c["repare"] = True
                envoyer_apercu(e, c)
            elif c["statut"] in ("envoyé", "relancé") and c.get("message_id") and m.weekday() < 5 and 9 <= m.hour < 18:
                nouveau = rediger(c, c.get("contexte", ""))
                lignes = nouveau["corps"].split("\n", 1)
                corps = (lignes[0] + "\n\nMon précédent message est parti incomplet, toutes mes excuses. Le voici en entier :"
                         + ("\n" + lignes[1] if len(lignes) > 1 else ""))
                envoyer(c["email"], "Re: " + c["objet"], corps, piece_jointe=True,
                        en_reponse_a=c["message_id"], references=c["message_id"])
                c["corps"], c["repare"] = corps, True
                c["envoye_le"] = iso(m)  # la relance repart de zéro
                dire(e, f"🔁 Version complète renvoyée à {c['organisation']} (le 1er mail était coupé).")
                time.sleep(5)
        except Exception as ex:
            print(f"Réparation ratée : {type(ex).__name__}")


def tick():
    manque = [n for n in ("MAIL_SERVEUR", "MAIL_UTILISATEUR", "MAIL_MOT_DE_PASSE") if not getattr(C, n)]
    if manque:
        print("Prospection pas encore configurée (secrets manquants : " + ", ".join(manque) + ").")
        return
    C.CLE_2_EN_PREMIER = True  # la prospection consomme d'abord la 2e clé Gemini
    e = charger()
    if e.get("_absent"):
        raise SystemExit("Données privées introuvables (dépôt lmf-prive ou PROSPECTION_TOKEN) : aucun mail envoyé.")
    try:
        lire_telegram(e)
        reparer(e)
        m = maintenant()
        aujourd = m.date().isoformat()
        prets = sum(1 for c in e["contacts"] if str(c.get("id", "")).startswith(aujourd))
        a_faire = (aujourd not in e["jours_generes"]
                   or (prets < C.MAILS_PAR_JOUR and aujourd not in e.get("jours_completes", [])))
        if C.PROSPECTION_ACTIVE and e["active"] and m.weekday() < 5 and 8 <= m.hour < 14 and a_faire and not jour_off():
            try:
                if generer_du_jour(e, apercus=False):
                    dire(e, "Mails du jour préparés ce matin (la préparation d'hier soir avait raté).\n"
                         + texte_preparation(e, m.date()))
            except Exception as ex:
                e["jours_generes"].append(aujourd)
                e.setdefault("jours_completes", []).append(aujourd)
                dire(e, f"⚠️ Préparation des mails du jour ratée : {ex}")
        annulations_du_mail(e)
        envoyer_les_mails_dus(e)
        relancer(e)
        try:
            lire_reponses(e)
        except Exception as ex:
            print(f"Lecture de la boîte impossible : {ex}")
    finally:
        sauver(e)


def test():
    """Envoie un mail de test à toi-même et un message Telegram."""
    e = charger()
    lire_telegram(e)
    envoyer(C.MAIL_UTILISATEUR, "Test prospection – Le Média Français",
            "Si tu lis ce mail, l'envoi depuis GitHub fonctionne.\n\n" + C.SIGNATURE, piece_jointe=True)
    print("Mail de test envoyé.")
    dire(e, "🧪 Test : mail envoyé à ta propre adresse, regarde ta boîte Zimbra.")
    sauver(e)


if __name__ == "__main__":
    (test if len(sys.argv) > 1 and sys.argv[1] == "test" else tick)()
