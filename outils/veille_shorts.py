"""Shorts qui marchent : les plus vus par thème (API YouTube, gratuit) + classement de notre chaîne. Aucun appel payant.
  python outils/veille_shorts.py sortie.json     (~100 unités de quota par recherche, sur 10 000 par jour)"""
import json
import os
import re
import sys

import requests

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lmf import youtube as Y  # noqa: E402

THEMES = [("fr", q) for q in ("animation 3D histoire", "reconstitution 3D monument", "vue en coupe 3D intérieur", "que se passerait-il si 3D",
                              "à quoi ressemblait Paris 3D", "comment était construit château fort 3D", "le saviez-vous histoire de France",
                              "sous-marin intérieur 3D", "secret tour Eiffel", "catacombes Paris")] + \
         [("en", q) for q in ("3D animation history", "cross section inside 3D animation", "what if 3D animation scale comparison",
                              "how castles were defended 3D", "inside the pyramid 3D animation", "hidden room monument 3D animation",
                              "Titanic 3D animation", "how it was built 3D animation")]


def secondes(d):
    m = re.match(r"P(?:(\d+)D)?T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    j, h, mi, s = (int(x or 0) for x in m.groups()) if m else (0, 0, 0, 0)
    return j * 86400 + h * 3600 + mi * 60 + s


def lire(chemin, **p):
    r = requests.get(f"{Y.API}/{chemin}", params=p, headers=Y._h(jeton), timeout=60)
    if not r.ok:
        print("YouTube", chemin, r.status_code)
        return {}
    return r.json()


def fiches(ids):
    out = []
    for i in range(0, len(ids), 50):
        for v in lire("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50])).get("items", []):
            s = secondes(v["contentDetails"].get("duration"))
            if s <= 100:
                out.append({"titre": v["snippet"]["title"], "chaine": v["snippet"]["channelTitle"], "vues": int(v["statistics"].get("viewCount", 0)),
                            "likes": int(v["statistics"].get("likeCount", 0)), "s": s, "le": v["snippet"]["publishedAt"][:10], "id": v["id"]})
    return sorted(out, key=lambda x: -x["vues"])


jeton = Y._jeton()
res = {"themes": []}
for langue, q in THEMES:
    d = lire("search", part="id", type="video", videoDuration="short", order="viewCount", maxResults=50, q=q + " #shorts",
             relevanceLanguage=langue, regionCode="FR" if langue == "fr" else "US", publishedAfter="2025-01-01T00:00:00Z")
    res["themes"].append({"langue": langue, "q": q, "top": fiches([x["id"]["videoId"] for x in d.get("items", [])])[:20]})
nous, page = [], None
for _ in range(8):
    d = lire("playlistItems", part="contentDetails", playlistId=Y.chaine(jeton)["uploads"], maxResults=50, **({"pageToken": page} if page else {}))
    nous += [x["contentDetails"]["videoId"] for x in d.get("items", [])]
    page = d.get("nextPageToken")
    if not page:
        break
res["nous"] = fiches(nous)
with open(sys.argv[1], "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
print(len(res["nous"]), [len(t["top"]) for t in res["themes"]])
