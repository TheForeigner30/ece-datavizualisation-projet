"""Agrégats propres au dashboard collectif ; aucune dépendance à Streamlit."""

import pandas as pd

from src.analyse.axe_1 import QUOTIDIEN
from src.analyse.axe_3 import VERIFICATION
from src.analyse.commun import part_parmi, repartition
from src.config import N_MASQUE

SOURCES_IMPORTANTES = ["Important", "Very important"]


def indicateur(df: pd.DataFrame, colonne: str, modalites: list[str]) -> tuple[float, int, bool]:
    """Retourne part, dénominateur valide, et si le seuil de conception est atteint."""
    n = int(df[colonne].notna().sum()) if colonne in df else 0
    if n < N_MASQUE:
        return float("nan"), n, False
    return part_parmi(df, colonne, modalites), n, True


def indicateurs_dashboard(df: pd.DataFrame) -> dict[str, tuple[float, int, bool]]:
    """Parts et dénominateurs indépendants pour les trois questions du dashboard."""
    return {
        "quotidien": indicateur(df, "usage_ia", QUOTIDIEN),
        "confiance_verifiable": indicateur(df, "confiance_ia", [VERIFICATION]),
        "sources_importantes": indicateur(df, "importance_sources", SOURCES_IMPORTANTES),
    }


def distributions_dashboard(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Distributions des questions uniques du tableau de bord."""
    return {
        "confiance": repartition(df, "confiance_ia"),
        "frequence": repartition(df, "usage_ia", ordre=["Daily", "Weekly", "Monthly or Infrequent"]),
        "sources": repartition(df, "importance_sources", ordre=[
            "Very important", "Important", "Somewhat important", "Not very important", "Least important",
        ]),
    }
