"""Décide s'il faut lancer ou relancer la vidéo 3D : python3 outils/surveiller_3d.py <calculs.json>
Affiche « rien », « lancer » ou « relancer <numéro> ». Appelé toutes les 15 min : Mathis n'a pas à vérifier lui-même."""
import datetime as dt
import json
import os
import sys
from zoneinfo import ZoneInfo

RACINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ESSAIS, LANCEMENTS = 3, 5       # par calcul, par jour


def decider(calculs, episodes, m):
    """m : heure de Paris. calculs : du plus récent au plus ancien (API GitHub)."""
    minutes, jour = m.hour * 60 + m.minute, m.date().isoformat()
    attendues = 2 if minutes >= 17 * 60 + 5 else 1 if minutes >= 11 * 60 + 5 else 0
    sorties = sum(x.get("publie_le") == jour for x in episodes)
    if sorties >= attendues or minutes >= 23 * 60 or not any(x.get("statut") == "pret" for x in episodes):
        return "rien"
    if any(c["status"] != "completed" for c in calculs):
        return "rien"           # un calcul tourne déjà
    paris = lambda c: dt.datetime.fromisoformat(c["created_at"].replace("Z", "+00:00")).astimezone(m.tzinfo)
    ajd = [c for c in calculs if paris(c).date() == m.date()]
    if ajd and ajd[0]["conclusion"] == "failure" and ajd[0]["run_attempt"] < ESSAIS:
        return f"relancer {ajd[0]['id']}"
    return "lancer" if sum(c["event"] == "workflow_dispatch" for c in ajd) < LANCEMENTS else "rien"


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        runs = json.load(f)["workflow_runs"]
    with open(os.path.join(RACINE, "data", "trois_d.json"), encoding="utf-8") as f:
        eps = json.load(f)["episodes"]
    print(decider(runs, eps, dt.datetime.now(ZoneInfo("Europe/Paris"))))
