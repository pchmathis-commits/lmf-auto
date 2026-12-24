# Vidéos 3D quotidiennes — « La France en maquette »

Short YouTube de 30 à 40 s, un par jour, sur la chaîne du Média Français. Concept : montrer ce que personne ne peut voir
(monument disparu, machine ouverte en deux, chose à taille réelle). Signature : maquette de musée de nuit, **tout ce qui est tranché est rouge**,
personnages = pions d'échecs (rouge, noir, ivoire, laiton) à l'échelle 1,70 m.

## Fabrication (workflow « Vidéo 3D (YouTube) », nuit, gratuit)
voix ElevenLabs (~600 crédits) → 30 morceaux calculés en parallèle (Blender/Cycles) → montage → YouTube programmé à 18 h + Telegram.
Prend le 1er épisode `pret` de `data/trois_d.json`. Une voix payée est gardée dans `data/trois_d_voix/` et jamais repayée.

## Ajouter un épisode
1. `trois_d/scenes/<id>.py` : `EPISODE`, `construire(B)`, `etat(B, plan, u)` (modèle : `bastille.py` ; outils : `base.py`).
   - 80 à 110 mots, 7 à 10 phrases courtes, chaque phrase liée à un `plan` ; accroche visuelle dès la 1re image.
   - `etat` replace TOUT à chaque image (les images sont calculées dans le désordre) : aucune mémoire d'une image à l'autre.
   - Hasard toujours avec `random.seed(...)` dans `construire`, jamais dans `etat`.
   - Étiquettes : `(texte, point 3D, côté)`, côté = g, d, h (dessus) ou b (dessous). Les sous-titres occupent y ≈ 1300-1480 : rien d'important là.
2. Chaque chiffre vient d'une source sérieuse, notée dans `sources`. Ce qui est inventé (décor, mobilier) est dit « schématique » dans la description.
3. Contrôle sur images fixes, à regarder une par une :
   `python -m trois_d.produire voix <id> /tmp/t --essai` puis
   `python -m trois_d.rendre <id> /tmp/t/timing.json /tmp/t/images --images 20,120,… --pct 40` (Python 3.13 avec `bpy==5.3.1`).
4. Ajouter `{"id", "titre", "statut": "pret"}` à la fin de `data/trois_d.json`, `python3 outils/verifier.py`, pousser.
5. Essai complet sans publier : lancer le workflow avec `episode=<id>`, `publier=non` ; aperçu dans la branche `apercu-3d` (planche.jpg, apercu.mp4).
   Publier cette vidéo sans recalcul : `publier=oui`, `reprendre=<numéro du calcul>`.
