"""Noms de colonnes et réglages partagés par tout le projet.

Les noms de colonnes reprennent les conventions des enquêtes précédentes.
Ils sont À CONFIRMER sur le schéma 2026 (notebook 00_prise_en_main.ipynb) :
quand un nom change, on ne le corrige qu'ici.
"""

from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DOSSIER_BRUT = RACINE / "data" / "raw"
DOSSIER_DEMO = RACINE / "data" / "demo"
FICHIER_HARMONISATION = RACINE / "data" / "harmonisation.csv"
FICHIER_HARMONISATION_MODELES = RACINE / "data" / "harmonisation_modeles.csv"

ANNEES = [2026, 2025]
ANNEE_PRINCIPALE = 2026

# Séparateur des questions à choix multiples dans le CSV Stack Overflow.
SEPARATEUR_CHOIX = ";"

# Nom logique -> nom de colonne dans le CSV 2026 (vérifiés sur survey_results_schema.csv).
COLONNES = {
    "id": "ResponseId",
    "pays": "Country",
    "role": "Role",
    "experience": "YearsCode",
    "taille_entreprise": "OrgSize",
    "secteur": "Industry",
    # Axe 1 – Adoption et usages
    "usage_ia": "AISelect",              # types d'outils d'IA utilisés au travail (choix multiples)
    "freq_codage": "AIFreq_1",           # fréquence par type d'outil : ordre supposé d'après les effectifs,
    "freq_chat": "AIFreq_2",             # à confirmer dans le questionnaire 2026 (question bank)
    "freq_agents": "AIFreq_3",
    "freq_interne": "AIFreq_4",
    "temps_quotidien": "AIDaily",        # part de la journée, posée aux seuls utilisateurs quotidiens
    "sentiment_ia": "AISentiment",
    "taches_ia": "AIWorkCurrentlyUse",   # parties du travail déjà confiées à l'IA (matrice)
    # Axe 2 – Outils et modèles
    "outils_utilises": "AICodeAgentHaveWorkedWith",
    "outils_voulus": "AICodeAgentWantToUseNext6Months",
    "outils_admires": "AICodeAgentAdmired",      # parmi les outils utilisés, ceux qu'on veut garder
    "modeles_utilises": "LLMHaveWorkedWith",
    "modeles_voulus": "LLMWantToUseNext6Months",  # noms LLM à confirmer dans le notebook axe_2
    "modeles_admires": "LLMAdmired",
    # Axe 3 – Confiance
    "confiance_ia": "AITrust",               # choix unique
    "conditions_confiance": "TrustReason",   # signaux de confiance dans l'information en général
    # Axe 4 – Coûts, gouvernance et freins
    "freins_ia": "AIAvoid",                  # raison d'éviter l'IA (choix unique)
    "criteres_modele": "AIAdopt",            # facteurs d'adoption (3 choix max)
    "cout_ia": "AICost",                     # le coût a-t-il changé l'usage
    "usage_organisation": "AIUse",           # comment l'organisation utilise l'IA
}

# Autres années : nom logique -> colonne de CETTE année. Seules les questions qui mesurent
# la même chose sont reprises ; les autres restent absentes (les vues l'affichent).
# Voir docs/harmonisation.md avant d'ajouter une ligne.
COLONNES_PAR_ANNEE = {
    2025: {
        "id": "ResponseId",
        "pays": "Country",
        "role": "DevType",                      # libellés différents de Role 2026
        "experience": "YearsCode",
        "taille_entreprise": "OrgSize",
        "secteur": "Industry",
        "usage_freq_2025": "AISelect",          # en 2025, AISelect = fréquence d'usage (choix unique)
        "modeles_utilises": "AIModelsHaveWorkedWith",   # modèles précis (2026 : fournisseurs)
        "modeles_voulus": "AIModelsWantToWorkWith",
        "modeles_admires": "AIModelsAdmired",
        # Non repris : AIAcc (autre question que AITrust), AISent (autre échelle),
        # AIAgentExternal (posée aux seuls utilisateurs d'agents, sans « voulu »).
    },
}

# Colonnes de fréquence par type d'outil, avec le libellé affiché.
TYPES_OUTILS = {
    "freq_codage": "Assistants ou agents de code",
    "freq_chat": "Chats d'IA généralistes",
    "freq_agents": "Agents ou workflows automatisés",
    "freq_interne": "Outils internes de l'entreprise",
}

# Colonnes à choix multiples (noms logiques).
CHOIX_MULTIPLES = {
    "usage_ia", "taches_ia", "outils_utilises", "outils_voulus", "outils_admires",
    "modeles_utilises", "modeles_voulus", "modeles_admires", "conditions_confiance", "criteres_modele",
}

# Zones géographiques proposées dans la barre de filtres.
ZONES = {
    "France": ["France"],
    "Europe de l'Ouest": [
        "France", "Germany", "Belgium", "Netherlands", "Luxembourg",
        "Switzerland", "Austria", "Ireland",
        "United Kingdom of Great Britain and Northern Ireland",
    ],
    "Monde": None,  # None = pas de filtre pays
}

# Tranches d'expérience communes aux quatre axes (années de code).
TRANCHES_EXPERIENCE = [
    ("Moins de 5 ans", 0, 5),
    ("5 à 9 ans", 5, 10),
    ("10 à 19 ans", 10, 20),
    ("20 ans et plus", 20, 200),
]

# Seuils de n : sous N_MASQUE la figure est masquée, sous N_AVERTISSEMENT un avertissement s'affiche.
N_MASQUE = 30
N_AVERTISSEMENT = 100
