"""Relecture automatique d'une voix : on la transcrit (Whisper, gratuit) et on compare au texte prévu.
Repère les mots avalés, inventés ou déformés par la voix de synthèse."""
import difflib
import re
import unicodedata

_MODELE = None


def _mots(t):
    from num2words import num2words
    t = re.sub(r"(?<=\d)[ \u00a0\u202f](?=\d{3})", "", t or "")
    t = t.replace("%", " pour cent ").replace("€", " euros ").replace("$", " dollars ")
    t = re.sub(r"(\d+),(\d+)", lambda m: f"{num2words(int(m[1]), lang='fr')} virgule {num2words(int(m[2]), lang='fr')}", t)
    t = re.sub(r"\d+", lambda m: f" {num2words(int(m[0]), lang='fr')} ", t).lower().replace("œ", "oe")
    t = re.sub(r"\b(?:[a-z]\.){2,}", lambda m: m[0].replace(".", ""), t)
    t = "".join(c for c in unicodedata.normalize("NFD", t) if not unicodedata.combining(c))
    return re.findall(r"[a-z]+", t)


def _son(m):
    """Forme très simplifiée : « impôts » et « impôt », « supprimé » et « supprimer » sont le même son."""
    m = re.sub(r"(ees|ee|es|er|ez|e|s|t|x|ent)$", "", m) or m
    return re.sub(r"(.)\1", r"\1", m.replace("ph", "f").replace("qu", "k").replace("c", "k"))


def comparer(prevu, entendu):
    """Retourne (part de mots abîmés, [(prévu, entendu), …])."""
    a, b = _mots(prevu), _mots(entendu)
    ecarts = []
    for op, i, j, k, m in difflib.SequenceMatcher(None, [_son(x) for x in a], [_son(x) for x in b], autojunk=False).get_opcodes():
        if op == "equal" or "".join(map(_son, a[i:j])) == "".join(map(_son, b[k:m])):
            continue
        ecarts.append((" ".join(a[i:j]), " ".join(b[k:m]), max(j - i, m - k)))
    return sum(e[2] for e in ecarts) / max(1, len(a)), [(x, y) for x, y, _ in ecarts]


def transcrire(fichier):
    global _MODELE
    if _MODELE is None:
        from faster_whisper import WhisperModel
        _MODELE = WhisperModel("small", device="cpu", compute_type="int8")
    import subprocess

    import imageio_ffmpeg
    import numpy as np
    brut = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-loglevel", "error", "-i", fichier, "-ac", "1", "-ar", "16000",
                           "-f", "f32le", "-"], capture_output=True, check=True).stdout
    morceaux, _ = _MODELE.transcribe(np.frombuffer(brut, dtype=np.float32), language="fr", beam_size=5, condition_on_previous_text=False)
    return " ".join(m.text.strip() for m in morceaux)


def controler(fichier, prevu):
    """(part, écarts) ou None si le contrôle est impossible : ne bloque jamais la vidéo."""
    try:
        part, ecarts = comparer(prevu, transcrire(fichier))
        print(f"Contrôle voix : {100 * part:.1f} % de mots abîmés · {ecarts[:12]}")
        return part, ecarts
    except Exception as err:  # noqa: BLE001
        print("Contrôle voix impossible :", type(err).__name__, str(err)[:150])
        return None
