"""Axe 2 – Outils et modèles (M2) : quels assistants, agents et modèles choisir.

Deux familles, mêmes calculs :
- "outils"  : agents de code (AICodeAgent…)
- "modeles" : modèles de langage (LLM…)
Pour chaque famille : utilisé (HaveWorkedWith), voulu (WantToUse…), admiré (Admired =
parmi les outils utilisés, ceux qu'on veut continuer à utiliser).
"""

from pathlib import Path

import pandas as pd

from src.analyse.commun import parts_choix_multiples
from src.chargement import separer_choix
from src.config import FICHIER_HARMONISATION_MODELES, N_MASQUE

# Réponses « autre » : retirées des classements (ce n'est pas un outil).
AUTRES = {"Other, please specify", "Other, please specify:", "Other (please specify):"}

FAMILLES = {
    "outils": {"utilise": "outils_utilises", "voulu": "outils_voulus", "admire": "outils_admires"},
    "modeles": {"utilise": "modeles_utilises", "voulu": "modeles_voulus", "admire": "modeles_admires"},
}


def classement(df: pd.DataFrame, famille: str = "outils", top: int = 10) -> pd.DataFrame:
    """Vue 2a : part des répondants ayant utilisé chaque outil ou modèle (choix multiples)."""
    res = parts_choix_multiples(df, FAMILLES[famille]["utilise"])
    return res[~res["modalite"].isin(AUTRES)].head(top).reset_index(drop=True)


def classement_outils(df: pd.DataFrame, top: int = 10) -> pd.DataFrame:
    """Raccourci pour l'accueil : agents de code les plus utilisés."""
    return classement(df, "outils", top)


def _comptes(df: pd.DataFrame, colonne: str) -> pd.Series:
    """Nombre de répondants ayant coché chaque modalité."""
    if colonne not in df:
        return pd.Series(dtype="int64")
    return separer_choix(df[colonne]).explode().str.strip().value_counts()


def _comptes_admires(df: pd.DataFrame, col_utilise: str, col_admire: str) -> pd.Series:
    """Pour chaque outil, nombre de répondants qui l'ont utilisé ET le citent comme admiré.

    On croise les deux listes ligne par ligne pour que la rétention reste entre 0 et 1,
    même si un répondant cite en « admiré » un outil qu'il n'a pas coché en « utilisé ».
    """
    if col_admire not in df or col_utilise not in df:
        return pd.Series(dtype="int64")
    paires = df[[col_utilise, col_admire]].dropna()
    communs = [
        set(map(str.strip, u.split(";"))) & set(map(str.strip, a.split(";")))
        for u, a in zip(paires[col_utilise].astype(str), paires[col_admire].astype(str))
    ]
    return pd.Series([o for c in communs for o in c], dtype="object").value_counts()


def retention(df: pd.DataFrame, famille: str = "outils", n_min: int = N_MASQUE) -> pd.DataFrame:
    """Vue 2b : pour chaque outil, part d'utilisation et taux de rétention.

    - part_utilisation = utilisateurs de l'outil / répondants à la question « utilisé »
    - retention        = parmi ses utilisateurs ayant répondu à la question « voulu »,
                         part qui veut continuer (colonne Admired)
    Les outils dont la base de rétention est sous `n_min` sont retirés : leur taux n'est pas fiable.
    """
    cols = FAMILLES[famille]
    n_repondants = int(df[cols["utilise"]].notna().sum()) if cols["utilise"] in df else 0
    utilises = _comptes(df, cols["utilise"])
    # Base de la rétention : utilisateurs de l'outil qui ont AUSSI répondu à la question « voulu ».
    # Ceux qui ont sauté cette question ne peuvent pas avoir d'outil « admiré » : les compter
    # au dénominateur ferait baisser artificiellement la rétention.
    base = df[df[cols["voulu"]].notna()] if cols["voulu"] in df else df
    utilises_base = _comptes(base, cols["utilise"]).reindex(utilises.index, fill_value=0)
    admires = _comptes_admires(df, cols["utilise"], cols["admire"]).reindex(utilises.index, fill_value=0)
    res = pd.DataFrame({"n_utilise": utilises, "n_base_retention": utilises_base, "n_admire": admires})
    res = res[(res["n_base_retention"] >= n_min) & ~res.index.isin(AUTRES)]
    if res.empty or n_repondants == 0:
        return pd.DataFrame(columns=["modalite", "n_utilise", "n_base_retention", "n_admire",
                                     "part_utilisation", "retention"])
    res["part_utilisation"] = res["n_utilise"] / n_repondants
    res["retention"] = res["n_admire"] / res["n_base_retention"]
    return res.rename_axis("modalite").reset_index().sort_values("part_utilisation", ascending=False,
                                                                 ignore_index=True)


def envie(df: pd.DataFrame, famille: str = "outils", top: int = 10) -> pd.DataFrame:
    """Vue 2c : outils que les répondants veulent utiliser dans les 6 prochains mois."""
    res = parts_choix_multiples(df, FAMILLES[famille]["voulu"])
    return res[~res["modalite"].isin(AUTRES)].head(top).reset_index(drop=True)


# --- Comparaison 2025 / 2026 des modèles -------------------------------------------------

def lire_correspondance(chemin: Path = FICHIER_HARMONISATION_MODELES) -> pd.DataFrame:
    """Table modele_2025, modele_2026, libelle (une ligne par modèle comparable)."""
    if not chemin.exists():
        return pd.DataFrame(columns=["modele_2025", "modele_2026", "libelle"])
    return pd.read_csv(chemin).dropna(subset=["modele_2025", "modele_2026"])


def comparaison_modeles(df_2025: pd.DataFrame, df_2026: pd.DataFrame, correspondance: pd.DataFrame) -> pd.DataFrame:
    """Vue 2d : part d'utilisation de chaque modèle harmonisé, en 2025 et en 2026 (format long).

    Seuls les modèles présents dans la table de correspondance sont comparés.
    Les deux DataFrames doivent être filtrés de la même façon (même zone, mêmes rôles…).
    """
    col = FAMILLES["modeles"]["utilise"]
    morceaux = []
    for annee, df, cle in [(2025, df_2025, "modele_2025"), (2026, df_2026, "modele_2026")]:
        if col not in df:
            continue
        listes = separer_choix(df[col]).map(lambda l: {x.strip() for x in l})
        n_repondants = len(listes)
        for _, ligne in correspondance.iterrows():
            # « A|B » = plusieurs libellés regroupés : un répondant qui a coché A et B compte une fois.
            noms = {n.strip() for n in str(ligne[cle]).split("|")}
            n = int(listes.map(lambda choisis: bool(choisis & noms)).sum())
            morceaux.append({"libelle": ligne["libelle"], "annee": str(annee), "n": n,
                             "part": n / n_repondants if n_repondants else float("nan")})
    return pd.DataFrame(morceaux, columns=["libelle", "annee", "n", "part"])
