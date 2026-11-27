"""Axe 1 – Adoption et usages (M1) : qui utilise l'IA, à quelle fréquence, sur quelles tâches."""

import pandas as pd

from src.analyse.commun import part_par_groupe, part_parmi, parts_choix_multiples, repartition
from src.population import tranche_experience

# AIFreq_1 : fréquence d'utilisation des assistants/agents de code au travail.
ORDRE_USAGE = ["Daily", "Weekly", "Monthly or Infrequent"]
QUOTIDIEN = ["Daily"]


def frequence_usage(df: pd.DataFrame) -> pd.DataFrame:
    """Vue 1a : répartition des fréquences d'usage (somme = 100 %)."""
    return repartition(df, "usage_ia", ordre=ORDRE_USAGE)


def part_quotidiens(df: pd.DataFrame) -> float:
    """Indicateur du tableau de bord : part d'utilisateurs quotidiens."""
    return part_parmi(df, "usage_ia", QUOTIDIEN)


def part_quotidiens_kpi(df: pd.DataFrame) -> tuple[float, int]:
    """Part quotidienne et son dénominateur, limités aux réponses AIFreq_1 valides."""
    n = int(df["usage_ia"].notna().sum())
    return (part_quotidiens(df), n) if n else (float("nan"), 0)


def quotidien_par_experience(df: pd.DataFrame) -> pd.DataFrame:
    """Vue 1b : part d'utilisateurs quotidiens par tranche d'expérience."""
    avec_tranche = df.assign(tranche=tranche_experience(df["experience_annees"]))
    return part_par_groupe(avec_tranche, "tranche", "usage_ia", QUOTIDIEN)


def taches(df: pd.DataFrame, top: int = 10) -> pd.DataFrame:
    """Vue 1c : tâches confiées à l'IA (choix multiples)."""
    return parts_choix_multiples(df, "taches_ia", top=top)
