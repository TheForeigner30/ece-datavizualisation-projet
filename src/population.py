"""Définition de la population et étiquette « qui, quelle année, combien » de chaque figure."""

import re
from dataclasses import dataclass, field

import pandas as pd

from src.config import N_AVERTISSEMENT, N_MASQUE, TRANCHES_EXPERIENCE, ZONES


@dataclass
class Filtres:
    """Filtres communs à toutes les pages (stockés côté app dans st.session_state)."""
    zone: str = "France"
    annee: int = 2026
    roles: list[str] = field(default_factory=list)        # vide = tous
    experience: list[str] = field(default_factory=list)   # vide = toutes les tranches


@dataclass
class Population:
    n: int
    texte: str
    niveau: str  # "ok", "avertissement" ou "masque"

    @property
    def affichable(self) -> bool:
        return self.niveau != "masque"


def tranche_experience(annees: pd.Series) -> pd.Series:
    """Range chaque répondant dans une des tranches communes."""
    bornes = [t[1] for t in TRANCHES_EXPERIENCE] + [TRANCHES_EXPERIENCE[-1][2]]
    noms = [t[0] for t in TRANCHES_EXPERIENCE]
    return pd.cut(annees, bins=bornes, labels=noms, right=False)


def appliquer_filtres(df: pd.DataFrame, filtres: Filtres) -> pd.DataFrame:
    """Applique zone, rôles et tranches d'expérience. L'année est choisie au chargement."""
    masque = pd.Series(True, index=df.index)
    pays = ZONES.get(filtres.zone)
    if pays is not None and "pays" in df:
        masque &= df["pays"].isin(pays)
    if filtres.roles and "role" in df:
        motif = "|".join(re.escape(r) for r in filtres.roles)
        masque &= df["role"].fillna("").str.contains(motif, regex=True)
    if filtres.experience and "experience_annees" in df:
        masque &= tranche_experience(df["experience_annees"]).isin(filtres.experience)
    return df[masque]


def population_label(df: pd.DataFrame, colonne: str, filtres: Filtres, annee: int | None = None) -> Population:
    """n = répondants qui ont répondu à la question APRÈS filtres (pas la taille du filtre).

    `df` doit déjà être filtré. Renvoie le texte affiché sous la figure et le niveau
    d'alerte selon les seuils N_MASQUE et N_AVERTISSEMENT.
    """
    annee = annee or filtres.annee
    n = int(df[colonne].notna().sum()) if colonne in df else 0
    precisions = []
    if filtres.roles:
        precisions.append("rôles : " + ", ".join(filtres.roles))
    if filtres.experience:
        precisions.append("expérience : " + ", ".join(filtres.experience))
    detail = f" ({' ; '.join(precisions)})" if precisions else ""
    n_texte = f"{n:,}".replace(",", " ")
    texte = (
        f"Développeurs volontaires répondant à l'enquête Stack Overflow {annee}, "
        f"{filtres.zone}{detail}, n = {n_texte} ayant répondu à la question"
    )
    if n < N_MASQUE:
        niveau = "masque"
    elif n < N_AVERTISSEMENT:
        niveau = "avertissement"
    else:
        niveau = "ok"
    return Population(n=n, texte=texte, niveau=niveau)
