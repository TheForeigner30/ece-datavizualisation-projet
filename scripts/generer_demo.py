"""Génère des données FACTICES dans data/demo/ pour faire tourner l'app sans le vrai CSV.

Usage : python scripts/generer_demo.py
Les chiffres n'ont aucune valeur : l'app affiche un bandeau « données de démonstration ».
Dès que le vrai CSV est dans data/raw/<année>/, il est utilisé à la place.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.analyse.axe_1 import ORDRE_USAGE  # noqa: E402
from src.analyse.axe_3 import VERIFICATION  # noqa: E402
from src.config import COLONNES, DOSSIER_DEMO  # noqa: E402

PAYS = ["France", "Germany", "United States of America", "India", "United Kingdom of Great Britain and Northern Ireland",
        "Belgium", "Netherlands", "Brazil", "Canada", "Spain"]
POIDS_PAYS = [0.08, 0.1, 0.25, 0.15, 0.08, 0.04, 0.05, 0.08, 0.07, 0.1]
ROLES = ["Developer, full-stack", "Developer, back-end", "Developer, front-end", "Data scientist", "DevOps specialist"]
TAILLES = ["2 to 9 employees", "10 to 99 employees", "100 to 999 employees", "1,000 to 4,999 employees",
           "5,000 or more employees"]
SECTEURS = ["Software Development", "Fintech", "Banking/Financial Services", "Healthcare", "Government"]
CONFIANCE = ["Highly trust", "Somewhat trust", "Neither trust nor distrust", "Somewhat distrust", "Highly distrust"]
TACHES = ["Writing code", "Debugging", "Writing tests", "Documenting code", "Learning a codebase", "Code review"]
OUTILS = ["Claude Code", "GitHub Copilot", "Cursor", "ChatGPT", "Gemini Code Assist", "Codex", "Windsurf"]
MODELES = ["Claude", "GPT", "Gemini", "Mistral", "Llama", "DeepSeek"]
CONDITIONS = [VERIFICATION, "When sources are cited", "For low-stakes tasks", "When reviewed by a colleague"]
FREINS = ["Security and privacy", "Output quality", "Compliance", "Price", "Lack of company policy"]
CRITERES = ["Output quality", "Cost", "Speed", "Data privacy", "Context size"]


def choix_multiples(rng, options, n, p=0.4):
    lignes = []
    for _ in range(n):
        pris = [o for o in options if rng.random() < p]
        lignes.append(";".join(pris) if pris else np.nan)
    return lignes


def generer(annee: int, n: int, graine: int) -> pd.DataFrame:
    rng = np.random.default_rng(graine)
    usage = rng.choice(ORDRE_USAGE, n, p=[0.45, 0.2, 0.12, 0.1, 0.13])
    df = pd.DataFrame({
        "id": np.arange(1, n + 1),
        "pays": rng.choice(PAYS, n, p=POIDS_PAYS),
        "role": rng.choice(ROLES, n),
        "experience": rng.integers(0, 35, n).astype(str),
        "taille_entreprise": rng.choice(TAILLES, n),
        "secteur": rng.choice(SECTEURS, n),
        "usage_ia": usage,
        "sentiment_ia": rng.choice(["Very favorable", "Favorable", "Indifferent", "Unfavorable"], n),
        "confiance_ia": rng.choice(CONFIANCE, n, p=[0.05, 0.3, 0.25, 0.25, 0.15]),
        "taches_ia": choix_multiples(rng, TACHES, n),
        "outils_utilises": choix_multiples(rng, OUTILS, n, 0.35),
        "outils_voulus": choix_multiples(rng, OUTILS, n, 0.3),
        "modeles_utilises": choix_multiples(rng, MODELES, n, 0.35),
        "conditions_confiance": choix_multiples(rng, CONDITIONS, n, 0.45),
        "freins_ia": choix_multiples(rng, FREINS, n, 0.35),
        "criteres_modele": choix_multiples(rng, CRITERES, n, 0.4),
    })
    # Attrition de fin d'enquête : environ la moitié ne répond pas aux questions IA.
    for col in ["taches_ia", "outils_utilises", "outils_voulus", "modeles_utilises", "conditions_confiance",
                "freins_ia", "criteres_modele", "confiance_ia"]:
        df.loc[rng.random(n) < 0.5, col] = np.nan
    return df.rename(columns=COLONNES)  # noms du CSV, comme le vrai fichier


if __name__ == "__main__":
    DOSSIER_DEMO.mkdir(parents=True, exist_ok=True)
    for annee, n, graine in [(2026, 6000, 26), (2025, 8000, 25)]:
        chemin = DOSSIER_DEMO / f"survey_demo_{annee}.csv"
        generer(annee, n, graine).to_csv(chemin, index=False)
        print(f"Données factices écrites dans {chemin}")
