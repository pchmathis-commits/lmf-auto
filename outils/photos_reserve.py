"""Planches des photos possibles pour chaque carrousel de la réserve (Claude les regarde et choisit).
Sortie : une planche par carrousel (une ligne par slide) et candidats.json. Aucun appel Gemini."""
import concurrent.futures as cf
import json
import os
import re
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lmf import images, sheet, wiki  # noqa: E402

sortie = sys.argv[1]
if os.environ.get("DIAG"):   # Wikimedia nous limite-t-il ? (codes HTTP seulement)
    import requests
    for w in (1280, 1600, 1920, 2160):
        r = requests.get(images.COMMONS, headers=images.UA, timeout=60, params={
            "action": "query", "format": "json", "generator": "search", "gsrsearch": "Verdun 1916 filetype:bitmap",
            "gsrnamespace": 6, "gsrlimit": 8, "prop": "imageinfo", "iiprop": "url|size", "iiurlwidth": w})
        print("DIAG", w, r.status_code, r.headers.get("retry-after"), r.text[:160].replace("\n", " "))
        pages = r.json().get("query", {}).get("pages", {}).values() if r.ok else []
        rep = [requests.get(p["imageinfo"][0]["thumburl"], headers=images.UA, timeout=60) for p in pages]
        print("DIAG", w, [x.status_code for x in rep], [x.headers.get("retry-after") for x in rep])
    sys.exit()
os.makedirs(sortie, exist_ok=True)
with open("data/carrousels_reserve.json", encoding="utf-8") as f:
    reserve = json.load(f)["carrousels"]
titres = {t.strip().lower() for t in sheet.titres_sujets()}
L, H, N = 230, 288, 8


def propositions(req):
    out = []
    try:
        x = wiki.image_exacte(req, "autre", verifier=False)
        if x:
            out.append({"url": x["url"], "credit": x["credit"], "titre": "WIKI"})
    except Exception as ex:
        print("wiki", type(ex).__name__)
    vus = {x["url"] for x in out}
    out += [c for c in images.wikimedia(req, 10) if c["url"] not in vus]
    bons = []
    for c in out:
        try:
            im = images.telecharger(c["url"])
        except Exception:
            continue
        if min(im.size) >= 700:
            c["taille"] = im.size
            bons.append((c, im.resize((L, round(im.height * L / im.width))).crop((0, 0, L, H)) if im.height / im.width >= H / L
                         else im.resize((L, round(im.height * L / im.width)))))
        if len(bons) >= N:
            break
    return bons


tout = []
for n, r in enumerate(reserve):
    reqs = r.get("recherche") or [r["c"]["couverture"]["image"]] + [s["image"] for s in r["c"]["slides"]]
    with cf.ThreadPoolExecutor(4) as ex:
        lignes = list(ex.map(propositions, reqs))
    pl = Image.new("RGB", (N * (L + 6), len(reqs) * (H + 26)), "white")
    d = ImageDraw.Draw(pl)
    for i, (req, bons) in enumerate(zip(reqs, lignes)):
        d.text((4, i * (H + 26) + 4), f"{i} | {req}".encode("latin-1", "replace").decode("latin-1"), fill="red")
        for k, (c, im) in enumerate(bons):
            pl.paste(im, (k * (L + 6), i * (H + 26) + 20))
            d.text((k * (L + 6) + 4, i * (H + 26) + 22), str(k), fill="yellow", stroke_width=2, stroke_fill="black")
    pl.save(f"{sortie}/{n:02d}.jpg", quality=72)
    tout.append({"n": n, "sujet": r["fiche"]["sujet"], "utilise": r["fiche"]["sujet"].strip().lower() in titres,
                 "slides": [{"requete": q, "candidats": [{k: c.get(k) for k in ("url", "credit", "titre", "taille")} for c, _ in b]}
                            for q, b in zip(reqs, lignes)]})
with open(f"{sortie}/candidats.json", "w", encoding="utf-8") as f:
    json.dump(tout, f, ensure_ascii=False, indent=1)
