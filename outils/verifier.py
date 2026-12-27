"""Vérification avant/après chaque modification du repo : python outils/verifier.py
Échoue (code 1) si un fichier est cassé, mal placé (ex. prospection.py envoyé à la place de contenu.py)
ou si un JSON de data/ est illisible. Lancé aussi automatiquement par GitHub à chaque modification."""
import ast
import glob
import importlib
import json
import os
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
erreurs = []

# 1) Chaque module contient bien ses fonctions principales (détecte un fichier envoyé au mauvais endroit)
ATTENDU = {
    "main": ["commande_preparer", "creer_carrousel"],
    "contenu": ["rediger_carrousel", "rediger_actu", "choisir_images"],
    "prospection": ["generer_du_jour", "lire_telegram", "envoyer"],
    "render": ["slide_couverture", "slide_actu"],
    "paris": ["publier_du_jour", "slide_finale"],
    "images": ["wikimedia", "candidats"],
    "config": [],
    "gemini": ["json_", "texte"],
}
for nom, fonctions in ATTENDU.items():
    chemin = os.path.join(RACINE, "lmf", nom + ".py")
    try:
        arbre = ast.parse(open(chemin, encoding="utf-8").read(), chemin)
    except SyntaxError as ex:
        erreurs.append(f"lmf/{nom}.py : erreur de syntaxe ligne {ex.lineno} ({ex.msg})")
        continue
    definies = {n.name for n in arbre.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    manquantes = [f for f in fonctions if f not in definies]
    if manquantes:
        erreurs.append(f"lmf/{nom}.py ne contient pas {', '.join(manquantes)} : mauvais fichier envoyé ?")

# 2) Tous les fichiers Python se compilent
for chemin in glob.glob(os.path.join(RACINE, "lmf", "*.py")) + glob.glob(os.path.join(RACINE, "outils", "*.py")) \
        + glob.glob(os.path.join(RACINE, "trois_d", "**", "*.py"), recursive=True):
    try:
        compile(open(chemin, encoding="utf-8").read(), chemin, "exec")
    except SyntaxError as ex:
        erreurs.append(f"{os.path.relpath(chemin, RACINE)} : erreur de syntaxe ligne {ex.lineno} ({ex.msg})")

# 3) Noms inconnus (fautes de frappe, variable oubliée) : pyflakes si disponible
try:
    from pyflakes import api, reporter
    import io
    sortie = io.StringIO()
    api.checkRecursive([os.path.join(RACINE, "lmf")], reporter.Reporter(sortie, sortie))
    for ligne in sortie.getvalue().splitlines():
        if "undefined name" in ligne:
            erreurs.append(os.path.relpath(ligne, RACINE) if ligne.startswith(RACINE) else ligne)
except ImportError:
    print("(pyflakes absent : contrôle des noms inconnus sauté)")

# 4) Les modules s'importent
for nom in ATTENDU:
    try:
        importlib.import_module(f"lmf.{nom}")
    except Exception as ex:
        erreurs.append(f"import lmf.{nom} impossible : {type(ex).__name__}: {ex}")

# 5) Les JSON de data/ sont lisibles
for chemin in glob.glob(os.path.join(RACINE, "data", "**", "*.json"), recursive=True):
    try:
        json.load(open(chemin, encoding="utf-8"))
    except Exception as ex:
        erreurs.append(f"{os.path.relpath(chemin, RACINE)} illisible : {ex}")

# 6) Vidéos 3D : chaque épisode en stock a sa scène complète
try:
    from trois_d import produire
    for x in produire.etat()["episodes"]:
        ep = produire.episode(x["id"])
        manque = [k for k in ("titre", "phrases", "description", "hashtags", "sources") if not ep.get(k)]
        nb = sum(len(p["voix"].split()) for p in ep["phrases"])
        if x["statut"] == "pret" and x.get("concept") not in produire.CONCEPTS:
            erreurs.append(f"trois_d/{x['id']} : concept « {x.get('concept')} » inconnu ({', '.join(produire.CONCEPTS)})")
        if manque or not 60 <= nb <= 125:
            erreurs.append(f"trois_d/{x['id']} : manque {manque}, {nb} mots (60 à 125 attendus)")
except Exception as ex:
    erreurs.append(f"vidéos 3D : {type(ex).__name__}: {ex}")

# 7) Rien de privé dans ce dépôt public (la prospection vit dans lmf-prive)
for nom in ("prospection.json", "prospects_claude.json"):
    if os.path.exists(os.path.join(RACINE, "data", nom)):
        erreurs.append(f"data/{nom} ne doit JAMAIS être ici (dépôt public) : sa place est dans le dépôt privé lmf-prive")
for chemin in glob.glob(os.path.join(RACINE, "data", "veille", "*")):
    texte = open(chemin, encoding="utf-8").read()
    if '"prospection":' in texte or "## Prospection" in texte or "## Audit automatique" in texte:
        erreurs.append(f"{os.path.relpath(chemin, RACINE)} contient de la prospection : seulement dans lmf-prive")

if erreurs:
    print("❌ PROBLÈMES :\n- " + "\n- ".join(erreurs))
    sys.exit(1)
print("✅ Tout est en ordre.")
