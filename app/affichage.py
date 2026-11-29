"""Briques d'affichage communes : bandeau, figures, population sous chaque figure.
Mêmes couleurs partout : une pour la France, une pour le Monde."""

import _racine  # noqa: F401
import pandas as pd
import plotly.express as px
import streamlit as st

from src.population import Population

COULEURS_ZONES = {"France": "#2563EB", "Europe de l'Ouest": "#7C3AED", "Monde": "#9CA3AF"}
COULEUR = COULEURS_ZONES["France"]


def pct(valeur: float) -> str:
    """0.47 -> '47 %' ; valeur absente (question non posée cette année) -> '–'."""
    return "–" if pd.isna(valeur) else f"{valeur:.0%}"


def bandeau_demo(demo: bool) -> None:
    if demo:
        st.warning("Données de démonstration (factices) : lancez `python scripts/telecharger.py` "
                   "pour utiliser l'enquête réelle.", icon="⚠️")


def afficher_population(pop: Population) -> bool:
    """Affiche « qui, quelle année, combien » ; renvoie False si la figure doit être masquée."""
    if pop.niveau == "masque":
        st.info(f"Moins de 30 répondants pour cette vue : figure masquée. {pop.texte}")
        return False
    if pop.niveau == "avertissement":
        st.caption(f"⚠️ Effectif faible, à lire avec prudence. {pop.texte}")
    else:
        st.caption(pop.texte)
    return True


def barres(resultat: pd.DataFrame, titre: str, couleur: str = COULEUR):
    """Barres horizontales triées, en pourcentage des répondants à la question."""
    data = resultat.sort_values("part")
    fig = px.bar(data, x="part", y="modalite", orientation="h", title=titre,
                 text=data["part"].map(lambda p: f"{p:.0%}"), hover_data={"n": True})
    fig.update_traces(marker_color=couleur, textposition="outside", cliponaxis=False)
    fig.update_layout(xaxis_tickformat=".0%", xaxis_title="Part des répondants à la question",
                      yaxis_title=None, margin=dict(l=10, r=40, t=50, b=10))
    return fig


def barres_groupes(resultat: pd.DataFrame, titre: str, x_titre: str | None = None, couleur: str = COULEUR):
    """Une barre par groupe (colonnes groupe, n, part), dans l'ordre reçu."""
    fig = px.bar(resultat, x="groupe", y="part", title=titre, hover_data={"n": True},
                 text=resultat["part"].map(lambda p: f"{p:.0%}"))
    fig.update_traces(marker_color=couleur, textposition="outside", cliponaxis=False)
    fig.update_layout(yaxis_tickformat=".0%", yaxis_title="Part", xaxis_title=x_titre,
                      margin=dict(l=10, r=10, t=50, b=10))
    return fig


def barres_par_zone(resultat: pd.DataFrame, x: str, titre: str, x_titre: str | None = None):
    """Barres groupées France / Monde (colonne `zone`), valeurs en `part`."""
    fig = px.bar(resultat, x=x, y="part", color="zone", barmode="group", title=titre,
                 color_discrete_map=COULEURS_ZONES, hover_data={"n": True})
    fig.update_layout(yaxis_tickformat=".0%", yaxis_title="Part", xaxis_title=x_titre,
                      legend_title=None, margin=dict(l=10, r=10, t=50, b=10))
    return fig
