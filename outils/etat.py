"""État des robots pour le widget iPhone de Mathis : écrit etat.json (aucun nom, aucune adresse, aucun secret)."""
import datetime as dt
import json
import os
import sys
import urllib.request

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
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


def etat():
    m = dt.datetime.now(dt.timezone.utc)
    jours = [(m.date() - dt.timedelta(days=i)).isoformat() for i in range(6, -1, -1)]
    pannes, robots = dict.fromkeys(jours, 0), []
    for ident, fichier, tolere in ROBOTS:
        finis = [r for r in lire(fichier + "/runs?per_page=15")["workflow_runs"]
                 if r["status"] == "completed" and r["conclusion"] not in ("cancelled", "skipped")]
        rates = lire(f"{fichier}/runs?status=failure&per_page=50&created=%3E%3D{jours[0]}")["workflow_runs"]
        for r in rates:
            if r["created_at"][:10] in pannes:
                pannes[r["created_at"][:10]] += 1
        dernier = finis[0] if finis else None
        reussi = next((r for r in finis if r["conclusion"] == "success"), None)
        if dernier and dernier["conclusion"] != "success":
            verdict = "rate"
        elif not reussi or m - date(reussi["created_at"]) > dt.timedelta(hours=tolere):
            verdict = "retard"
        else:
            verdict = "ok"
        robots.append({"id": ident, "etat": verdict,
                       "quand": int(date(dernier["created_at"]).timestamp() * 1000) if dernier else None})
    lundi = (m.date() - dt.timedelta(days=m.weekday())).isoformat()
    mails = sum((c.get("envoye_le") or "")[:10] >= lundi for c in donnees("prospection.json").get("contacts", []))
    stock = sum(x.get("statut") == "pret" for x in donnees("trois_d.json").get("episodes", []))
    return {"at": int(m.timestamp() * 1000), "robots": robots, "mails_semaine": mails, "stock_3d": stock,
            "pannes": [{"jour": j, "n": pannes[j]} for j in jours]}


if __name__ == "__main__":
    with open(sys.argv[1], "w", encoding="utf-8") as f:
        json.dump(etat(), f, ensure_ascii=False)
