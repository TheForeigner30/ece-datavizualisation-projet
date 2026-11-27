"""Chargement du CSV brut et outils pour les questions à choix multiples."""

from pathlib import Path

import pandas as pd

from src.config import (
    CHOIX_MULTIPLES, COLONNES, DOSSIER_BRUT, DOSSIER_DEMO, SEPARATEUR_CHOIX,
)

NOM_FICHIER = "survey_results_public.csv"


def chemin_enquete(annee: int) -> tuple[Path, bool]:
    """Renvoie le chemin du CSV de l'année et indique s'il s'agit de données de démonstration."""
    reel = DOSSIER_BRUT / str(annee) / NOM_FICHIER
    if reel.exists():
        return reel, False
    demo = DOSSIER_DEMO / f"survey_demo_{annee}.csv"
    if demo.exists():
        return demo, True
    raise FileNotFoundError(
        f"Aucune donnée pour {annee}. Lancez `python scripts/telecharger.py --annee {annee}` "
        f"ou `python scripts/generer_demo.py`."
    )


def charger_enquete(chemin: Path) -> pd.DataFrame:
    """Lit le CSV et renomme les colonnes connues avec leur nom logique (pays, usage_ia…)."""
    df = pd.read_csv(chemin, low_memory=False)
    inverse = {v: k for k, v in COLONNES.items() if v in df.columns}
    df = df.rename(columns=inverse)
    manquantes = sorted(set(COLONNES) - set(df.columns))
    df.attrs["colonnes_manquantes"] = manquantes
    if "experience" in df.columns:
        df["experience_annees"] = experience_en_annees(df["experience"])
    return df


def experience_en_annees(serie: pd.Series) -> pd.Series:
    """Convertit YearsCode en nombre ('Less than 1 year' -> 0, 'More than 50 years' -> 51)."""
    remplacements = {"Less than 1 year": "0", "More than 50 years": "51"}
    return pd.to_numeric(serie.replace(remplacements), errors="coerce")


def separer_choix(serie: pd.Series, sep: str = SEPARATEUR_CHOIX) -> pd.Series:
    """Transforme 'A;B;C' en ['A', 'B', 'C'] ; une réponse vide reste vide (NaN)."""
    return serie.dropna().astype(str).str.split(sep)


def est_choix_multiple(colonne: str) -> bool:
    return colonne in CHOIX_MULTIPLES


def colonnes_disponibles(df: pd.DataFrame, colonnes: list[str]) -> list[str]:
    """Colonnes de la liste réellement présentes : utile tant que le schéma 2026 n'est pas confirmé."""
    return [c for c in colonnes if c in df.columns]
