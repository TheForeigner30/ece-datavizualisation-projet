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

ANNEES = [2026, 2025]
ANNEE_PRINCIPALE = 2026

# Séparateur des questions à choix multiples dans le CSV Stack Overflow.
SEPARATEUR_CHOIX = ";"

# Nom logique -> nom de colonne dans le CSV (à confirmer pour 2026).
COLONNES = {
    "id": "ResponseId",
    "pays": "Country",
    "role": "DevType",
    "experience": "YearsCode",
    "taille_entreprise": "OrgSize",
    "secteur": "Industry",
    # Axe 1 – Adoption et usages
    "usage_ia": "AISelect",            # fréquence d'usage (choix unique)
    "sentiment_ia": "AISent",          # opinion sur l'IA (choix unique)
    "taches_ia": "AITasks",            # tâches confiées à l'IA (choix multiples)
    # Axe 2 – Outils et modèles
    "outils_utilises": "AIAgentsHaveWorkedWith",   # choix multiples
    "outils_voulus": "AIAgentsWantToWorkWith",     # choix multiples
    "modeles_utilises": "LLMHaveWorkedWith",       # choix multiples
    # Axe 3 – Confiance
    "confiance_ia": "AIAcc",                       # choix unique
    "conditions_confiance": "AITrustConditions",   # choix multiples
    # Axe 4 – Coûts et freins
    "freins_ia": "AIBarriers",                     # choix multiples
    "criteres_modele": "LLMSelectionCriteria",     # choix multiples
}

# Colonnes à choix multiples (noms logiques).
CHOIX_MULTIPLES = {
    "role", "taches_ia", "outils_utilises", "outils_voulus",
    "modeles_utilises", "conditions_confiance", "freins_ia", "criteres_modele",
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
