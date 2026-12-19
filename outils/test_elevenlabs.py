"""Vérifie la clé ElevenLabs SANS rien générer : crédits disponibles pour l'API et présence de la voix Guillaume."""
import os
import sys

import requests

cle = os.environ.get("ELEVENLABS_API_KEY", "")
if not cle:
    print("❌ Secret ELEVENLABS_API_KEY absent.")
    sys.exit(1)
h = {"xi-api-key": cle}
r = requests.get("https://api.elevenlabs.io/v1/user/subscription", headers=h, timeout=30)
print("Abonnement :", r.status_code)
if r.ok:
    s = r.json()
    print(f"  forfait = {s.get('tier')} · utilisés = {s.get('character_count')} / limite = {s.get('character_limit')}"
          f" · statut = {s.get('status')} · facturation à l'usage = {s.get('can_extend_character_limit')}")
else:
    print("  ", r.text[:300])
r = requests.get("https://api.elevenlabs.io/v1/voices", headers=h, timeout=30)
print("Voix :", r.status_code)
if r.ok:
    noms = [(v.get("name"), v.get("voice_id")) for v in r.json().get("voices", [])]
    g = [n for n in noms if "guillaume" in (n[0] or "").lower()]
    print("  Guillaume trouvé :" if g else "  Guillaume ABSENT de My Voices.", g[:3])
else:
    print("  ", r.text[:300])
