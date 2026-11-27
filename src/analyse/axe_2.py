"""Axe 2 – Outils et modèles (M2) : quels assistants, agents et modèles choisir."""

import pandas as pd

from src.analyse.commun import parts_choix_multiples


def classement_outils(df: pd.DataFrame, top: int = 10) -> pd.DataFrame:
    """Vue 2a : agents de code les plus utilisés."""
    return parts_choix_multiples(df, "outils_utilises", top=top)


def utilise_contre_voulu(df: pd.DataFrame, top: int = 10) -> pd.DataFrame:
    """Vue 2b : pour chaque outil, part qui l'utilise et part qui veut continuer à l'utiliser.

    Chaque part a son propre dénominateur (répondants à chaque question).
    """
    utilises = parts_choix_multiples(df, "outils_utilises").set_index("modalite")["part"]
    voulus = parts_choix_multiples(df, "outils_voulus").set_index("modalite")["part"]
    res = pd.DataFrame({"utilise": utilises, "voulu": voulus}).fillna(0.0)
    res = res.sort_values("utilise", ascending=False).head(top)
    return res.rename_axis("modalite").reset_index()


def modeles(df: pd.DataFrame, top: int = 10) -> pd.DataFrame:
    """Vue 2c (base) : modèles utilisés ; la comparaison 2025 passe par l'harmonisation."""
    if "modeles_utilises" not in df:
        return pd.DataFrame(columns=["modalite", "n", "part"])
    return parts_choix_multiples(df, "modeles_utilises", top=top)
