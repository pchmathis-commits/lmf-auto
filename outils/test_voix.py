"""Compare plusieurs réglages de voix sur LA MÊME phrase (≈ 300 caractères chacun), envoyés sur Telegram.
Rien n'est changé dans les vraies vidéos : Mathis écoute, puis choisit un numéro."""
import os
import sys

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lmf import config as C          # noqa: E402
from lmf import finance as F         # noqa: E402

TEXTE = os.environ.get("TEXTE") or (
    "Tu as cinquante-cinq ans. Ta holding vaut deux millions d'euros. Si tu la donnes à tes enfants, l'État prend "
    "quatre cent vingt-six mille euros. Oui, presque un demi-million ! Alors, comment font les familles riches ? "
    "Elles coupent les parts en deux… et la facture s'effondre. Mais attention : c'est définitif.")
V2 = "eleven_multilingual_v2"
VERSIONS = [
    ("1 - voix actuelle", {"model_id": "eleven_v3", "language_code": "fr",
                           "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}}),
    ("2 - même modèle, plus expressif", {"model_id": "eleven_v3", "language_code": "fr",
                                         "voice_settings": {"stability": 0.0, "similarity_boost": 0.75}}),
    ("3 - ancien modèle", {"model_id": V2, "voice_settings": {
        "stability": 0.5, "similarity_boost": 0.75, "style": 0.0, "use_speaker_boost": True}}),
    ("4 - ancien modèle, plus expressif", {"model_id": V2, "voice_settings": {
        "stability": 0.35, "similarity_boost": 0.75, "style": 0.4, "use_speaker_boost": True}}),
]

restant, limite, _ = F.credits()
print(f"Crédits restants : {restant} / {limite}")
if restant < limite * F.MARGE + 1100 + 4 * len(TEXTE):
    sys.exit("Pas assez de crédits pour un test sans toucher à la marge.")
os.makedirs("essais_voix", exist_ok=True)
chat = __import__("lmf.prive", fromlist=["x"]).telegram_chat()
voix = F.voix_id()
for nom, corps in VERSIONS:
    r = F._eleven(f"/v1/text-to-speech/{voix}", methode="POST", timeout=240,
                  json={"text": F.texte_pour_voix(TEXTE), **corps})
    if not r.ok:
        print(nom, "refusé :", r.status_code, r.text[:200])
        continue
    chemin = f"essais_voix/{nom[0]}.mp3"
    with open(chemin, "wb") as f:
        f.write(r.content)
    with open(chemin, "rb") as f:
        t = requests.post(f"https://api.telegram.org/bot{C.TELEGRAM_TOKEN}/sendAudio",
                          data={"chat_id": chat, "title": f"Voix {nom}"},
                          files={"audio": (f"voix_{nom[0]}.mp3", f, "audio/mpeg")}, timeout=120)
    print(nom, "· Telegram :", t.status_code)
