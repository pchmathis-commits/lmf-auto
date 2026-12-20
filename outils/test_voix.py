"""Échantillon de voix (≈ 250 caractères) envoyé sur Telegram, pour écouter le rendu avant les vraies vidéos."""
import json
import os
import sys
import tempfile

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lmf import config as C          # noqa: E402
from lmf import finance as F         # noqa: E402

TEXTE = os.environ.get("TEXTE") or (
    "C'est là que tout s'effondre. Tu as deux millions d'euros dans ta holding… et l'État veut sa part. "
    "Alors, qui paie vraiment ? Les familles riches, elles, font autrement. Et c'est parfaitement légal.")

with tempfile.TemporaryDirectory() as d:
    mp3, debuts, _ = F.generer_voix(TEXTE, d)
    chat = json.load(open(os.path.join(F.RACINE, "data", "prospection.json"), encoding="utf-8")).get("telegram_chat")
    with open(mp3, "rb") as f:
        r = requests.post(f"https://api.telegram.org/bot{C.TELEGRAM_TOKEN}/sendAudio",
                          data={"chat_id": chat, "title": "Test voix Nicolas (v3, français forcé)",
                                "caption": "🎙️ Test de la nouvelle voix. Dis-moi si c'est mieux."},
                          files={"audio": ("test_voix.mp3", f, "audio/mpeg")}, timeout=120)
    print("Telegram :", r.status_code, "· alignement :", len(debuts), "caractères")
