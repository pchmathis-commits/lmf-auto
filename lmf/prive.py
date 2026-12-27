"""Données privées (prospection, réponses, conversation Telegram) : dépôt lmf-prive, copié dans prive/ par les workflows.
Le dépôt lmf-auto est PUBLIC : aucun nom de prospect, aucune adresse, aucun contenu de mail ne doit y entrer ni être affiché
dans les journaux GitHub Actions (publics eux aussi)."""
import json
import os

DOSSIER = os.environ.get("LMF_PRIVE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "prive")


def chemin(*nom):
    return os.path.join(DOSSIER, *nom)


def lire(nom, defaut=None):
    try:
        with open(chemin(nom), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {} if defaut is None else defaut


def telegram_chat():
    return lire("prospection.json").get("telegram_chat")
