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
for chemin in glob.glob(os.path.join(RACINE, "lmf", "*.py")) + glob.glob(os.path.join(RACINE, "outils", "*.py")):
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

if erreurs:
    print("❌ PROBLÈMES :\n- " + "\n- ".join(erreurs))
    sys.exit(1)
print("✅ Tout est en ordre.")
