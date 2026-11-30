"""Cache de l'app : le CSV est lu une seule fois par session serveur, les agrégats
ne sont recalculés que si les filtres changent. Aucun calcul ici : on appelle src/."""

import _racine  # noqa: F401  (doit précéder les imports de src)
import pandas as pd
import streamlit as st

from src.chargement import charger_enquete, chemin_enquete, separer_choix
from src.config import ANNEE_PRINCIPALE
from src.population import Filtres, appliquer_filtres
from src.telechargement import telecharger

@st.cache_data(show_spinner="Chargement de l'enquête…")
def enquete(annee: int) -> tuple[pd.DataFrame, bool]:
    """Renvoie (données de l'année, est_demo).

    Sans vraies données (clone frais, application en ligne), on les télécharge d'abord ;
    les données de démonstration ne servent que si le téléchargement échoue.
    """
    try:
        chemin, demo = chemin_enquete(annee)
    except FileNotFoundError:
        chemin, demo = None, True
    if demo:
        with st.spinner(f"Premier lancement : téléchargement de l'enquête {annee} (environ 130 Mo)…"):
            try:
                telecharger(annee, afficher=lambda _: None)
                chemin, demo = chemin_enquete(annee)
            except RuntimeError as erreur:
                if chemin is None:
                    raise FileNotFoundError(str(erreur)) from erreur
    return charger_enquete(chemin, annee), demo


@st.cache_data
def roles_possibles() -> list[str]:
    """Rôles proposés dans la barre de filtres (lus dans l'année principale)."""
    df, _ = enquete(ANNEE_PRINCIPALE)
    if "role" not in df:
        return []
    return sorted(separer_choix(df["role"]).explode().str.strip().unique())


@st.cache_data
def population(annee: int, zone: str, roles: tuple[str, ...], experience: tuple[str, ...]) -> pd.DataFrame:
    """Population filtrée. Les listes passent en tuples pour être hachables par le cache."""
    df, _ = enquete(annee)
    return appliquer_filtres(df, Filtres(zone=zone, annee=annee, roles=list(roles), experience=list(experience)))


def population_courante(filtres: Filtres) -> pd.DataFrame:
    return population(filtres.annee, filtres.zone, tuple(filtres.roles), tuple(filtres.experience))


@st.cache_data
def _calcul(nom: str, _fonction, annee: int, zone: str, roles: tuple[str, ...], experience: tuple[str, ...]):
    """`nom` sert de clé de cache ; `_fonction` (préfixe _) n'est pas hachée par Streamlit."""
    return _fonction(population(annee, zone, roles, experience))


def calcul_courant(fonction, filtres: Filtres):
    """Résultat mis en cache d'une fonction de src/analyse sur la population filtrée."""
    nom = f"{fonction.__module__}.{fonction.__qualname__}"
    return _calcul(nom, fonction, filtres.annee, filtres.zone, tuple(filtres.roles), tuple(filtres.experience))
