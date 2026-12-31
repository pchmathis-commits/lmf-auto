"""Balaye les voix françaises de la bibliothèque et classe les plus proches de la vidéo virale. 0 crédit."""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import imageio_ffmpeg
import numpy as np
import requests
import sherpa_onnx as s

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lmf import finance as F         # noqa: E402

URL = "https://github.com/k2-fsa/sherpa-onnx/releases/download/speaker-recongition-models/wespeaker_en_voxceleb_resnet34_LM.onnx"
open("spk.onnx", "wb").write(requests.get(URL, timeout=120).content)
X = s.SpeakerEmbeddingExtractor(s.SpeakerEmbeddingExtractorConfig(model="spk.onnx", num_threads=2))
REF = {k: np.array(v) for k, v in json.load(open("outils/voix_reference.json")).items()}
voix = {v["voice_id"]: v for v in F._eleven("/v1/voices").json()["voices"]}
for filtre in ({"language": "fr", "gender": "male"}, {"search": "Guillaume"}, {"search": "Nicolas"}, {"search": "Guillaume", "language": "fr"}):
    for page in range(12):
        r = F._eleven("/v1/shared-voices", params={**filtre, "page_size": 100, "page": page})
        if not r.ok:
            break
        for v in r.json()["voices"]:
            voix.setdefault(v["voice_id"], v)
        if not r.json().get("has_more"):
            break
print("RESULTAT voix à comparer :", len(voix))


def son(v):
    try:
        mp3 = requests.get(v["preview_url"], timeout=40).content
        brut = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-loglevel", "error", "-i", "pipe:0", "-ac", "1", "-ar", "16000",
                               "-f", "f32le", "-"], input=mp3, capture_output=True, check=True).stdout
        return v, np.frombuffer(brut, dtype=np.float32).copy()
    except Exception:  # noqa: BLE001
        return v, None


lignes = []
with ThreadPoolExecutor(12) as ex:
    for v, y in ex.map(son, voix.values()):
        if y is None or len(y) < 16000:
            continue
        st = X.create_stream()
        st.accept_waveform(16000, y)
        st.input_finished()
        e = np.array(X.compute(st))
        e /= np.linalg.norm(e)
        lignes.append((float(e @ REF["a"]), float(e @ REF["b"]), v["name"], v["voice_id"]))
for x in sorted(lignes, reverse=True)[:12]:
    print("RESULTAT virale %.3f | robot %.3f | %s | %s" % x)
print("RESULTAT Guillaume :", [(round(x[0], 2), x[2], x[3]) for x in sorted(lignes, reverse=True) if "guillaume" in x[2].lower()][:8])
