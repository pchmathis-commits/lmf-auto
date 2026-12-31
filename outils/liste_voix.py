"""Liste les voix disponibles dans « My Voices » et les « Guillaume » de la bibliothèque ElevenLabs. 0 crédit."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lmf import finance as F         # noqa: E402

r = F._eleven("/v1/voices")
print("My Voices :", r.status_code)
for v in r.json().get("voices", []) if r.ok else []:
    print(" -", v.get("name"), "|", v.get("category"), "|", v.get("labels"), "| réglages :", v.get("settings"))
r = F._eleven("/v1/shared-voices", params={"search": "Guillaume", "page_size": 20})
print("Bibliothèque :", r.status_code, "" if r.ok else r.text[:200])
for v in r.json().get("voices", []) if r.ok else []:
    print(" -", v.get("name"), "|", v.get("language"), v.get("accent"), v.get("gender"), v.get("age"), v.get("use_case"),
          "| usages :", v.get("cloned_by_count"), v.get("usage_character_count_1y"), "| gratuit :", v.get("free_users_allowed"),
          "| tarif :", v.get("rate"), "|", (v.get("description") or "")[:160].replace("\n", " "))
print("Crédits :", F.credits()[:2])
