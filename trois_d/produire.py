"""Vidéos « La France en maquette » (Shorts YouTube, 28-37 s) : une par jour.

  python -m trois_d.produire choisir              → id du prochain épisode prêt (data/trois_d.json), vide si le stock est à sec
  python -m trois_d.produire voix <id> <dossier>  → voix ElevenLabs + timing.json   (--essai : sans voix, minutage estimé)
  python -m trois_d.produire monter <id> <dossier> → sous-titres, étiquettes, sons → trois_d.mp4
  python -m trois_d.produire publier <id>          → YouTube Shorts (public) + Telegram, épisode marqué « publie »
"""
import datetime as dt
import glob
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import types
import wave
from zoneinfo import ZoneInfo

import numpy as np
import requests
from PIL import Image, ImageDraw, ImageFont

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ETAT = os.path.join(RACINE, "data", "trois_d.json")
VOIX_GARDEES = os.path.join(RACINE, "data", "trois_d_voix")
FPS, W, H = 24, 1080, 1920
MARINE, ROUGE, BLANC = (13, 27, 62), (200, 16, 30), (255, 255, 255)
DUREE_MIN, DUREE_MAX = 27.0, 37.0      # plus court = regardé plus loin (24/12 : 46,6 % vus sur 37 s)


def police(t, g=900):
    return ImageFont.truetype(os.path.join(RACINE, "assets", "fonts", f"Inter-{g}.ttf"), t)


def episode(ident):
    """Lit EPISODE sans Blender (bpy et la base sont remplacés par des leurres)."""
    faux = types.ModuleType("trois_d.base")
    faux.__getattr__ = lambda nom: 3.141592653589793 if nom == "pi" else (lambda *a, **k: None)
    ancien = sys.modules.get("trois_d.base")
    sys.modules["trois_d.base"] = faux
    try:
        spec = importlib.util.spec_from_file_location(f"trois_d.scenes._{ident}", os.path.join(RACINE, "trois_d", "scenes", ident + ".py"))
        m = importlib.util.module_from_spec(spec)
        m.__package__ = "trois_d.scenes"
        spec.loader.exec_module(m)
        return m.EPISODE
    finally:
        if ancien:
            sys.modules["trois_d.base"] = ancien
        else:
            sys.modules.pop("trois_d.base", None)


def etat():
    with open(ETAT, encoding="utf-8") as f:
        return json.load(f)


def sauver(e):
    with open(ETAT, "w", encoding="utf-8") as f:
        json.dump(e, f, ensure_ascii=False, indent=1)
        f.write("\n")


def _aujourdhui():
    return dt.datetime.now(ZoneInfo("Europe/Paris")).date().isoformat()


CONCEPTS = ["dedans", "secret", "etsi", "exploit"]     # deux par jour, dans cet ordre : le cycle fait deux jours


def choisir(episodes=None, heure=None):
    """Prochain épisode prêt, en suivant la rotation des concepts. « deja » si le quota est atteint :
    une vidéo avant 16 h 30 (heure de Paris), deux dans la journée."""
    from zoneinfo import ZoneInfo
    if not 10 <= dt.datetime.now(ZoneInfo("Europe/Paris")).hour < 20:
        return "deja"      # le départ de secours de GitHub peut arriver en pleine nuit (29/12 : Reel sorti à 3 h)
    e = etat()["episodes"] if episodes is None else episodes
    paris = dt.datetime.now(ZoneInfo("Europe/Paris"))
    minutes = paris.hour * 60 + paris.minute if heure is None else heure
    faites = [x for x in e if x["statut"] == "publie"]
    ajd = [x.get("concept") for x in faites if x.get("publie_le") == _aujourdhui()]
    if len(ajd) >= (1 if minutes < 16 * 60 + 30 else 2):
        return "deja"
    dernier = max(faites, key=lambda x: (x.get("publie_le", ""), x.get("rang", 0)), default={}).get("concept")
    i = CONCEPTS.index(dernier) + 1 if dernier in CONCEPTS else 0
    for c in CONCEPTS[i:] + CONCEPTS[:i]:
        if c not in ajd:                        # jamais deux fois le même concept le même jour
            for x in e:
                if x["statut"] == "pret" and x.get("concept") == c:
                    return x["id"]
    return ""


# --------------------------------------------------------------------------- voix et minutage
def _script(ep):
    from lmf import finance as F
    sc = {"scenes": [{"phrases": [{"voix": F.texte_pour_voix(F.en_lettres(p["voix"])), "ecran": p["voix"], "src": p}
                                  for p in ep["phrases"]]}]}
    return sc, F.texte_voix(sc)


def voix(ident, dossier, essai=False):
    from lmf import finance as F
    from lmf import finance_rendu as R
    ep = episode(ident)
    os.makedirs(dossier, exist_ok=True)
    sc, texte = _script(ep)
    wav = os.path.join(dossier, "voix.wav")
    if essai:
        t, debuts = 0.0, []
        for c in texte:
            debuts.append(t)
            t += .24 if c in ".…:" else .12 if c == "," else .058
        fins = [d + .05 for d in debuts]
        with wave.open(wav, "wb") as w:
            w.setnchannels(1), w.setsampwidth(2), w.setframerate(44100)
            w.writeframes(b"\0\0" * int((t + .3) * 44100))
        brute, tempo = t, 1.0
    else:
        garde = os.path.join(VOIX_GARDEES, ident)
        if os.path.exists(garde + ".json") and json.load(open(garde + ".json", encoding="utf-8"))["texte"] == texte:
            g = json.load(open(garde + ".json", encoding="utf-8"))     # une voix payée n'est jamais repayée
            mp3, debuts, fins = garde + ".mp3", g["debuts"], g["fins"]
            print("Voix déjà enregistrée : réutilisée, 0 crédit.")
        else:
            restant, limite, _ = F.credits()
            if restant - len(texte) < limite * F.MARGE:
                raise SystemExit(f"Crédits ElevenLabs trop bas ({restant}/{limite}) : vidéo 3D reportée.")
            mp3, debuts, fins = F.generer_voix(texte, dossier)
            os.makedirs(VOIX_GARDEES, exist_ok=True)
            shutil.copy(mp3, garde + ".mp3")
            json.dump({"texte": texte, "debuts": debuts, "fins": fins}, open(garde + ".json", "w", encoding="utf-8"), ensure_ascii=False)
        brute = F.vers_wav(mp3, wav)
        tempo = 1.0
        if brute + 1 > DUREE_MAX:
            tempo = min(1.12, (brute + 1) / (DUREE_MAX - .3))
        elif brute + 1 < DUREE_MIN:
            tempo = max(.92, (brute + 1) / (DUREE_MIN + .3))
        if tempo != 1.0:
            brute = F.vers_wav(mp3, wav, tempo)
    R.caler(sc, texte, debuts, fins, tempo)
    phrases = sc["scenes"][0]["phrases"]
    duree = round(brute + .45, 2)       # pas de blanc à la fin : la vidéo reboucle sur la première image
    mots, plans = [], []
    for ph in phrases:
        src = ph["src"]
        rouges = {re.sub(r"\W", "", r.lower()) for r in src.get("rouge", [])}
        for m, _, t in ph["_ecran"]:
            mots.append({"m": m, "t": round(t, 3), "r": re.sub(r"\W", "", m.lower()) in rouges
                         or re.sub(r"\W", "", re.split("['’]", m.lower())[-1]) in rouges})
        mots[-1]["fin"] = True
        if not plans or plans[-1]["plan"] != src["plan"]:
            plans.append({"plan": src["plan"], "t0": max(0, round(ph["t0"] - .18, 3))})
    plans[0]["t0"] = 0
    for a, b in zip(plans, plans[1:] + [{"t0": duree + 1}]):
        a["t1"] = b["t0"]
    plans[-1]["t1"] = duree
    json.dump({"duree": duree, "fps": FPS, "plans": plans, "mots": mots},
              open(os.path.join(dossier, "timing.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{ident} : {duree} s, {len(mots)} mots, tempo {tempo:.3f}")
    return duree


# --------------------------------------------------------------------------- habillage
def groupes(mots, duree):
    """Sous-titres : 1 à 3 mots à la fois, jamais à cheval sur deux phrases."""
    g, cour = [], []
    for m in mots:
        if cour and len(" ".join(x["m"] for x in cour)) + 1 + len(m["m"]) > 17:
            g.append(cour)
            cour = []
        cour.append(m)
        if m.get("fin") or m["m"][-1] in ",….:;!?":
            g.append(cour)
            cour = []
    if cour:
        g.append(cour)
    return [(x[0]["t"], (g[i + 1][0]["t"] if i + 1 < len(g) else duree), [(re.sub(r"[.,…:;]+$", "", w["m"]).upper(), w["r"]) for w in x])
            for i, x in enumerate(g)]


def bandeau(d, y, mots, s, fond=BLANC):
    while True:
        f = police(s)
        esp = f.getlength(" ")
        lo = sum(f.getlength(m) for m, _ in mots) + esp * (len(mots) - 1)
        if lo <= 900 or s < 40:
            break
        s -= 4
    x = (W - lo) / 2
    d.rectangle((x - 26, y - s * .68, x + lo + 26, y + s * .68), fill=fond)
    for m, r in mots:
        d.text((x, y), m, font=f, fill=ROUGE if r else MARINE, anchor="lm")
        x += f.getlength(m) + esp


def etiquette(d, texte, px, py, cote, age):
    f = police(36, 800)
    lo, k = f.getlength(texte) + 36, min(1, age / 5)
    hb = 62
    if cote in "gd":
        x = px + 110 if cote == "d" else px - 110 - lo
        x, y = max(40, min(W - 40 - lo, x)), max(330, min(1230, py - 70))
        ancre = (x if x > px else x + lo, y)
    else:
        x, y = max(40, min(W - 40 - lo, px - lo / 2)), py - 120 if cote == "h" else py + 120
        ancre = (px, y)
    d.line((px, py, px + (ancre[0] - px) * k, py + (ancre[1] - py) * k), fill=BLANC, width=5)
    d.ellipse((px - 11, py - 11, px + 11, py + 11), fill=BLANC, outline=ROUGE, width=5)
    if k >= 1:
        d.rectangle((x, y - hb / 2, x + lo, y + hb / 2), fill=MARINE)
        d.text((x + 18, y), texte, font=f, fill=BLANC, anchor="lm")


def monter(ident, dossier, sortie=None):
    from lmf import finance as F
    ff = F.ffmpeg()
    ep = episode(ident)
    T = json.load(open(os.path.join(dossier, "timing.json"), encoding="utf-8"))
    total = round(T["duree"] * T["fps"])
    morceaux = sorted(glob.glob(os.path.join(dossier, "**", "morceau_*.mp4"), recursive=True), key=os.path.basename)
    etiq = {}
    for f in glob.glob(os.path.join(dossier, "**", "etiquettes_*.json"), recursive=True):
        etiq.update(json.load(open(f, encoding="utf-8")))
    if len(etiq) != total:
        raise SystemExit(f"Images manquantes : {len(etiq)} sur {total}")
    subs = groupes(T["mots"], T["duree"])
    logo = Image.open(os.path.join(RACINE, "assets", "logo_pin.png")).convert("RGBA")
    logo = logo.resize((92, round(92 * logo.height / logo.width)))
    muet = os.path.join(dossier, "muet.mp4")
    enc = subprocess.Popen([ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", muet], stdin=subprocess.PIPE)
    f, age, sons, vus = 0, {}, [], set()
    for mo in morceaux:
        dec = subprocess.Popen([ff, "-loglevel", "error", "-i", mo, "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                               stdout=subprocess.PIPE)
        while True:
            b = dec.stdout.read(W * H * 3)
            if len(b) < W * H * 3:
                break
            t = f / FPS
            im = Image.frombytes("RGB", (W, H), b)
            d = ImageDraw.Draw(im)
            ici = etiq[str(f)]
            age = {x[0]: age.get(x[0], 0) + 1 for x in ici}
            for texte, px, py, cote in ici:
                if texte not in vus:
                    vus.add(texte)
                    sons.append((t, "pop"))
                if 40 < px < W - 40 and 0 < py < H:
                    etiquette(d, texte, px, py, cote, age[texte])
            if t < T["plans"][0]["t1"] and ep.get("accroche"):
                for i, (l, r) in enumerate(ep["accroche"]):
                    bandeau(d, 300 + 132 * i, [(l, r)], 92)
                y3, f3 = 300 + 132 * len(ep["accroche"]) - 14, police(36, 800)      # fond marine : lisible sur toutes les images
                l3 = f3.getlength("ANIMATION 3D") / 2 + 20
                d.rectangle((W / 2 - l3, y3 - 29, W / 2 + l3, y3 + 29), fill=MARINE)
                d.text((W / 2, y3), "ANIMATION 3D", font=f3, fill=BLANC, anchor="mm")
            if t > T["duree"] - 2.2:            # signature discrète, comme une fin d'épisode : pas de gros « abonne-toi »
                fs, ts = police(38, 800), "2 HISTOIRES DE FRANCE PAR JOUR"
                ls = fs.getlength(ts) / 2 + 22
                d.rectangle((W / 2 - ls, 270, W / 2 + ls, 334), fill=MARINE)
                d.text((W / 2, 302), ts, font=fs, fill=BLANC, anchor="mm")
            for a, z, mots in subs:
                if a <= t < z:
                    bandeau(d, 1390, mots, 78 if t - a > .07 else 70)
            im.paste(logo, (54, 150), logo)
            enc.stdin.write(im.tobytes())
            f += 1
        dec.wait()
    enc.stdin.close()
    if enc.wait() or f != total:
        raise SystemExit(f"Montage raté : {f} images sur {total}")
    sons += [(max(0, p["t0"] - .12), "whoosh") for p in T["plans"][1:]] + [(.05, "thud")]
    n = int(T["duree"] * 44100)
    with wave.open(os.path.join(dossier, "voix.wav")) as w:
        v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    mix = np.zeros(n, dtype=np.float32)
    mix[:min(n, len(v))] = v[:n]
    mix += F.bruitages(sons, T["duree"])[:n] * .55
    son = os.path.join(dossier, "mix.wav")
    with wave.open(son, "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(44100)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    mus = os.path.join(RACINE, "assets", "musique", ep.get("musique", "medieval-calm.mp3"))
    sortie = sortie or os.path.join(RACINE, "trois_d.mp4")
    fin = T["duree"]
    subprocess.run([ff, "-y", "-loglevel", "error", "-i", muet, "-i", son, "-stream_loop", "-1", "-i", mus, "-filter_complex",
                    f"[2:a]aresample=44100,loudnorm=I=-33,atrim=0:{fin},afade=t=out:st={fin - .3}:d=0.3[m];[1:a]aresample=44100[v];"
                    "[v][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-t", str(fin),
                    "-movflags", "+faststart", sortie], check=True)
    print(f"Montée : {sortie} ({os.path.getsize(sortie) // 1024} Ko, {fin} s)")
    return sortie


def essai_montage():
    """Vrai montage de 3 s avec des images unies : une erreur de montage se voit avant de calculer une heure d'images (25/12)."""
    import tempfile
    from lmf import finance as F
    ident = next((x["id"] for x in etat()["episodes"] if x["statut"] == "pret"), etat()["episodes"][0]["id"])
    with tempfile.TemporaryDirectory() as d:
        duree = 3.37
        n = round(duree * FPS)
        subprocess.run([F.ffmpeg(), "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"color=gray:s=270x480:r={FPS}", "-frames:v", str(n),
                        "-pix_fmt", "yuv420p", os.path.join(d, "morceau_01.mp4")], check=True)
        json.dump({str(i): [["ESSAI", 500, 900, "d"]] for i in range(n)}, open(os.path.join(d, "etiquettes_01.json"), "w"))
        json.dump({"duree": duree, "fps": FPS, "plans": [{"plan": 0, "t0": 0, "t1": 1.5}, {"plan": 1, "t0": 1.5, "t1": duree}],
                   "mots": [{"m": "Essai", "t": .1, "r": False}, {"m": "montage", "t": 1.6, "r": True, "fin": True}]},
                  open(os.path.join(d, "timing.json"), "w"))
        with wave.open(os.path.join(d, "voix.wav"), "wb") as w:
            w.setnchannels(1), w.setsampwidth(2), w.setframerate(44100)
            w.writeframes((np.sin(np.arange(int(2.9 * 44100)) / 20) * 9000).astype(np.int16).tobytes())
        sortie = monter(ident, d, os.path.join(d, "essai.mp4"))
        if os.path.getsize(sortie) < 5000:
            raise SystemExit("Montage d'essai vide")


# --------------------------------------------------------------------------- publication
def _telegram(methode, fichier=None, **data):
    jeton = os.environ.get("TELEGRAM_TOKEN", "")
    from lmf import prive
    chat = prive.telegram_chat()
    if not jeton or not chat:
        return
    try:
        kw = {"files": {"video": ("maquette.mp4", open(fichier, "rb"), "video/mp4")}} if fichier else {}
        r = requests.post(f"https://api.telegram.org/bot{jeton}/{methode}", data={"chat_id": chat, **data}, timeout=300, **kw)
        if not r.ok:
            print("Telegram :", r.text[:200])
    except requests.RequestException as ex:
        print("Telegram :", type(ex).__name__)


REEL_INSTAGRAM = False     # coupé par Mathis le 29/12 : la 3D ne sort plus sur l'Instagram du média, YouTube continue


def _reel_instagram(ep, video, episodes):
    """Une vidéo 3D par jour aussi en Reel Instagram (Mathis, 26/12). Un échec ici ne bloque jamais YouTube."""
    if not REEL_INSTAGRAM:
        return None
    if any(x.get("publie_le") == _aujourdhui() and x.get("reel") for x in episodes):
        return None
    try:
        from lmf import instagram as IG, reels
        legende = ep["description"] + "\n\n" + " ".join(ep["hashtags"])
        deja = IG.deja_publie(legende)
        if deja:
            return deja
        copie = os.path.join(os.path.dirname(os.path.abspath(video)), f"video3d-{ep['id']}.mp4")
        shutil.copy(video, copie)
        return IG.publier_reel(reels.heberger(copie), legende, essai=False)
    except Exception as ex:
        print(f"Reel Instagram impossible ({type(ex).__name__})")     # journal public : pas de détail
        return None


def publier(ident, video=None, en_ligne=True):
    video = video or os.path.join(RACINE, "trois_d.mp4")
    ep = episode(ident)
    desc = (ep["description"] + "\n\n" + " ".join(ep["hashtags"]) + "\n\nAnimation 3D réalisée avec Blender. Sources :\n"
            + "\n".join(ep["sources"]))
    lien = None
    if en_ligne:
        from lmf import youtube as Y
        titre = Y.titre_short(ep["titre"])
        jeton = Y._jeton()
        lien = Y.deja_publie(titre, jeton, Y.chaine(jeton)["uploads"])
        if not lien:
            # jamais programmée : une vidéo prête est publique tout de suite (Mathis, 24/12)
            vid = Y.envoyer(video, titre, desc, [h.lstrip("#") for h in ep["hashtags"]], statut="public")
            lien = f"https://youtube.com/shorts/{vid}"
        e = etat()
        reel = _reel_instagram(dict(ep, id=ident), video, e["episodes"])
        for x in e["episodes"]:
            if x["id"] == ident and reel:
                x["reel"] = reel
            if x["id"] == ident:
                x.update(statut="publie", publie_le=_aujourdhui(), lien=lien, rang=sum(y["statut"] == "publie" for y in e["episodes"]))
        sauver(e)
        reste = sum(x["statut"] == "pret" for x in e["episodes"])
        leg = f"🏰 Vidéo 3D en ligne sur YouTube : {ep['titre']}\n{lien}\n" + (f"Reel Instagram : {reel}\n" if reel else "") + f"\nStock : {reste} épisode(s) d'avance."
    else:
        leg = f"🏰 Essai vidéo 3D (non publiée) : {ep['titre']}"
    _telegram("sendVideo", video, caption=leg, supports_streaming="true")
    if en_ligne:
        _telegram("sendMessage", text="📋 Légende si tu la postes aussi sur TikTok :\n\n" + ep["description"] + "\n\n" + " ".join(ep["hashtags"]))
    print("OK", lien or "(non publiée)")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "choisir":
        print(choisir())
    elif a[0] == "essai-montage":
        essai_montage()
    elif a[0] == "voix":
        voix(a[1], a[2], "--essai" in a)
    elif a[0] == "monter":
        monter(a[1], a[2])
    elif a[0] == "publier":
        publier(a[1], en_ligne="--essai" not in a)
