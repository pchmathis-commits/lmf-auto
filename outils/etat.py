"""Chiffres et sorties du jour pour le widget iPhone de Mathis : écrit etat.json (aucun nom de prospect, aucune adresse, aucun secret)."""
import datetime as dt
import json
import os
import sys
import urllib.request
from zoneinfo import ZoneInfo

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
from lmf import prive  # noqa: E402

SORTIE = os.path.dirname(os.path.abspath(sys.argv[1])) if len(sys.argv) > 1 else "."
ADRESSE = "https://raw.githubusercontent.com/pchmathis-commits/lmf-auto/etat/etat.json"
API = "https://api.github.com/repos/pchmathis-commits/lmf-auto/actions/workflows/"
# id, fichier, retard toléré en heures depuis le dernier passage réussi
ROBOTS = [("posts", "publier.yml", 2), ("programme", "preparer.yml", 27), ("finance", "finance.yml", 38),
          ("video3d", "trois_d.yml", 38), ("mails", "prospection.yml", 80), ("paris", "paris.yml", 27)]


def lire(chemin):
    req = urllib.request.Request(API + chemin, headers={"Accept": "application/vnd.github+json"})
    if os.environ.get("GH_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["GH_TOKEN"])
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def date(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def donnees(nom):
    try:
        with open(os.path.join(RACINE, "data", nom), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def _json(url, **kw):
    """Lecture simple. Ne jamais afficher l'erreur : l'adresse contient un jeton et le journal est public."""
    import requests
    r = requests.get(url, timeout=60, **kw)
    d = r.json()
    if r.status_code != 200 or "error" in d:
        raise RuntimeError(f"réponse {r.status_code}")
    return d


def titre_court(texte):
    t = " ".join((texte or "").split("\n")[0].replace("#Shorts", "").split())
    return t if len(t) <= 90 else t[:90].rsplit(" ", 1)[0] + "…"


def vignette(urls, nom):
    """Couverture en petit (4:5) à côté de etat.json, pour le widget. Renvoie le nom du fichier ou None."""
    import io

    import requests
    from PIL import Image, ImageOps
    for u in urls:
        try:
            r = requests.get(u, timeout=60)
            if r.status_code != 200:
                continue
            im = Image.open(io.BytesIO(r.content)).convert("RGB")
            if im.width > im.height and nom.startswith("yt"):   # Short sur fond flou : garder la bande verticale du milieu
                w = im.height * 9 // 16
                im = im.crop(((im.width - w) // 2, 0, (im.width + w) // 2, im.height))
            im = ImageOps.fit(im, (400, 500), Image.LANCZOS, centering=(.5, .3))
            im.save(os.path.join(SORTIE, nom), quality=80)
            return nom
        except Exception as ex:
            print(f"vignette {nom} : {type(ex).__name__}")
    return None


def instagram():
    from lmf import config as C, instagram as IG
    jeton = IG._jeton()
    base = f"{IG.BASE}/{C.IG_USER_ID}"
    abonnes = _json(base, params={"fields": "followers_count", "access_token": jeton})["followers_count"]
    media = _json(base + "/media", params={"fields": "id,caption,media_type,media_product_type,media_url,thumbnail_url,timestamp,like_count,permalink",
                                           "limit": 12, "access_token": jeton})["data"]
    posts = []
    for m in media:
        vues = None
        if len(posts) < 6:
            try:
                x = _json(f"{IG.BASE}/{m['id']}/insights", params={"metric": "views", "access_token": jeton})["data"][0]
                vues = x["values"][0]["value"] if x.get("values") else x.get("total_value", {}).get("value")
            except Exception:
                pass
        posts.append({"titre": titre_court(m.get("caption")), "vues": vues, "likes": m.get("like_count"),
                      "image": vignette([u for u in (m.get("thumbnail_url"), m.get("media_url")) if u], f"ig{m['id']}.jpg") if len(posts) < 3 else None,
                      "genre": "Carrousel" if m.get("media_type") == "CAROUSEL_ALBUM" else "Reel" if m.get("media_product_type") == "REELS" else "Actu",
                      "quand": int(date(m["timestamp"].replace("+0000", "+00:00")).timestamp() * 1000), "lien": m.get("permalink")})
    semaines = []
    fin = int(dt.datetime.now(dt.timezone.utc).timestamp())
    for k in (0, 1):
        try:
            x = _json(base + "/insights", params={"metric": "views", "period": "day", "metric_type": "total_value",
                                                  "since": fin - (k + 1) * 7 * 86400, "until": fin - k * 7 * 86400,
                                                  "access_token": jeton})["data"][0]
            semaines.append(x["total_value"]["value"])
        except Exception:
            semaines.append(None)
    return {"abonnes": abonnes, "vues7": semaines[0], "vues7_avant": semaines[1], "posts": posts}


def youtube():
    from lmf import youtube as Y
    jeton = Y._jeton()
    h = {"Authorization": "Bearer " + jeton}
    c = _json(Y.API + "/channels", params={"part": "statistics,contentDetails", "mine": "true"}, headers=h)["items"][0]
    ids = [i["contentDetails"]["videoId"] for i in _json(Y.API + "/playlistItems", headers=h, params={
        "part": "contentDetails", "playlistId": c["contentDetails"]["relatedPlaylists"]["uploads"], "maxResults": 8})["items"]]
    vs = _json(Y.API + "/videos", headers=h, params={"part": "snippet,statistics,status", "id": ",".join(ids)})["items"]
    vs = [v for v in vs if v["status"]["privacyStatus"] == "public"][:5]
    image = vignette([f"https://i.ytimg.com/vi/{vs[0]['id']}/{n}.jpg" for n in ("oardefault", "maxresdefault", "hqdefault")], f"yt{vs[0]['id']}.jpg") if vs else None
    trois = {x["lien"].rsplit("/", 1)[-1]: x for x in donnees("trois_d.json").get("episodes", []) if x.get("lien")}
    suivi = []      # vues par concept des vidéos 3D : sert à garder les formats qui gagnent
    cles = list(trois)[-100:]
    for i in range(0, len(cles), 50):
        for v in _json(Y.API + "/videos", headers=h, params={"part": "snippet,statistics", "id": ",".join(cles[i:i + 50])})["items"]:
            s, x = v["statistics"], trois[v["id"]]
            suivi.append({"id": x["id"], "concept": x.get("concept"), "publie": v["snippet"]["publishedAt"], "vues": int(s.get("viewCount", 0)),
                          "likes": int(s.get("likeCount", 0)), "commentaires": int(s.get("commentCount", 0))})
    return {"abonnes": int(c["statistics"].get("subscriberCount", 0)), "suivi_3d": suivi, "videos": [
        {"titre": titre_court(v["snippet"]["title"]), "vues": int(v["statistics"].get("viewCount", 0)),
         "quand": int(date(v["snippet"]["publishedAt"]).timestamp() * 1000), "lien": "https://youtube.com/shorts/" + v["id"], "image": image if v is vs[0] else None}
        for v in vs]}


def journee(posts, passages, m):
    """Ce qui sort aujourd'hui (heure de Paris). etat : ok = sorti, pret = prévu, rate = à refaire, pause."""
    from lmf import config as C
    jour, t0 = m.date().isoformat(), m.replace(hour=0, minute=0, second=0, microsecond=0)
    mn = lambda h: int(h[:2]) * 60 + int(h[3:])
    reste = sorted((p for p in posts if p["quand"] >= t0.timestamp() * 1000 and p["genre"] != "Reel"), key=lambda p: p["quand"])
    r = donnees("rates_du_jour.json")
    rates = {c["heure"] for c in r.get("creneaux", [])} if r.get("date") == jour else set()
    noms = {"carrousel": "Carrousel", "actu": "Actu", "actu_carrousel": "Actu", "reel": "Reel", "reserve": "Carrousel"}
    creneaux = [{"h": h, "cat": "insta", "nom": noms.get(t, t), "etat": "pret", "detail": ""} for h, t in C.planning(m.date())]
    for p in reste:
        fait = (p["quand"] / 1000 - t0.timestamp()) / 60
        libres = [c for c in creneaux if c["etat"] == "pret" and mn(c["h"]) <= fait + 10]
        if libres:
            libres[-1].update(etat="ok", detail=p["titre"])
    for c in creneaux:
        if c["etat"] == "pret" and m.hour * 60 + m.minute > mn(c["h"]) + 75:
            c["etat"] = "rate"      # l'heure est vraiment passée
        elif c["etat"] == "pret" and c["h"] in rates:
            c["refaire"] = True     # pas encore prêt, mais il reste du temps

    def robot(ident, h, cat, nom, delai):
        ok, rate = passages[ident]
        tard = m.hour * 60 + m.minute > mn(h) + delai
        return {"h": h, "cat": cat, "nom": nom, "detail": "", "etat": "ok" if ok else "rate" if rate or tard else "pret"}
    creneaux.append(robot("paris", "12:30", "paris", "Média Paris", 90))
    creneaux.append(robot("finance", "08:47", "finance", "Vidéo finance", 660))
    sortie = [x for x in donnees("trois_d.json").get("episodes", []) if x.get("publie_le") == jour]
    sortie.sort(key=lambda x: x.get("rang", 0))
    for k, (h, limite) in enumerate((("12:15", 16), ("18:15", 22))):
        ok = len(sortie) > k
        creneaux.append({"h": h, "cat": "youtube", "nom": "Vidéo 3D", "detail": sortie[k]["titre"] if ok else "",
                         "etat": "ok" if ok else "rate" if m.hour >= limite else "pret"})
    reel = next((x for x in sortie if x.get("reel")), None)
    creneaux.append({"h": "12:20", "cat": "insta", "nom": "Reel 3D", "detail": reel["titre"] if reel else "",
                     "etat": "ok" if reel else "rate" if m.hour >= 22 else "pret"})
    contacts = prive.lire("prospection.json").get("contacts", [])
    partis = sum((c.get("envoye_le") or "")[:10] == jour for c in contacts)
    prevus = sum(c.get("statut") == "planifié" and (c.get("prevu_le") or "")[:10] == jour for c in contacts)
    pause = m.weekday() >= 5 or jour in getattr(C, "JOURS_SANS_PROSPECTION", [])
    creneaux.append({"h": "", "cat": "mails", "nom": "Mails", "fait": partis, "total": partis + prevus,
                     "detail": "En pause" if pause else f"{partis} sur {partis + prevus}",
                     "etat": "pause" if pause else "ok" if partis and not prevus else "pret"})
    return creneaux


def etat():
    m = dt.datetime.now(dt.timezone.utc)
    paris = m.astimezone(ZoneInfo("Europe/Paris"))
    jour = paris.date().isoformat()
    try:
        avant = _json(ADRESSE + f"?t={int(m.timestamp())}")
    except Exception:
        avant = {}
    ms = int(m.timestamp() * 1000)
    e = {"at": ms, "jour": jour, "ig": avant.get("ig"), "yt": avant.get("yt"), "ig_at": avant.get("ig_at"), "yt_at": avant.get("yt_at")}
    for cle, lire_stats in (("ig", instagram), ("yt", youtube)):
        try:
            e[cle], e[cle + "_at"] = lire_stats(), ms
        except Exception as ex:   # on garde les derniers chiffres connus ; type seulement, jamais le message
            print(f"{cle} : chiffres non relus ({type(ex).__name__})")
            for x in ((avant.get(cle) or {}).get("posts") or (avant.get(cle) or {}).get("videos") or []):
                if x.get("image"):
                    vignette([ADRESSE.replace("etat.json", x["image"])], x["image"])
    histo = {x["jour"]: x for x in avant.get("histo", [])}
    histo.setdefault("2026-12-19", {"jour": "2026-12-19", "ig": 210965, "yt": None})
    histo[jour] = {"jour": jour, "ig": (e["ig"] or {}).get("abonnes"), "yt": (e["yt"] or {}).get("abonnes")}
    e["histo"] = [histo[k] for k in sorted(histo)][-31:]
    passages, pannes = {}, []
    for ident, fichier, tolere in ROBOTS:
        finis = [r for r in lire(fichier + "/runs?per_page=15")["workflow_runs"]
                 if r["status"] == "completed" and r["conclusion"] not in ("cancelled", "skipped")]
        ajd = [r["conclusion"] for r in finis if date(r["created_at"]).astimezone(paris.tzinfo).date() == paris.date()]
        passages[ident] = ("success" in ajd, bool(ajd) and "success" not in ajd)
        reussi = next((r for r in finis if r["conclusion"] == "success"), None)
        if (finis and finis[0]["conclusion"] != "success") or not reussi or m - date(reussi["created_at"]) > dt.timedelta(hours=tolere):
            pannes.append(ident)
    e["sorties"] = journee((e["ig"] or {}).get("posts", []), passages, paris)
    e["pannes"] = pannes
    contacts = prive.lire("prospection.json").get("contacts", [])
    e["reponses"] = sum(c.get("statut") in ("répondu", "en discussion") for c in contacts)
    e["stock_3d"] = sum(x.get("statut") == "pret" for x in donnees("trois_d.json").get("episodes", []))
    return e


if __name__ == "__main__":
    with open(sys.argv[1], "w", encoding="utf-8") as f:
        json.dump(etat(), f, ensure_ascii=False)
