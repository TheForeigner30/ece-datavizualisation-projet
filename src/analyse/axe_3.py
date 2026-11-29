"""Axe 3 – Confiance et vérification (M3) : à quelles conditions les développeurs font confiance."""

import pandas as pd

from src.chargement import FREQUENCES
from src.analyse.commun import part_par_groupe, part_parmi, parts_choix_multiples, repartition

# Libellés 2026 de AITrust (choix unique).
VERIFICATION = "I trust it when I can easily verify the output"
CONFIANT = [
    "I trust it for many tasks, including important work decisions",
    "I trust it for many tasks, but not important work decisions",
]
ORDRE_CONFIANCE = [
    "I trust it for many tasks, including important work decisions",
    "I trust it for many tasks, but not important work decisions",
    "I trust it when I can easily verify the output",
    "I trust it for low-risk work tasks only",
    "I do not trust it for most work tasks",
    "Not sure / I do not use AI tools",
]


def niveaux_confiance(df: pd.DataFrame) -> pd.DataFrame:
    """Vue 3a : répartition des niveaux de confiance dans l'IA (AITrust, somme = 100 %)."""
    return repartition(df, "confiance_ia", ordre=ORDRE_CONFIANCE)


def part_confiance_conditionnelle(df: pd.DataFrame) -> float:
    """Indicateur du tableau de bord : part qui fait confiance à l'IA quand elle peut vérifier."""
    return part_parmi(df, "confiance_ia", [VERIFICATION])


def conditions_confiance(df: pd.DataFrame, top: int = 10) -> pd.DataFrame:
    """Vue 3c : signaux qui font qu'on se fie à une information de travail (TrustReason).

    Attention : la question porte sur l'information en général, pas sur l'IA.
    """
    res = parts_choix_multiples(df, "conditions_confiance")
    res = res[~res["modalite"].isin(["Not sure", "None of these"])]
    return res.head(top).reset_index(drop=True)


def confiance_selon_usage(df: pd.DataFrame) -> pd.DataFrame:
    """Vue 3b (figure principale) : part qui fait confiance quand elle peut vérifier, par fréquence d'usage."""
    if "frequence_ia" not in df:
        return pd.DataFrame(columns=["groupe", "n", "part"])
    res = part_par_groupe(df[df["frequence_ia"].isin(FREQUENCES)], "frequence_ia", "confiance_ia", [VERIFICATION])
    ordre = {f: i for i, f in enumerate(FREQUENCES)}
    return res.sort_values("groupe", key=lambda s: s.map(ordre)).reset_index(drop=True)


REGULIERS = ["Daily", "Weekly"]


def part_verification_reguliers(df: pd.DataFrame) -> float:
    """Titre de la figure principale : parmi les utilisateurs quotidiens ou hebdomadaires,
    part qui ne fait confiance à l'IA que s'ils peuvent vérifier."""
    if "frequence_ia" not in df:
        return float("nan")
    return part_parmi(df[df["frequence_ia"].isin(REGULIERS)], "confiance_ia", [VERIFICATION])
