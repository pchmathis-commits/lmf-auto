"""Recherche d'images libres de droits : Wikimedia Commons, puis Pixabay et Pexels.

Seules les licences domaine public, CC0 et CC BY sont gardées (pas de CC BY-SA,
qui imposerait la même licence au post). Jamais de photos d'agences de presse.
"""
import io
import os
import re

import time

import requests
from PIL import Image

from . import config as C

UA = {"User-Agent": "LeMediaFrancaisBot/1.0 (contact: mathis@lemediafrancais.fr)"}
COMMONS = "https://commons.wikimedia.org/w/api.php"


def _licence_ok(lic):
    lic = (lic or "").lower()
    if "sa" in re.split(r"[\s\-/]+", lic):
        return False
    return any(k in lic for k in ("public domain", "pd", "cc0", "cc by"))


ATTENTES = (3, 8, 20, 40)   # secondes entre deux essais quand Wikimedia est saturé
_echecs = 0


def _get_patient(url, params=None, timeout=60, api=False):
    """GET qui attend et réessaie si Wikimedia est saturé (429, 5xx, ou « search is too busy » renvoyé en 200).
    Avant le 24/12, cette réponse passait pour « aucune photo » et faisait rater des carrousels."""
    global _echecs
    attentes = ATTENTES if _echecs < 4 else ATTENTES[:1]   # panne durable : on n'attend plus à chaque photo
    for pause in (*attentes, None):
        code = ""
        try:
            r = requests.get(url, params=params, headers=UA, timeout=timeout)
            if r.status_code == 429 or r.status_code >= 500:
                code = str(r.status_code)
            elif api:
                code = (r.json().get("error") or {}).get("code", "")
                if not any(m in code for m in ("busy", "ratelimited", "maxlag", "timeout", "internal_api_error")):
                    code = ""
            if not code:
                _echecs = 0
                return r
        except (requests.exceptions.ConnectionError, requests.exceptions.Timeout, ValueError) as ex:
            code = type(ex).__name__
        if pause:
            time.sleep(pause)
    _echecs += 1
    print(f"limite : Wikimedia ne répond pas ({code})")
    raise RuntimeError(f"Wikimedia saturé ({code})")


def _nettoyer(html):
    return re.sub(r"<[^>]+>", "", html or "").strip()


def wikimedia(requete, nombre=6):
    params = {
        "action": "query", "format": "json", "generator": "search",
        "gsrsearch": f"{requete} filetype:bitmap", "gsrnamespace": 6, "gsrlimit": 15,
        "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": 2160,
    }
    try:
        r = _get_patient(COMMONS, params, api=True)
        pages = r.json().get("query", {}).get("pages", {})
    except Exception:
        return []
    resultats = []
    for p in sorted(pages.values(), key=lambda x: x.get("index", 99)):
        info = (p.get("imageinfo") or [{}])[0]
        meta = info.get("extmetadata", {})
        lic = meta.get("LicenseShortName", {}).get("value", "")
        if not _licence_ok(lic) or info.get("width", 0) < 1400:
            continue
        resultats.append({
            "url": info.get("thumburl") or info.get("url"),
            "titre": p.get("title", "").replace("File:", ""),
            "description": _nettoyer(meta.get("ImageDescription", {}).get("value", ""))[:200],
            "credit": f"{_nettoyer(meta.get('Artist', {}).get('value', 'Wikimedia Commons'))[:60]} / {lic} (Wikimedia Commons)",
        })
        if len(resultats) >= nombre:
            break
    return resultats


def pexels(requete, nombre=4):
    if not C.PEXELS_API_KEY:
        return []
    try:
        r = requests.get("https://api.pexels.com/v1/search",
                         params={"query": requete, "per_page": nombre, "orientation": "portrait"},
                         headers={"Authorization": C.PEXELS_API_KEY}, timeout=60)
        photos = r.json().get("photos", [])
    except Exception:
        return []
    return [{
        "url": ph["src"]["large2x"], "titre": ph.get("alt", ""), "description": ph.get("alt", ""),
        "credit": f"{ph.get('photographer', '')} (Pexels)",
    } for ph in photos]


def pixabay(requete, nombre=4):
    if not C.PIXABAY_API_KEY:
        return []
    try:
        r = requests.get("https://pixabay.com/api/",
                         params={"key": C.PIXABAY_API_KEY, "q": requete[:100], "image_type": "photo",
                                 "per_page": max(3, nombre), "safesearch": "true", "min_width": 1400},
                         timeout=60)
        photos = r.json().get("hits", [])[:nombre]
    except Exception:
        return []
    return [{
        "url": ph["largeImageURL"], "titre": ph.get("tags", ""), "description": ph.get("tags", ""),
        "credit": f"{ph.get('user', '')} (Pixabay)",
    } for ph in photos]


def candidats(requete):
    # Wikimedia d'abord (vrais lieux, personnes, documents). Les banques d'images génériques
    # (Pixabay, Pexels) ne servent qu'en secours, sinon on récupère des photos hors sujet.
    w = wikimedia(requete)
    if len(w) >= 2:
        return w
    return w + pixabay(requete) + pexels(requete)


def telecharger(url):
    r = _get_patient(url, timeout=120)
    r.raise_for_status()
    return Image.open(io.BytesIO(r.content)).convert("RGB")


def fond_uni():
    """Secours si aucune image n'est trouvée : fond bleu marine dégradé."""
    img = Image.new("RGB", (C.LARGEUR, C.HAUTEUR), C.BLEU_MARINE)
    px = img.load()
    for y in range(C.HAUTEUR):
        k = 1 - 0.35 * y / C.HAUTEUR
        for x in range(C.LARGEUR):
            px[x, y] = tuple(int(c * k) for c in C.BLEU_MARINE)
    return img


def mettre_en_ligne(chemin):
    """Met un JPEG en ligne et renvoie son adresse publique (Instagram en a besoin).
    1) branche « images » du dépôt GitHub (raw) ; 2) imgbb ; 3) catbox (Telegram oui, Instagram pas toujours)."""
    import base64
    # 1) Le dépôt GitHub d'abord : imgbb accepte l'envoi mais son serveur d'images (i.ibb.co) tombe en 503,
    #    et Instagram ne peut alors plus lire les slides au moment de publier.
    try:
        return heberger_github_raw(chemin)
    except Exception as e:
        print(f"GitHub raw : {e} → imgbb")
    erreur = "IMGBB_API_KEY manquant"
    if C.IMGBB_API_KEY:
        with open(chemin, "rb") as f:
            donnees = base64.b64encode(f.read()).decode()
        for essai in range(3):
            try:
                r = requests.post("https://api.imgbb.com/1/upload", params={"key": C.IMGBB_API_KEY},
                                  data={"image": donnees}, timeout=120)
                j = r.json()
                if j.get("data", {}).get("url"):
                    return j["data"]["url"]
                erreur = f"imgbb {r.status_code} : {str(j.get('error') or j)[:200]}"
            except Exception as e:
                erreur = f"imgbb : {e}"
            time.sleep(3)
    print(f"{erreur} → catbox")
    return heberger_catbox(chemin)


def heberger_github_raw(chemin):
    """Dépose l'image sur la branche « images » du dépôt et renvoie son adresse raw.githubusercontent.com,
    servie en vraie image (image/jpeg) : lisible par Instagram et Telegram. Gratuit, sans clé à renouveler."""
    import base64
    import uuid
    depot, jeton = os.environ.get("GITHUB_REPOSITORY"), os.environ.get("GH_TOKEN")
    if not depot or not jeton:
        raise RuntimeError("GITHUB_REPOSITORY / GH_TOKEN absents")
    api = f"https://api.github.com/repos/{depot}"
    h = {"Authorization": f"Bearer {jeton}", "Accept": "application/vnd.github+json"}
    if requests.get(f"{api}/git/ref/heads/images", headers=h, timeout=30).status_code == 404:
        base = requests.get(f"{api}/git/ref/heads/main", headers=h, timeout=30).json()["object"]["sha"]
        requests.post(f"{api}/git/refs", headers=h, json={"ref": "refs/heads/images", "sha": base}, timeout=30)
    nom = f"{time.strftime('%Y-%m')}/{uuid.uuid4().hex[:12]}.jpg"
    with open(chemin, "rb") as f:
        contenu = base64.b64encode(f.read()).decode()
    r = requests.put(f"{api}/contents/img/{nom}", headers=h, timeout=120,
                     json={"message": "image", "content": contenu, "branch": "images"})
    if r.status_code not in (200, 201):
        raise RuntimeError(f"{r.status_code} {r.text[:200]}")
    url = f"https://raw.githubusercontent.com/{depot}/images/img/{nom}"
    for _ in range(6):   # le temps que l'adresse soit servie
        try:
            t = requests.head(url, timeout=20)
            if t.status_code == 200 and t.headers.get("Content-Type", "").startswith("image"):
                return url
        except Exception:
            pass
        time.sleep(5)
    return url


def heberger_catbox(chemin):
    """catbox.moe : gratuit, sans clé, renvoie une adresse directe en image/jpeg (lisible par Instagram et Telegram)."""
    for essai in range(3):
        try:
            with open(chemin, "rb") as f:
                r = requests.post("https://catbox.moe/user/api.php", data={"reqtype": "fileupload"},
                                  files={"fileToUpload": (os.path.basename(chemin), f, "image/jpeg")}, timeout=120)
            url = r.text.strip()
            if r.status_code == 200 and url.startswith("https://"):
                return url
            raise RuntimeError(f"{r.status_code} {url[:120]}")
        except Exception as e:
            erreur = e
            time.sleep(3)
    raise RuntimeError(f"catbox indisponible : {erreur}")


def rehberger(url):
    """Re-télécharge une image déjà en ligne et la redépose sur la branche GitHub (secours quand Instagram la refuse)."""
    import tempfile
    r = requests.get(url, timeout=120)
    r.raise_for_status()
    chemin = os.path.join(tempfile.mkdtemp(), "image.jpg")
    with open(chemin, "wb") as f:
        f.write(r.content)
    return heberger_github_raw(chemin)


def url_publiable(url):
    """Les adresses de release GitHub sont servies en « octet-stream » : Instagram et Telegram refusent souvent de
    les lire. On re-télécharge l'image et on la remet sur un hébergeur qui la sert en vraie image."""
    if "/releases/download/" not in str(url):
        return url
    import tempfile
    try:
        r = requests.get(url, timeout=120)
        r.raise_for_status()
        chemin = os.path.join(tempfile.mkdtemp(), os.path.basename(url.split("?")[0]) or "image.jpg")
        with open(chemin, "wb") as f:
            f.write(r.content)
        nouvelle = mettre_en_ligne(chemin)
        return nouvelle if "/releases/download/" not in nouvelle else url
    except Exception as e:
        print(f"Ré-hébergement impossible ({e}) : on garde {url}")
        return url


def heberger_github(chemin):
    import os
    import subprocess
    import uuid
    depot = os.environ.get("GITHUB_REPOSITORY")
    if not depot:
        raise RuntimeError(f"Mise en ligne impossible (imgbb indisponible et pas de GitHub) : {chemin}")
    nom = f"{uuid.uuid4().hex[:10]}-{os.path.basename(chemin)}"
    copie = os.path.join(os.path.dirname(chemin) or ".", nom)
    import shutil
    shutil.copy(chemin, copie)
    if subprocess.run(["gh", "release", "view", "images", "--repo", depot], capture_output=True).returncode != 0:
        subprocess.run(["gh", "release", "create", "images", "--repo", depot, "--title", "Images (hébergement automatique)",
                        "--notes", "Images publiées sur Instagram.", "--latest=false"], capture_output=True, check=True)
    r = subprocess.run(["gh", "release", "upload", "images", copie, "--clobber", "--repo", depot], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"Mise en ligne impossible sur GitHub : {r.stderr[-300:]}")
    return f"https://github.com/{depot}/releases/download/images/{nom}"
