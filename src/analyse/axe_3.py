"""Axe 3 – Confiance et vérification (M3) : à quelles conditions les développeurs font confiance."""

import pandas as pd

from src.analyse.axe_1 import ORDRE_USAGE
from src.analyse.commun import part_par_groupe, parts_choix_multiples

# Libellés 2025 de la question de confiance, à confirmer pour 2026.
CONFIANT = ["Highly trust", "Somewhat trust"]

# Modalité « je ne fais confiance que si je peux vérifier » : libellé À REMPLACER
# par le libellé exact lu dans le CSV 2026.
VERIFICATION = "Only if I can verify the output"


def conditions_confiance(df: pd.DataFrame, top: int = 10) -> pd.DataFrame:
    """Vue 3a : conditions de confiance (choix multiples)."""
    return parts_choix_multiples(df, "conditions_confiance", top=top)


def part_confiance_conditionnelle(df: pd.DataFrame) -> float:
    """Indicateur du tableau de bord : part qui ne fait confiance qu'en vérifiant."""
    parts = parts_choix_multiples(df, "conditions_confiance").set_index("modalite")["part"]
    return float(parts.get(VERIFICATION, float("nan")))


def confiance_selon_usage(df: pd.DataFrame) -> pd.DataFrame:
    """Vue 3b (figure principale) : part qui fait confiance, par fréquence d'usage."""
    res = part_par_groupe(df, "usage_ia", "confiance_ia", CONFIANT)
    ordre = {m: i for i, m in enumerate(ORDRE_USAGE)}
    return res.sort_values("groupe", key=lambda s: s.map(ordre)).reset_index(drop=True)
