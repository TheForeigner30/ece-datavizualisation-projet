"""Noms de colonnes validés sur le CSV et le schéma officiels 2026."""

from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DOSSIER_BRUT = RACINE / "data" / "raw"
DOSSIER_DEMO = RACINE / "data" / "demo"
FICHIER_HARMONISATION = RACINE / "data" / "harmonisation.csv"

# La correspondance 2025 n'est pas validée ; aucune comparaison n'est proposée.
ANNEES = [2026]
ANNEE_PRINCIPALE = 2026

# Séparateur des questions à choix multiples dans le CSV Stack Overflow.
SEPARATEUR_CHOIX = ";"

# Nom logique -> colonne publiée en 2026.
COLONNES = {
    "id": "ResponseId",
    "pays": "Country",
    "role": "Role",
    "experience": "WorkExp",
    "taille_entreprise": "OrgSize",
    "secteur": "Industry",
    # Axe 1 – Adoption et usages
    "types_ia": "AISelect",           # types d'outils utilisés (choix multiples)
    "usage_ia": "AIFreq_1",           # fréquence des assistants de code (matrice)
    "sentiment_ia": "AISentiment",    # opinion sur l'IA (choix unique)
    "taches_ia": "AIWorkCurrentlyUse", # tâches actuellement confiées à l'IA
    # Axe 2 – Outils et modèles
    "outils_utilises": "AICodeAgentHaveWorkedWith", # choix multiples
    "outils_voulus": "AICodeAgentWantToUseNext6Months", # choix multiples
    "fournisseurs_llm": "LLMHaveWorkedWith",      # fournisseurs, pas modèles
    # Axe 3 – Confiance
    "confiance_ia": "AITrust",                      # choix unique
    "verification_ia": "AIWorkNext",                # choix multiples
    "importance_sources": "KnowledgeSourceAI",     # choix unique
    # Axe 4 – Coûts et freins
    "freins_ia": "AIAvoid",                        # raison principale, choix unique
}

# Colonnes à choix multiples (noms logiques).
CHOIX_MULTIPLES = {
    "types_ia", "taches_ia", "outils_utilises", "outils_voulus",
    "fournisseurs_llm", "verification_ia",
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

# Tranches d'expérience professionnelle communes aux quatre axes (WorkExp).
TRANCHES_EXPERIENCE = [
    ("Moins de 5 ans", 0, 5),
    ("5 à 9 ans", 5, 10),
    ("10 à 19 ans", 10, 20),
    ("20 ans et plus", 20, 200),
]

# Garde-fou de conception, sans garantie de représentativité statistique.
N_MASQUE = 30
N_AVERTISSEMENT = 100
