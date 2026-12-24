# Vidéos 3D quotidiennes — « La France en maquette »

Short YouTube de 28 à 35 s, un par jour, sur la chaîne du Média Français. Concept : montrer ce que personne ne peut voir
(monument disparu, machine ouverte en deux, chose à taille réelle). Signature : maquette de musée de nuit, **tout ce qui est tranché est rouge**,
personnages = pions d'échecs (rouge, noir, ivoire, laiton) à l'échelle 1,70 m.

## La recette (24/12/2026, tirée des Shorts qui marchent vraiment ; relevé : branche `veille-shorts`)
Constat : « monument reconstruit en 3D » et « vue en coupe » plafonnent à quelques milliers de vues. Les millions vont aux
« et si… », aux secrets cachés, aux exploits impossibles et aux situations où le spectateur est le héros. La 3D sert l'histoire, elle n'est pas le sujet.

**Interdit** : « on a ouvert », « on a reconstruit », « on a retrouvé »… Mathis y a cru pour de vrai. Aucun titre, texte ou phrase ne doit laisser
penser que c'est réel. La mention « ANIMATION 3D » s'affiche toute seule. Interdit aussi : « ce lieu », « cet homme » sans le nommer (le sujet est nommé dès l'accroche),
le suspense en plusieurs épisodes, un fait non sourcé, une exagération.

Quatre formats, à alterner (jamais deux fois le même d'affilée) :
1. **Tu es dedans** : « Tu es enfermé à la Bastille : comment tu sors ? » (modèle : `evasion.py`, `redoutable.py`).
2. **Le secret de…** : une pièce, un mécanisme, un passage caché dans un lieu connu (modèle : `cordouan.py`).
3. **Et si…** : une hypothèse calculée et honnête (la tour Eiffel posée au fond de la fosse…, la France à sa vraie taille ailleurs dans le monde :
   la géographie est ce qui a fait les records de la chaîne, 1 à 2 millions de vues).
4. **Comment ils ont fait ?** : un exploit qui paraît impossible, étape par étape (dresser l'obélisque de la Concorde, déplacer un bâtiment…).

Script (28 à 35 s, 70 à 88 mots ; mesuré : la première vidéo, 37 s, n'était regardée qu'à 46,6 %, viser 70 %) :
- Phrase 1 (moins de 3 s) : la situation ou la question, avec le nom du sujet. Image 1 : déjà en mouvement, un personnage dans le pétrin, pas un bâtiment vu de loin.
- Un nouveau plan toutes les 2,5 à 4 s (8 à 11 plans) ; chaque plan pose un obstacle ou révèle quelque chose. « Mais », « alors », « sauf que », jamais une liste de dimensions.
- Un seul chiffre fort par plan, 5 au maximum dans la vidéo. Parler à « tu » dès qu'on peut.
- Une chute (retournement ou preuve réelle : « son échelle existe toujours, au musée Carnavalet »), puis si possible une question courte qui donne envie de commenter. Le montage ajoute « Une histoire par jour, abonne-toi » sur les 2,6 dernières secondes : laisser le haut du dernier plan dégagé.
- Le même personnage rouge du début à la fin : c'est lui qu'on suit.
- **Jamais les anciens concepts de la chaîne** (3e guerre mondiale, Battle Royal, « devine l'empire », cartes de pays drôles, 2022-2024) : Mathis ne veut pas y revenir, même si leurs vues sont les plus hautes du relevé « nous ». Comparer seulement les vidéos 3D entre elles. Objectif : 50 000 abonnés fin juin 2027.
Titre : 60 caractères maximum, une question ou un secret, le nom du lieu dedans.

## Fabrication (workflow « Vidéo 3D (YouTube) », après-midi, gratuit)
voix ElevenLabs (~600 crédits) → 30 morceaux calculés en parallèle (Blender/Cycles) → montage → YouTube public tout de suite (jamais programmé) + Telegram ; départ vers 15 h 05, en ligne vers 16 h.
Prend le 1er épisode `pret` de `data/trois_d.json`. Une voix payée est gardée dans `data/trois_d_voix/` et jamais repayée.

## Ajouter un épisode
1. `trois_d/scenes/<id>.py` : `EPISODE`, `construire(B)`, `etat(B, plan, u)` (modèle : `evasion.py` ; outils : `base.py`).
   - 70 à 88 mots, 8 à 10 plans, chaque phrase liée à un `plan` ; suivre la recette ci-dessus.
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
