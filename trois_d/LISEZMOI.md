# Vidéos 3D quotidiennes — « La France en maquette »

Short YouTube de 28 à 35 s, deux par jour (deux concepts différents), sur la chaîne du Média Français. Concept : montrer ce que personne ne peut voir
(monument disparu, machine ouverte en deux, chose à taille réelle). Signature : maquette de musée de nuit, **tout ce qui est tranché est rouge**,
personnages = pions d'échecs (rouge, noir, ivoire, laiton) à l'échelle 1,70 m.

## La recette (24/12/2026, tirée des Shorts qui marchent vraiment ; relevé : branche `veille-shorts`)
Constat : « monument reconstruit en 3D » et « vue en coupe » plafonnent à quelques milliers de vues. Les millions vont aux
« et si… », aux secrets cachés, aux exploits impossibles et aux situations où le spectateur est le héros. La 3D sert l'histoire, elle n'est pas le sujet.

**Interdit** : « on a ouvert », « on a reconstruit », « on a retrouvé »… Mathis y a cru pour de vrai. Aucun titre, texte ou phrase ne doit laisser
penser que c'est réel. La mention « ANIMATION 3D » s'affiche toute seule. Interdit aussi : « ce lieu », « cet homme » sans le nommer (le sujet est nommé dès l'accroche),
le suspense en plusieurs épisodes, un fait non sourcé, une exagération.

## Les quatre concepts (deux par jour, le cycle dure deux jours)
Jour A : `dedans` vers 12 h 15, `secret` vers 18 h 15. Jour B : `etsi`, puis `exploit`. Puis on recommence. Le robot suit cette rotation tout seul avec le champ `concept`.
1. **`dedans` — Tu es dedans.** Le spectateur est coincé, il doit s'en sortir. « Tu es enfermé à la Bastille : comment tu sors ? » (`evasion.py`, `redoutable.py`). Le pion rouge, c'est lui.
2. **`secret` — Le secret de…** Un lieu que tout le monde connaît cache une chose que presque personne ne connaît (`cordouan.py`). On la promet à la première seconde, on descend ou on monte vers elle, on la montre.
3. **`etsi` — Et si…** Deux choses connues mises ensemble à la vraie échelle, calcul exact, résultat inattendu. « Et si le porte-avions Charles-de-Gaulle se garait sur les Champs-Élysées ? » C'est la comparaison de tailles, le ressort qui a fait 1 million de vues, sans revenir aux cartes.
4. **`exploit` — L'exploit impossible.** Un Français ou une équipe réussit ce que tout le monde croyait impossible, étape par étape, chaque étape plus dure (dresser l'obélisque de la Concorde…). Héroïsme et armée historique sont aussi ce qui marche le mieux sur notre Instagram.

**Jamais les anciens concepts de la chaîne** (3e guerre mondiale, Battle Royal, « devine l'empire », cartes de pays drôles, 2022-2024) : Mathis ne veut pas y revenir. Comparer seulement les vidéos 3D entre elles.

## Écrire un Short qui fait s'abonner (objectif : le plus d'abonnés possible, rêve de Mathis : 100 000)
YouTube montre chaque Short à un petit groupe, regarde s'il reste ou s'il balaye, puis élargit ou arrête. Publier plus ne donne aucun bonus : chaque vidéo doit être bonne.
1. **Titre et première image d'abord, script ensuite** (méthode MrBeast). Si l'idée ne tient pas en une phrase qui donne envie, on change d'idée. L'image 1 montre déjà la promesse du titre : en mouvement, personnage dans le pétrin, jamais un bâtiment vu de loin.
2. **Phrase 1, moins de 3 s** : la situation ou la question, avec le nom du sujet.
3. **Ça monte.** Chaque plan est plus dur, plus haut ou plus surprenant que le précédent. « Mais », « alors », « sauf que », jamais une liste de dimensions. Nouveau plan toutes les 2,5 à 4 s.
4. **Un retournement au milieu** (vers 15 s) qui relance l'attention : l'obstacle qu'on n'attendait pas.
5. **Aucune seconde morte.** Une phrase qui peut sauter sans rien perdre saute. Un seul chiffre fort par plan, 5 au maximum.
6. **La promesse est tenue**, avec une preuve réelle quand elle existe (« son échelle existe toujours, au musée Carnavalet »).
7. **La fin reboucle** : la dernière phrase ramène à la première image ou pose une question courte et facile à trancher (« Toi, tu serais resté ? »). Pas de blanc, pas d'au revoir.
8. **Pas de gros appel à s'abonner.** Ce qui fait s'abonner : un univers qu'on reconnaît (maquette de nuit, coupes rouges, le pion rouge, même voix), et l'envie de la suivante. Le montage affiche seulement une petite signature « 2 histoires de France par jour » pendant les 2,2 dernières secondes : laisser le haut du dernier plan dégagé (y < 340).
9. **Améliorer une seule chose par vidéo**, notée dans le champ `test` de `data/trois_d.json` (ex. « question posée dès la première seconde »), pour savoir ce qui a marché.
Longueur : 28 à 35 s, 70 à 88 mots (la première vidéo, 37 s, n'était regardée qu'à 46,6 % ; viser 70 %). Titre : 60 caractères maximum, une question ou un secret, le nom du lieu dedans.

**Économie** : un décor sert à deux ou trois vidéos de concepts différents (la Bastille : `bastille.py` puis `evasion.py`). Réutiliser avant de construire. Tour Eiffel complète et démontable : `decor_eiffel.py` ; Paris vu d'en haut : `_ville` dans `appartement.py`.  Monoplan, parachute, campagne vue du ciel et nuages : `decor_ciel.py` (`pegoud.py`). Mont-Saint-Michel complet, avec grève et mer : `decor_mont.py` (`colombat.py`). Palais Garnier tranché en entier (salle, scène, dessous, cuve), barque et pompes à vapeur : `decor_opera.py` (`opera.py`). Terre, Lune, station spatiale, étoiles et sommet du mont Blanc : `decor_espace.py` (`pile.py`). Gorge à falaises, grandes chutes d'eau, foule sur les rives, corde et haubans mobiles, vapeur à aubes : `decor_niagara.py` (`blondin.py`). Dirigeable de 1901 (ballon gonflé ou crevé, quille, nacelle, hélice), montre géante de 30 minutes, canotier : `decor_dirigeable.py` ; terrain de Saint-Cloud, hangar, cour du Trocadéro : `scenes/dirigeable.py`. Château-Gaillard complet (châtelet, basse-cour, haute cour festonnée, donjon, fossés, Seine), tour et rempart qui s'écroulent bloc par bloc, machine de siège, tentes, échelles : `decor_gaillard.py` ; mine et latrines en coupe, soldats casqués, poussière : `scenes/gaillard.py`. Phare en mer en deux moitiés, houle animée, gerbes d'écume, flammes, fumée, braises, pluie : `decor_phare.py` (`armen.py`). Notre-Dame de Paris complète (flèche démontable, charpente, façade, coq fermé/ouvert/cabossé), île de la Cité : `decor_notredame.py` (`coq.py`). Biplan de 1919 détaillé : `biplan_v` dans `decor_ciel.py` ; place de l'Étoile entière, tramway ouvert, pont sur la rivière, salle de projection : `scenes/arche.py`. Versailles en maison de poupée (chambre de la Reine et porte cachée, passage, Œil-de-bœuf, chambre et passage du Roi, escalier de la Reine) : `decor_versailles.py` (`porte.py`). Fer en fusion, balance géante, mini tours Eiffel : `scenes/fonte.py`. Mer calme à n'importe quelle hauteur, tranchée ou non (Paris englouti), mouettes : `decor_mer.py` ; butte Montmartre et basilique, verres géants, colonnes des villes : `scenes/glace.py`. Paris souterrain (carrefour à deux arches, mur d'ossements, labyrinthe vu du dessus, ville et galeries superposées, coupe rue + galerie + escalier de 130 marches, pavillon d'octroi), plaque de rue, lanterne, réverbère : `decor_catacombes.py` (`catacombes.py`). Un objet transparent devant le ciel vide grésille : mettre un plan de ciel derrière (voir `fonte.py`).

**Repéré le 26/12 chez une chaîne française d'histoire en 3D** (« Avant nous », captures envoyées par Mathis ; 17 vidéos visibles, médiane environ 3 000 vues, 5 vidéos entre 37 000 et 128 000). S'inspirer des ressorts, jamais copier un sujet, un texte, un plan ou leur habillage (crème, doré, titres à empattements) :
- Paris du quotidien, méconnaissable : un pont couvert de 68 maisons (54 k), un palais disparu (74 k), une station de métro en 1910 (37 k). À tester dans `secret` : un endroit où l'on passe tous les jours, et ce qu'il y avait à sa place. La phrase 1 donne le détail concret et surprenant, pas la date.
- Un choix à faire dès la première image (« gauche ou droite ? », 77 k). À tester dans `dedans` et `exploit` : deux options, on ne donne la bonne réponse qu'à la fin.
- Un sujet lié à l'actualité du moment (vitraux de Notre-Dame, 128 k). À tester quand une date ou un événement s'y prête, sans politique.
- Image : ciel et lumière travaillés (crépuscule, brume, fenêtres allumées), matières visibles. Viser cette richesse en gardant nos signatures : pions, coupes rouges, bleu nuit.
Ce ne sont que des pistes : la même chaîne a aussi des vidéos sur Paris à 1 000 vues.

**Résultats par concept** : branche `etat`, `etat.json`, `yt.suivi_3d` (vues, j'aime, commentaires de chaque vidéo 3D).

## Fabrication (workflow « Vidéo 3D (YouTube) », deux fois par jour, gratuit)
voix ElevenLabs (~600 crédits) → 30 morceaux calculés en parallèle (Blender/Cycles) → montage → YouTube public tout de suite (jamais programmé) + Telegram ; départs vers 11 h 05 et 17 h 05, en ligne vers 12 h 15 et 18 h 15.
Prend dans `data/trois_d.json` le premier épisode `pret` du concept suivant dans la rotation ; jamais plus d'une vidéo avant 16 h 30 ni plus de deux par jour. Une voix payée est gardée dans `data/trois_d_voix/` et jamais repayée.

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
4. Ajouter `{"id", "titre", "statut": "pret", "concept", "test"}` à la fin de `data/trois_d.json`, `python3 outils/verifier.py`, pousser.
5. Essai complet sans publier : lancer le workflow avec `episode=<id>`, `publier=non` ; aperçu dans la branche `apercu-3d` (planche.jpg, apercu.mp4).
   Publier cette vidéo sans recalcul : `publier=oui`, `reprendre=<numéro du calcul>`.
