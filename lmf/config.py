"""Réglages du Média Français – automatisation.

Tout ce qui se règle sans toucher au reste du code est ici.
Les secrets (clés, URL du Sheet) viennent des « Secrets » GitHub,
jamais de ce fichier.
"""
import os

# --- Rythme -----------------------------------------------------------------
CARROUSELS_PAR_JOUR = 3          # créneaux définis dans .github/workflows/carrousel.yml
ACTUS_PAR_JOUR = 2               # créneaux définis dans .github/workflows/actu.yml
DELAI_AVANT_PUBLICATION_MIN = 45   # temps laissé pour supprimer un post après le mail
VERIFICATION_AUTO = False        # True = relecture par Gemini + Google (coûte beaucoup de quota)

SERIE_ACTIVE = False   # « Les Français cachés » : arrêtée le 13/11 (épisodes sous 25 000 vues)

# Planning du lendemain, préparé chaque soir vers 21 h (heure de PUBLICATION, type de post)
# types : carrousel · actu · actu_carrousel. Le carrousel du soir (après 16 h) est « Les Français cachés ».
PLANNING = [
    ("09:00", "carrousel"),
    ("11:30", "actu"),
    # ("15:00", "actu_carrousel"),  # en pause 2 semaines (test 4 posts/jour, depuis le 21/11) : les actus
    #                                  régionales en carrousel faisaient 7 à 23K vues
    # ("13:00", "reel"),      # EN PAUSE depuis le 05/12 (audit : ~120 vues par Reel, sous le seuil de 10K)
    ("18:30", "carrousel"),   # carrousel classique (tendance / armée-souveraineté), plus la série
    ("20:30", "reserve"),     # carrousel écrit par Claude (26/12) : pas d'appel Gemini, dont le quota est déjà épuisé le soir
]
JOURS_SANS_ACTU = [6]         # dimanche : carrousel à 11 h 30 aussi → 6 images d'actu sur 28 posts, environ 20 % (Mathis, 26/12)
JOURS_MOYEN_AGE = [1, 4]      # mardi et vendredi soir : carrousel « Moyen Âge et mystères » de la réserve


def planning(jour):
    """Planning d'une date : l'actu devient un carrousel de la réserve les jours sans actu."""
    return [(h, "reserve" if t == "actu" and jour.weekday() in JOURS_SANS_ACTU else t) for h, t in PLANNING]


# --- Contenu ----------------------------------------------------------------
SLIDES_PAR_CARROUSEL = 10        # couverture + 8 slides + slide finale (max API Instagram : 10)
MOTS_MAX_PAR_SLIDE = 16
ABONNES_AFFICHES = "210K"        # affiché sur la slide finale
COMPTE = "@lemediafrancais"

# Sujets interdits en automatique (garde-fou)
SUJETS_INTERDITS = [
    "politique actuelle", "élections", "partis politiques", "religion (débat)",
    "faits divers violents", "crimes", "terrorisme", "guerre en cours",
    "immigration (débat)", "santé (conseils médicaux)",
]

# Requêtes d'actualité (Google Actualités, en français, dernières 24 h)
REQUETES_ACTU = [
    "patrimoine France",
    "monument historique restauration",
    "découverte archéologique France",
    "village France insolite",
    "château France",
    "tradition régionale France",
    "musée France exposition",
    "île insolite France",
    "fort militaire France patrimoine",
    "armée française insolite",
    "record France",
    "trésor découvert France",
    "savoir-faire français monde",
]
# Actus écartées d'office (26/12) : beaucoup de vues parfois, mais 0 à 4 abonnés (ACPR, dette, Trenitalia, Loto du patrimoine)
ACTU_INTERDITE = (r"\b(ACPR|AMF|Insee|dette|d[ée]ficit|fiscal\w*|fiscalit[ée]|imp[ôo]ts?|taxes?|amendes?|bl[âa]me|sanctions?|"
                  r"[ée]pargne|inflation|Bourse|CAC ?40|actionnaires?|chiffre d.affaires|r[ée]sultats? (?:net|financier|annuel)s?|"
                  r"bilan financier|pertes? (?:nette|financi[èe]re)s?|banque postale|r[ée]glement\w*|loto du patrimoine|dotation)\b")

# --- Direction artistique --------------------------------------------------
LARGEUR, HAUTEUR = 1080, 1350
BLEU_MARINE = (6, 30, 97)        # #061E61
ROUGE = (252, 7, 0)              # #FC0700
BLANC = (255, 255, 255)
POLICE_URL = "https://github.com/google/fonts/raw/main/ofl/montserrat/Montserrat%5Bwght%5D.ttf"
POLICE_FICHIER = os.path.join(os.path.dirname(__file__), "..", "assets", "Montserrat.ttf")
POIDS_POLICE = 800               # ExtraBold
TAILLE_TEXTE_COUVERTURE = 68
TAILLE_TEXTE_SLIDE = 58
MARGE_GAUCHE = 48
ESPACE_ENTRE_BANDEAUX = 10      # espace vide entre deux bandeaux (0 = un seul bloc)
LARGEUR_TEXTE_MAX = 860
# Post actu (template Orion)
TAILLE_TEXTE_ACTU = 62
FOND_ACTU = (14, 22, 48)        # bleu nuit du fondu en bas
# Slide de fin (si assets/slide_finale_fond.png existe)
TAILLE_TEXTE_FIN = 60
ANGLE_BANDEAUX_FIN = 3           # inclinaison en degrés
CENTRE_BANDEAUX_FIN = 300        # hauteur du centre des bandeaux (sur 1350)          # laisse la place à la flèche en bas à droite

# --- IA ---------------------------------------------------------------------
GEMINI_MODELE = os.environ.get("GEMINI_MODEL", "gemini-3.6-flash")            # rédaction + vérification
GEMINI_MODELE_LEGER = os.environ.get("GEMINI_MODEL_LITE", "gemini-3.5-flash-lite")  # choix des images

# --- Instagram --------------------------------------------------------------
GRAPH_VERSION = "v21.0"
GRAPH_URL = "https://graph.instagram.com"

# --- Hébergement des images -------------------------------------------------
# Les images sont mises en ligne sur imgbb (gratuit) : Instagram a besoin d'une adresse publique.
IMGBB_API_KEY = os.environ.get("IMGBB_API_KEY", "")

# --- Secrets (fournis par GitHub Actions) ----------------------------------
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_API_KEY_2 = os.environ.get("GEMINI_API_KEY_2", "")   # clé d'un autre projet Google (ex. Orion) = quota en plus
CLE_2_EN_PREMIER = False                                    # la prospection passe ce réglage à True


def cles_gemini():
    cles = [k for k in (GEMINI_API_KEY, GEMINI_API_KEY_2) if k]
    return cles[::-1] if CLE_2_EN_PREMIER else cles
PEXELS_API_KEY = os.environ.get("PEXELS_API_KEY", "")
PIXABAY_API_KEY = os.environ.get("PIXABAY_API_KEY", "")
SHEET_URL = os.environ.get("SHEET_URL", "")        # URL de l'application Web Apps Script
SHEET_SECRET = os.environ.get("SHEET_SECRET", "")  # mot de passe partagé avec Apps Script
IG_USER_ID = os.environ.get("IG_USER_ID", "")
TRIAL_REELS = True                 # Reels publiés en « essai » (non-abonnés d'abord), diffusion auto s'ils marchent
CTA_SLIDE_2 = "ABONNE-TOI : L'HISTOIRE CHAQUE JOUR"   # rappel d'abonnement sur la slide 2 ; "" pour l'enlever
PARIS_COMPTE = "@lemediaparis"
PARIS_COLLAB_JOURS = [2]          # mercredi : le post Paris est publié en collaboration avec @lemediafrancais     # pseudo affiché sur la slide de fin du Média Paris (à corriger si différent)

# --- Prospection (mails de partenariat) -----------------------------------
PROSPECTION_ACTIVE = True
JOURS_SANS_PROSPECTION = ["2026-12-24", "2026-12-25", "2027-01-01"]
# Reprise à moitié du 28/12 au 4/01 (mails et relances), rythme normal le mardi 5 janvier (Mathis, 28/12)
DEMI_RYTHME = ("2026-12-28", "2027-01-04")
EQUITY_DES_LE = "2027-01-04"               # premier jour du media for equity (Mathis, confirmé le 2/01)
MAILS_PAR_JOUR = 30                       # 20 partenariats média + 10 offre « com IA » Pendragon (19/12)
HEURES_ENVOI = ["08:35", "08:50", "09:05", "09:20", "09:35", "09:50", "10:05", "10:20", "10:35", "10:50", "11:05", "11:20", "11:35", "11:50", "13:50", "14:05", "14:20", "14:35", "14:50", "15:05", "15:20", "15:35", "15:50", "16:05", "16:20", "16:35", "16:50", "17:05", "17:20", "17:35"]  # partent au passage suivant de l'horloge
RELANCE_APRES_JOURS = 7                   # une seule relance si pas de réponse
RELANCES_PAR_JOUR = 15                   # au plus, les plus anciennes d'abord (évite un paquet de relances après une pause)


def demi_rythme(jour):
    return DEMI_RYTHME[0] <= jour.isoformat() <= DEMI_RYTHME[1]


def mails_du_jour(jour):
    return MAILS_PAR_JOUR // 2 if demi_rythme(jour) else MAILS_PAR_JOUR


def heures_du_jour(jour):
    return HEURES_ENVOI[::2] if demi_rythme(jour) else HEURES_ENVOI


def relances_du_jour(jour):
    return RELANCES_PAR_JOUR // 2 if demi_rythme(jour) else RELANCES_PAR_JOUR


# Offre « com IA » de Pendragon (famille "com" dans la file de prospection) — tarifs fixés par Mathis le 19/12
OFFRE_COM = """Pendragon installe chez une entreprise le même système d'IA que celui qui fait tourner Le Média Français
(300 000 abonnés, 5 posts par jour publiés automatiquement) : posts réseaux sociaux et actualités rédigés à partir des
informations de l'entreprise, dans sa charte graphique ; Mathis installe et suit le système.
Tarifs (HT) : installation 1 700 € une fois (échange, charte réglée, comptes branchés, premier mois de posts calé ensemble),
puis Essentiel 990 €/mois (12 posts/mois, envoyés prêts à publier, l'entreprise les poste où elle veut) ou Pro 1 490 €/mois
(20 posts/mois, publiés automatiquement sur Instagram et Facebook après validation) ; Sur mesure sur devis au-delà de 20 posts/mois
ou pour plusieurs comptes, sites ou établissements ; engagement 3 mois minimum ; paiement sur facture ; les réseaux restent au client.
Site : groupependragon.fr. Démonstration en appel de 15 minutes sur le Média Français."""
EXPEDITEUR_NOM = "Mathis Pouchol – Le Média Français"
EXPEDITEUR_NOM_COM = "Mathis Pouchol"           # offre « com IA » : mail d'une personne, pas d'un média
SIGNATURE_COM = """Mathis Pouchol
Fondateur du Média Français
Pendragon · groupependragon.fr"""
SIGNATURE = """Mathis Pouchol
Fondateur – Le Média Français
lemediafrancais.fr · instagram.com/lemediafrancais"""
MEDIA_KIT = os.path.join(os.path.dirname(__file__), "..", "assets", "media_kit.pdf")
# Chiffres du media kit (octobre 2026) utilisés dans les mails
CHIFFRES = """- 210 000 abonnés Instagram, 82 000 sur TikTok et Threads
- 2.4 millions de vues par mois, record : 800 000 vues sur un seul carrousel
- Audience : plus de 70 % ont entre 18 et 34 ans, 75 % d'hommes, 83 % en France
- Exemples de posts : origine française de Cadillac (plus de 90 000 vues), OTAN (plus de 95 000 vues)
- Étude de cas : Région Normandie, Millenium 2027 (1000 ans de Guillaume le Conquérant) : plus de 62 000 vues cumulées, 3,2 % d'engagement, environ 25 000 vues de la story avec lien
- Offres : carrousel sponsorisé 2 000 €, story dédiée 800 €, lien exclusif un mois 2 200 € ; diffusion TikTok et Threads offerte"""
# Types de cibles, en rotation pour varier
PART_TERRITOIRES = 0.6   # 14/12 : 60 % des mails du jour vers les territoires (villes, offices de tourisme, parcs, intercommunalités…)
PETITE_COMMUNE = 30000   # en dessous : offre « Sauvons nos communes » (sans prix)
PROSPECTION_GEMINI = "secours"   # mails préparés par Claude (lmf-prive/prospects_claude.json) d'abord ; Gemini seulement si la file est vide
PRIORITE_MIF = True   # exposants du MIF Expo 2026 d'abord (5 par jour), jusqu'à la fin de la liste
PART_TOURISME = 0.4   # 40 % tourisme, 60 % marques et industrie (5 mails/jour → 2 + 3) — audit du 14/11
CATEGORIES_TOURISME = [   # 3 différentes chaque jour, en rotation
    "office de tourisme ou agence d'attractivité d'une ville, d'un département ou d'une région française",
    "château, abbaye, citadelle ou site patrimonial privé ouvert à la visite",
    "parc à thème historique ou site de reconstitution (type Puy du Fou, Guédelon)",
    "hôtel de caractère, château-hôtel ou groupe hôtelier patrimonial français",
    "croisière fluviale ou maritime, train touristique ou ligne historique en France",
    "domaine viticole, maison de champagne ou distillerie qui se visite",
    "station de montagne ou destination balnéaire française qui communique sur son histoire",
    "agence de voyages ou tour-opérateur spécialisé dans le patrimoine français",
    "musée privé, mémorial ou site de visite d'entreprise (manufacture, fromagerie, coutellerie qui se visite)",
]
CATEGORIES_INDUSTRIE = [  # marques de produits physiques qui parlent aux hommes 18-34 ans + industrie ; 2 par jour
    "coutellerie, horlogerie ou montres françaises",
    "habillement, chaussures ou maroquinerie masculine made in France",
    "entreprise française de l'aéronautique, du spatial ou de la défense (PME et ETI de préférence)",
    "constructeur ou équipementier automobile, moto ou vélo français",
    "spiritueux, bière ou épicerie fine française de marque",
    "outillage, équipement outdoor, chasse ou pêche de marque française",
    "entreprise industrielle française historique (verrerie, porcelaine, fonderie, chantier naval)",
]
CATEGORIES_CIBLES = CATEGORIES_TOURISME + CATEGORIES_INDUSTRIE   # compatibilité
# Déjà contactés ou à ne jamais contacter (ajoute une ligne quand tu veux)
EXCLUS = [
    "Élysée", "Ministère de la Culture", "Opinel", "Alpine", "Monnaie de Paris", "Château de Versailles",
    "Marine nationale", "Armée de l'Air et de l'Espace", "Le Coq Sportif", "Musée de l'Armée",
    "Musée de l'Air et de l'Espace", "Centre des monuments nationaux", "Le Slip Français", "Saint James",
    "Région Normandie", "Saint-Malo Cryptors",
]

# --- Secrets de la prospection ---------------------------------------------
MAIL_SERVEUR = os.environ.get("MAIL_SERVEUR", "")          # serveur Zimbra (SMTP et IMAP)
MAIL_UTILISATEUR = os.environ.get("MAIL_UTILISATEUR", "")  # mathis@lemediafrancais.fr
MAIL_MOT_DE_PASSE = os.environ.get("MAIL_MOT_DE_PASSE", "")
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "")

# --- Veille hebdo (samedi matin) -------------------------------------------
APIFY_TOKEN = os.environ.get("APIFY_TOKEN", "")
POSTS_PAR_COMPTE = 30      # 5 comptes × 30 posts max ≈ 150 résultats/semaine (crédit gratuit Apify : ~1 850/mois)
JOURS_VEILLE = 7
COMPTES_SURVEILLES = [
    "sellmeparis", "le_coq_savant", "cultination.fr", "gardedupatrimoine", "villages_et_patrimoine",
]
