"""Calculs partagés par les quatre axes. Toutes les parts sont calculées sur les
répondants à la question (et non sur toute la population filtrée)."""

from dataclasses import replace
from typing import Callable

import pandas as pd

from src.chargement import separer_choix
from src.population import Filtres, appliquer_filtres

COLONNES_RESULTAT = ["modalite", "n", "part"]


def repartition(df: pd.DataFrame, colonne: str, ordre: list[str] | None = None) -> pd.DataFrame:
    """Question à choix unique : nombre et part de chaque modalité (les parts somment à 1)."""
    if colonne not in df:   # question absente cette année-là
        return pd.DataFrame(columns=COLONNES_RESULTAT)
    reponses = df[colonne].dropna()
    if reponses.empty:
        return pd.DataFrame(columns=COLONNES_RESULTAT)
    comptes = reponses.value_counts()
    if ordre:
        comptes = comptes.reindex([m for m in ordre if m in comptes.index])
    res = comptes.rename_axis("modalite").reset_index(name="n")
    res["part"] = res["n"] / len(reponses)
    return res


def parts_choix_multiples(df: pd.DataFrame, colonne: str, top: int | None = None) -> pd.DataFrame:
    """Question à choix multiples : part des répondants ayant coché chaque modalité.

    Les parts ne somment PAS à 1 : le dénominateur est le nombre de répondants à la question.
    """
    if colonne not in df:
        return pd.DataFrame(columns=COLONNES_RESULTAT)
    listes = separer_choix(df[colonne])
    if listes.empty:
        return pd.DataFrame(columns=COLONNES_RESULTAT)
    comptes = listes.explode().str.strip().value_counts()
    res = comptes.rename_axis("modalite").reset_index(name="n")
    res["part"] = res["n"] / len(listes)
    return res.head(top) if top else res


def part_parmi(df: pd.DataFrame, colonne: str, modalites: list[str]) -> float:
    """Part des répondants à la question dont la réponse est dans `modalites` (choix unique)."""
    if colonne not in df:
        return float("nan")
    reponses = df[colonne].dropna()
    if reponses.empty:
        return float("nan")
    return float(reponses.isin(modalites).mean())


def part_par_groupe(df: pd.DataFrame, groupe: str, colonne: str, modalites: list[str]) -> pd.DataFrame:
    """Pour chaque modalité de `groupe`, part des répondants à `colonne` dont la réponse est dans `modalites`."""
    if groupe not in df or colonne not in df:
        return pd.DataFrame(columns=["groupe", "n", "part"])
    sous = df[[groupe, colonne]].dropna()
    res = (
        sous.assign(cible=sous[colonne].isin(modalites))
        .groupby(groupe, observed=True)["cible"]
        .agg(n="size", part="mean")
        .reset_index()
        .rename(columns={groupe: "groupe"})
    )
    return res


def comparer_zones(
    df: pd.DataFrame,
    filtres: Filtres,
    zones: list[str],
    calcul: Callable[[pd.DataFrame], pd.DataFrame],
) -> pd.DataFrame:
    """Applique le même calcul à plusieurs zones (ex. France et Monde) et empile les résultats."""
    morceaux = []
    for zone in zones:
        sous = appliquer_filtres(df, replace(filtres, zone=zone))
        morceaux.append(calcul(sous).assign(zone=zone))
    return pd.concat(morceaux, ignore_index=True)
