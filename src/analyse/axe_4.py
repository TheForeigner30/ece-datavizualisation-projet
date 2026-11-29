"""Axe 4 – Coûts, gouvernance et freins (M4) : ce qui bloque l'adoption et ce qui décide l'achat."""

import pandas as pd

from src.analyse.commun import part_parmi, parts_choix_multiples

# Libellés 2026 de AIAvoid (raisons d'éviter l'IA) et AIAdopt (facteurs d'adoption).
N_EVITE_PAS = "I do not avoid using AI at work or school"
HORS_FREINS = [N_EVITE_PAS, "Other, please specify:"]
HORS_CRITERES = ["Not sure", "Other, please specify"]


def freins(df: pd.DataFrame, top: int = 10) -> pd.DataFrame:
    """Vue 4a : raisons d'éviter l'IA. Part calculée sur tous les répondants à la question."""
    res = parts_choix_multiples(df, "freins_ia")
    return res[~res["modalite"].isin(HORS_FREINS)].head(top).reset_index(drop=True)


def part_evite_pas(df: pd.DataFrame) -> float:
    """Part des répondants qui n'évitent pas l'IA."""
    return part_parmi(df, "freins_ia", [N_EVITE_PAS])


def premier_frein(df: pd.DataFrame) -> str | None:
    """Indicateur du tableau de bord : raison d'éviter l'IA la plus citée."""
    res = freins(df, top=1)
    return None if res.empty else str(res.loc[0, "modalite"])


def freins_par_taille(df: pd.DataFrame, top: int = 6) -> pd.DataFrame:
    """Vue 4b : part de chaque frein par taille d'entreprise (format long : taille, modalite, n, part)."""
    principaux = freins(df, top=top)["modalite"].tolist()
    morceaux = []
    if "freins_ia" not in df or "taille_entreprise" not in df:
        principaux = []
    for taille, sous in (df.dropna(subset=["taille_entreprise"]).groupby("taille_entreprise") if principaux else []):
        parts = parts_choix_multiples(sous, "freins_ia")
        parts = parts[parts["modalite"].isin(principaux)]
        morceaux.append(parts.assign(taille=taille, n_taille=int(sous["freins_ia"].notna().sum())))
    if not morceaux:
        return pd.DataFrame(columns=["modalite", "n", "part", "taille", "n_taille"])
    return pd.concat(morceaux, ignore_index=True)


def criteres_modele(df: pd.DataFrame, top: int = 10) -> pd.DataFrame:
    """Vue 4c : facteurs qui comptent pour adopter ou garder un outil d'IA (AIAdopt, 3 choix max)."""
    res = parts_choix_multiples(df, "criteres_modele")
    return res[~res["modalite"].isin(HORS_CRITERES)].head(top).reset_index(drop=True)
