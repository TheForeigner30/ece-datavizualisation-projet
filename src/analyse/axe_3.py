"""Axe 3 – Confiance et vérification (M3) : à quelles conditions les développeurs font confiance."""

import pandas as pd

from src.analyse.commun import part_par_groupe, part_parmi, repartition

CONFIANT = [
    "I trust it when I can easily verify the output",
    "I trust it for many tasks, but not important work decisions",
    "I trust it for low-risk work tasks only",
    "I trust it for many tasks, including important work decisions",
]

VERIFICATION = "I trust it when I can easily verify the output"


def conditions_confiance(df: pd.DataFrame, top: int = 10) -> pd.DataFrame:
    """Répartition de la question AITrust, à choix unique."""
    return repartition(df, "confiance_ia").head(top)


def part_confiance_conditionnelle(df: pd.DataFrame) -> float:
    """Part des réponses AITrust « vérification facile », parmi les réponses valides."""
    return part_parmi(df, "confiance_ia", [VERIFICATION])


def part_confiance_conditionnelle_kpi(df: pd.DataFrame) -> tuple[float, int]:
    """Part de vérification facile et nombre de réponses AITrust valides."""
    n = int(df["confiance_ia"].notna().sum())
    return (part_confiance_conditionnelle(df), n) if n else (float("nan"), 0)


def part_sources_importantes(df: pd.DataFrame) -> float:
    """Part jugeant l'attribution des sources importante ou très importante."""
    return part_parmi(df, "importance_sources", ["Important", "Very important"])


def part_sources_importantes_kpi(df: pd.DataFrame) -> tuple[float, int]:
    """Part des sources importantes et nombre de réponses valides à KnowledgeSourceAI."""
    n = int(df["importance_sources"].notna().sum())
    return (part_sources_importantes(df), n) if n else (float("nan"), 0)


def confiance_selon_usage(df: pd.DataFrame) -> pd.DataFrame:
    """Part ayant une forme de confiance déclarée, par fréquence d'usage, pour l'axe 3."""
    res = part_par_groupe(df, "usage_ia", "confiance_ia", CONFIANT)
    ordre = {m: i for i, m in enumerate(["Daily", "Weekly", "Monthly or Infrequent"])}
    return res.sort_values("groupe", key=lambda s: s.map(ordre)).reset_index(drop=True)
