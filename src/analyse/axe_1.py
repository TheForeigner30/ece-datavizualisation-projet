"""Axe 1 – Adoption et usages (M1) : qui utilise l'IA, à quelle fréquence, sur quelles tâches."""

import pandas as pd

from src.analyse.commun import part_par_groupe, part_parmi, parts_choix_multiples, repartition
from src.chargement import FREQUENCES, NON_UTILISATEUR, PAS_D_USAGE
from src.config import TYPES_OUTILS
from src.population import tranche_experience

# Fréquence globale (colonne calculée frequence_ia, voir src/chargement.py).
ORDRE_USAGE = FREQUENCES + [PAS_D_USAGE]
QUOTIDIEN = ["Daily"]

# Libellés 2026 de AIDaily (part de la journée des utilisateurs quotidiens).
ORDRE_TEMPS = ["<1 hour and not every day", "<1 hour every day", "1-2 hours/day", "2-4 hours/day", "4+ hours/day"]


def frequence_usage(df: pd.DataFrame) -> pd.DataFrame:
    """Vue 1a : fréquence d'usage de l'IA au travail, tous outils confondus (somme = 100 %)."""
    return repartition(df, "frequence_ia", ordre=ORDRE_USAGE)


def part_utilisateurs(df: pd.DataFrame) -> float:
    """Part des répondants qui utilisent au moins un outil d'IA au travail."""
    return part_parmi(df, "frequence_ia", FREQUENCES)


def part_quotidiens(df: pd.DataFrame) -> float:
    """Indicateur du tableau de bord : part d'utilisateurs quotidiens (au moins un outil chaque jour)."""
    return part_parmi(df, "frequence_ia", QUOTIDIEN)


def quotidien_par_experience(df: pd.DataFrame) -> pd.DataFrame:
    """Vue 1b : part d'utilisateurs quotidiens par tranche d'expérience."""
    avec_tranche = df.assign(tranche=tranche_experience(df["experience_annees"]))
    return part_par_groupe(avec_tranche, "tranche", "frequence_ia", QUOTIDIEN)


def types_outils(df: pd.DataFrame) -> pd.DataFrame:
    """Vue 1c : types d'outils d'IA utilisés au travail (AISelect, choix multiples)."""
    res = parts_choix_multiples(df, "usage_ia")
    return res[res["modalite"] != NON_UTILISATEUR].reset_index(drop=True)


def frequence_par_type(df: pd.DataFrame) -> pd.DataFrame:
    """Vue 1d : fréquence d'usage pour chaque type d'outil (format long : type, modalite, n, part)."""
    morceaux = [
        repartition(df, col, ordre=FREQUENCES).assign(type=libelle)
        for col, libelle in TYPES_OUTILS.items() if col in df
    ]
    return pd.concat(morceaux, ignore_index=True) if morceaux else pd.DataFrame()


def temps_quotidien(df: pd.DataFrame) -> pd.DataFrame:
    """Vue 1e : part de la journée passée avec l'IA, chez les utilisateurs quotidiens."""
    return repartition(df, "temps_quotidien", ordre=ORDRE_TEMPS)


def taches(df: pd.DataFrame, top: int = 10) -> pd.DataFrame:
    """Vue 1f : parties du travail déjà confiées à l'IA (AIWorkCurrentlyUse).

    À vérifier dans le notebook : la question est une matrice, le format de la colonne
    (liste séparée par des ; ou autre) reste à confirmer.
    """
    return parts_choix_multiples(df, "taches_ia", top=top)
