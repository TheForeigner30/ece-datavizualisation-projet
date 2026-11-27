"""Barre de filtres commune. Les choix vivent dans st.session_state pour survivre
au changement de page. Les filtres propres à un axe utilisent des clés préfixées
(axe1_, axe2_…) via `cle_axe`."""

import _racine  # noqa: F401
import streamlit as st

from src.config import ANNEES, TRANCHES_EXPERIENCE, ZONES
from src.population import Filtres

DEFAUTS = {"zone": "France", "annee": ANNEES[0], "roles": [], "experience": []}


def reinitialiser() -> None:
    """Réinitialise les filtres persistants au périmètre par défaut du projet."""
    for cle, valeur in DEFAUTS.items():
        st.session_state[cle] = valeur.copy() if isinstance(valeur, list) else valeur


def _persistant(cle: str) -> str:
    """Les clés de widget sont effacées quand on change de page : on garde la valeur
    dans une clé à nous (`cle`) et on la recopie dans la clé du widget (`_w_cle`)."""
    if cle not in st.session_state:
        st.session_state[cle] = DEFAUTS[cle]
    cle_widget = f"_w_{cle}"
    st.session_state[cle_widget] = st.session_state[cle]
    return cle_widget


def _sauver(cle: str) -> None:
    st.session_state[cle] = st.session_state[f"_w_{cle}"]


def barre_filtres(roles_possibles: list[str]) -> Filtres:
    """Affiche les filtres communs dans la barre latérale et renvoie les choix."""
    with st.sidebar:
        st.header("Population")
        st.radio("Zone géographique", list(ZONES), key=_persistant("zone"), on_change=_sauver, args=("zone",))
        st.selectbox("Année", ANNEES, key=_persistant("annee"), on_change=_sauver, args=("annee",))
        st.multiselect("Rôles (vide = tous)", roles_possibles, key=_persistant("roles"),
                       on_change=_sauver, args=("roles",))
        st.multiselect("Expérience (vide = toutes)", [t[0] for t in TRANCHES_EXPERIENCE],
                       key=_persistant("experience"), on_change=_sauver, args=("experience",))
        st.button("Réinitialiser les filtres", key="reinitialiser_filtres", on_click=reinitialiser,
                  width="stretch")
        st.caption("Le bouton rétablit France, 2026 et tous les profils et niveaux d'expérience.")
    return Filtres(**{k: st.session_state[k] for k in DEFAUTS})


def cle_axe(numero: int, nom: str) -> str:
    """Clé de session d'un filtre propre à un axe : cle_axe(1, 'tache') -> 'axe1_tache'."""
    return f"axe{numero}_{nom}"
