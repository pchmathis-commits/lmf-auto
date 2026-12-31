"""Retrouve dans la bibliothèque ElevenLabs la voix « Guillaume » des anciennes vidéos (empreinte vocale). 0 crédit."""
import json
import os
import subprocess
import sys

import imageio_ffmpeg
import numpy as np
import requests
import sherpa_onnx as s

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lmf import finance as F         # noqa: E402

URL = "https://github.com/k2-fsa/sherpa-onnx/releases/download/speaker-recongition-models/wespeaker_en_voxceleb_resnet34_LM.onnx"
with open("spk.onnx", "wb") as f:
    f.write(requests.get(URL, timeout=120).content)
X = s.SpeakerEmbeddingExtractor(s.SpeakerEmbeddingExtractorConfig(model="spk.onnx", num_threads=2))
REF = {k: np.array(v) for k, v in json.load(open("outils/voix_reference.json")).items()}


def empreinte(url):
    with open("p.mp3", "wb") as f:
        f.write(requests.get(url, timeout=60).content)
    brut = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-loglevel", "error", "-i", "p.mp3", "-ac", "1", "-ar", "16000",
                           "-f", "f32le", "-"], capture_output=True, check=True).stdout
    st = X.create_stream()
    st.accept_waveform(16000, np.frombuffer(brut, dtype=np.float32).copy())
    st.input_finished()
    v = np.array(X.compute(st))
    return v / np.linalg.norm(v)


voix = [v for v in F._eleven("/v1/voices").json()["voices"] if "Nicolas" in v["name"]]
voix += F._eleven("/v1/shared-voices", params={"search": "Guillaume", "page_size": 30}).json()["voices"]
voix += F._eleven("/v1/shared-voices", params={"language": "fr", "gender": "male", "page_size": 60, "sort": "usage_character_count_1y"}).json()["voices"]
lignes = []
for v in voix:
    try:
        e = empreinte(v["preview_url"])
        lignes.append((float(e @ REF["a"]), float(e @ REF["b"]), v["name"], v["voice_id"], v.get("public_owner_id", "")))
    except Exception as err:  # noqa: BLE001
        print("illisible :", v.get("name"), type(err).__name__)
for x in sorted(set(lignes), reverse=True)[:12]:
    print("RESULTAT virale %.2f | robot %.2f | %s | %s | %s" % x)
for x in lignes:
    if "Nicolas" in x[2] or "Guillaume" in x[2]:
        print("TEMOIN virale %.2f | robot %.2f | %s | %s | %s" % x)
