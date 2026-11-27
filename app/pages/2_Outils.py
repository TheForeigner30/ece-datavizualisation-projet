"""Axe 2 – Outils et modèles (M2)."""

import plotly.graph_objects as go
import streamlit as st

import donnees
from affichage import COULEURS_ZONES, afficher_population, bandeau_demo, barres
from filtres import barre_filtres, cle_axe
from src.analyse import axe_2
from src.population import population_label

st.set_page_config(page_title="Axe 2 · Outils et modèles", layout="wide")
filtres = barre_filtres(donnees.roles_possibles())
_, demo = donnees.enquete(filtres.annee)
df = donnees.population_courante(filtres)
bandeau_demo(demo)

st.title("Axe 2 · Outils et modèles")
st.markdown("**Question pour l'ESN :** quels assistants, agents et modèles choisir ?")

top = st.slider("Nombre d'outils affichés", 5, 15, 10, key=cle_axe(2, "top"))

# 2a – Classement des agents de code
pop = population_label(df, "outils_utilises", filtres)
if afficher_population(pop):
    st.plotly_chart(barres(axe_2.classement_outils(df, top), "Agents de code les plus utilisés"),
                    use_container_width=True)

# 2b – Utilisé contre veut garder (haltères)
st.subheader("Ceux qu'on garde après les avoir essayés")
ecart = axe_2.utilise_contre_voulu(df, top).sort_values("utilise")
if afficher_population(population_label(df, "outils_voulus", filtres)):
    fig = go.Figure()
    for _, ligne in ecart.iterrows():
        fig.add_trace(go.Scatter(x=[ligne["utilise"], ligne["voulu"]], y=[ligne["modalite"]] * 2,
                                 mode="lines", line=dict(color="#D1D5DB", width=3), showlegend=False))
    fig.add_trace(go.Scatter(x=ecart["utilise"], y=ecart["modalite"], mode="markers", name="Utilisé",
                             marker=dict(color=COULEURS_ZONES["Monde"], size=11)))
    fig.add_trace(go.Scatter(x=ecart["voulu"], y=ecart["modalite"], mode="markers", name="Veut continuer",
                             marker=dict(color=COULEURS_ZONES["France"], size=11)))
    fig.update_layout(xaxis_tickformat=".0%", title="Utilisé contre veut continuer à utiliser",
                      margin=dict(l=10, r=10, t=50, b=10))
    st.plotly_chart(fig, use_container_width=True)

# 2c – Modèles (la comparaison 2025 viendra après harmonisation)
st.subheader("Modèles utilisés")
if afficher_population(population_label(df, "modeles_utilises", filtres)):
    st.plotly_chart(barres(axe_2.modeles(df, top), "Modèles utilisés"), use_container_width=True)
st.caption("Comparaison 2025 : uniquement pour les outils présents les deux années (docs/harmonisation.md).")
