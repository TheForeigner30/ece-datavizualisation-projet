"""Briques d'affichage communes : bandeau, figures, population sous chaque figure.
Mêmes couleurs partout : une pour la France, une pour le Monde."""

import _racine  # noqa: F401
import pandas as pd
import altair as alt
import plotly.express as px
import streamlit as st

from src.population import Population

COULEURS_ZONES = {"France": "#2563EB", "Europe de l'Ouest": "#7C3AED", "Monde": "#9CA3AF"}
COULEUR = COULEURS_ZONES["France"]
COULEURS_TRUST = {
    "I trust it when I can easily verify the output": "#2563EB",
    "I trust it for many tasks, but not important work decisions": "#55A8C8",
    "I trust it for low-risk work tasks only": "#75B7A1",
    "I do not trust it for most work tasks": "#E07A5F",
    "I trust it for many tasks, including important work decisions": "#2F6B55",
    "Not sure / I do not use AI tools": "#929AA3",
}


def cartes_kpi(items: list[tuple[str, str, str]]) -> None:
    """Affiche des KPI encadrés, libellé, valeur et effectif valide n/N."""
    colonnes = st.columns(len(items), border=True)
    for colonne, (libelle, valeur, effectif) in zip(colonnes, items):
        with colonne:
            st.metric(libelle, valeur)
            st.caption(effectif)


def fig_distribution(resultat: pd.DataFrame, colonne: str, titre: str, population: str,
                     source: str, couleurs: dict[str, str] | None = None) -> alt.Chart:
    """Diagramme en barres à axe nul et annotation de source, population et dénominateur."""
    data = resultat.copy()
    n = int(data["n"].sum()) if not data.empty else 0
    data["pourcentage"] = data["part"] * 100
    base = alt.Chart(data)
    bars = base.mark_bar(cornerRadiusEnd=3).encode(
        x=alt.X("pourcentage:Q", title="Part des réponses valides (%)", scale=alt.Scale(domain=[0, 100]), axis=alt.Axis(format=".0f")),
        y=alt.Y(f"{colonne}:N", sort="-x", title=None),
        color=(alt.Color(f"{colonne}:N", scale=alt.Scale(domain=list(couleurs), range=list(couleurs.values())), legend=None)
               if couleurs else alt.value(COULEUR)),
        tooltip=[alt.Tooltip(f"{colonne}:N", title="Réponse"), alt.Tooltip("n:Q", title="Répondants"),
                 alt.Tooltip("part:Q", title="Part", format=".1%")],
    )
    labels = base.mark_text(align="left", baseline="middle", dx=4).encode(
        x=alt.X("pourcentage:Q", scale=alt.Scale(domain=[0, 100])),
        y=alt.Y(f"{colonne}:N", sort="-x"),
        text=alt.Text("part:Q", format=".1%"),
    )
    return (bars + labels).properties(
        title=alt.TitleParams(text=titre, subtitle=f"{source} · Population : {population} · n = {n:,} réponses valides".replace(",", " ")),
        height=max(145, 34 * len(data)),
    ).configure_view(stroke=None).configure_axis(labelFontSize=12, titleFontSize=12, labelLimit=0, labelLineHeight=15).configure_legend(labelLimit=0)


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
