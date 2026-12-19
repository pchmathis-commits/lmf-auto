"""Alerte Telegram quand une tâche GitHub échoue : python outils/alerte.py "<nom>" "<lien du run>"."""
import json
import os
import sys

import requests

nom = sys.argv[1] if len(sys.argv) > 1 else "une tâche"
lien = sys.argv[2] if len(sys.argv) > 2 else ""
jeton = os.environ.get("TELEGRAM_TOKEN", "")
try:
    with open(os.path.join(os.path.dirname(__file__), "..", "data", "prospection.json"), encoding="utf-8") as f:
        chat = json.load(f).get("telegram_chat")
except (OSError, ValueError):
    chat = None
if not jeton or not chat:
    print("Alerte impossible : Telegram non configuré.")
    sys.exit(0)
texte = f"🚨 « {nom} » a échoué.\nDétail : {lien}" if lien else f"🚨 « {nom} » a échoué."
requests.post(f"https://api.telegram.org/bot{jeton}/sendMessage",
              json={"chat_id": chat, "text": texte, "disable_web_page_preview": True}, timeout=30)
print("Alerte envoyée.")
