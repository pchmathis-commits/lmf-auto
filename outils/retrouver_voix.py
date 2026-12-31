"""Fait lire un passage de la vidéo virale aux voix candidates et compare à l'original (empreinte + mots abîmés).
Environ 2 000 crédits ElevenLabs du forfait. Rien ne change dans les vraies vidéos."""
import json
import os
import subprocess
import sys

import imageio_ffmpeg
import numpy as np
import requests
import sherpa_onnx as s

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lmf import controle_voix as K   # noqa: E402
from lmf import finance as F         # noqa: E402

URL = "https://github.com/k2-fsa/sherpa-onnx/releases/download/speaker-recongition-models/wespeaker_en_voxceleb_resnet34_LM.onnx"
TEXTE = ("Avec une holding, on change le chemin. Tu possèdes la holding… et c'est la holding qui possède ta société. "
         "Les dividendes remontent d'abord dans la holding. Et là, une règle change tout : le régime mère-fille. "
         "Seuls cinq pour cent du dividende sont taxés, à l'impôt sur les sociétés. Mais attention : l'impôt n'est pas supprimé. Il est repoussé.")
CANDIDATES = [   # nom, voice_id, propriétaire dans la bibliothèque
    ("Nicolas - Audiobook Narrator", "EIe4oLyymVX7lKVYli9m", "33861aee0954200c52371ffa809161b12a14a4c8c50b3a2cda9e9092a66b85f3"),
    ("Nicolas Petit - Deep Narrator", "2AGrjHJgmTgUqzy68M9W", "503a10b22ad444d808b24a0e3e365c945996c112b6b937d3114b24cbc7b9ea47"),
    ("Nicolas - Narrator", "aQROLel5sQbj1vuIVi6B", None)]
V2, V3 = "eleven_multilingual_v2", "eleven_v3"
VARIANTES = [("v2 stable", {"model_id": V2, "voice_settings": {"stability": 0.5, "similarity_boost": 0.75, "style": 0.0, "use_speaker_boost": True}}),
             ("v3", {"model_id": V3, "language_code": "fr", "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}})]

with open("spk.onnx", "wb") as f:
    f.write(requests.get(URL, timeout=120).content)
X = s.SpeakerEmbeddingExtractor(s.SpeakerEmbeddingExtractorConfig(model="spk.onnx", num_threads=2))
REF = {k: np.array(v) for k, v in json.load(open("outils/voix_reference.json")).items()}


def empreinte(mp3):
    brut = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-loglevel", "error", "-i", mp3, "-ac", "1", "-ar", "16000",
                           "-f", "f32le", "-"], capture_output=True, check=True).stdout
    st = X.create_stream()
    st.accept_waveform(16000, np.frombuffer(brut, dtype=np.float32).copy())
    st.input_finished()
    v = np.array(X.compute(st))
    return v / np.linalg.norm(v), len(brut) / 64000


os.makedirs("essais_voix", exist_ok=True)
miennes = {v["voice_id"] for v in F._eleven("/v1/voices").json()["voices"]}
for nom, ident, proprio in CANDIDATES:
    if ident not in miennes and proprio:
        r = F._eleven(f"/v1/voices/add/{proprio}/{ident}", methode="POST", json={"new_name": nom})
        print("RESULTAT ajout", nom, r.status_code, "" if r.ok else r.text[:200])
        if r.ok:
            ident = r.json().get("voice_id", ident)
    for var, corps in VARIANTES:
        r = F._eleven(f"/v1/text-to-speech/{ident}", methode="POST", timeout=240, json={"text": TEXTE, **corps})
        if not r.ok:
            print("RESULTAT", nom, var, r.status_code, r.text[:200])
            continue
        chemin = f"essais_voix/{nom.replace(' ', '_')}_{var.replace(' ', '_')}.mp3"
        with open(chemin, "wb") as f:
            f.write(r.content)
        e, d = empreinte(chemin)
        c = K.controler(chemin, TEXTE)
        print(f"RESULTAT {nom} | {var} | virale {float(e @ REF['a']):.2f} | robot {float(e @ REF['b']):.2f} | {d:.1f} s | "
              f"abîmés {100 * c[0]:.1f} % {c[1]}" if c else f"RESULTAT {nom} | {var} | virale {float(e @ REF['a']):.2f}")
print("RESULTAT crédits", F.credits()[:2])
