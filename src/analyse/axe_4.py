"""Axe 4 – Coûts, gouvernance et freins (M4) : ce qui bloque l'adoption et ce qui décide l'achat."""

import pandas as pd

from src.analyse.commun import parts_choix_multiples, repartition

SANS_FREIN = "I do not avoid using AI at work or school"


def freins(df: pd.DataFrame, top: int = 10) -> pd.DataFrame:
    """Raison principale d'évitement (AIAvoid, choix unique)."""
    return repartition(df, "freins_ia").query("modalite != @SANS_FREIN").head(top)


def premier_frein(df: pd.DataFrame) -> str | None:
    """Indicateur du tableau de bord : frein le plus cité."""
    res = freins(df, top=1)
    return None if res.empty else str(res.iloc[0]["modalite"])


def freins_par_taille(df: pd.DataFrame, top: int = 6) -> pd.DataFrame:
    """Vue 4b : part de chaque frein par taille d'entreprise (format long : taille, modalite, n, part)."""
    principaux = freins(df, top=top)["modalite"].tolist()
    morceaux = []
    for taille, sous in df.dropna(subset=["taille_entreprise"]).groupby("taille_entreprise"):
        parts = freins(sous)
        parts = parts[parts["modalite"].isin(principaux)]
        morceaux.append(parts.assign(taille=taille, n_taille=int(sous["freins_ia"].notna().sum())))
    if not morceaux:
        return pd.DataFrame(columns=["modalite", "n", "part", "taille", "n_taille"])
    return pd.concat(morceaux, ignore_index=True)


def criteres_modele(df: pd.DataFrame, top: int = 10) -> pd.DataFrame:
    """Vue 4c : critères de choix d'un modèle (qualité, coût…)."""
    if "criteres_modele" not in df:
        return pd.DataFrame(columns=["modalite", "n", "part"])
    return parts_choix_multiples(df, "criteres_modele", top=top)
