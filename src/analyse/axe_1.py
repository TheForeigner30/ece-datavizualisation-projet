"""Axe 1 – Adoption et usages (M1) : qui utilise l'IA, à quelle fréquence, sur quelles tâches."""

import pandas as pd

from src.analyse.commun import part_par_groupe, part_parmi, parts_choix_multiples, repartition
from src.population import tranche_experience

# Modalités de la question de fréquence (libellés 2025, à confirmer pour 2026).
ORDRE_USAGE = [
    "Yes, I use AI tools daily",
    "Yes, I use AI tools weekly",
    "Yes, I use AI tools monthly or infrequently",
    "No, but I plan to soon",
    "No, and I don't plan to",
]
QUOTIDIEN = ["Yes, I use AI tools daily"]


def frequence_usage(df: pd.DataFrame) -> pd.DataFrame:
    """Vue 1a : répartition des fréquences d'usage (somme = 100 %)."""
    return repartition(df, "usage_ia", ordre=ORDRE_USAGE)


def part_quotidiens(df: pd.DataFrame) -> float:
    """Indicateur du tableau de bord : part d'utilisateurs quotidiens."""
    return part_parmi(df, "usage_ia", QUOTIDIEN)


def quotidien_par_experience(df: pd.DataFrame) -> pd.DataFrame:
    """Vue 1b : part d'utilisateurs quotidiens par tranche d'expérience."""
    avec_tranche = df.assign(tranche=tranche_experience(df["experience_annees"]))
    return part_par_groupe(avec_tranche, "tranche", "usage_ia", QUOTIDIEN)


def taches(df: pd.DataFrame, top: int = 10) -> pd.DataFrame:
    """Vue 1c : tâches confiées à l'IA (choix multiples)."""
    return parts_choix_multiples(df, "taches_ia", top=top)
