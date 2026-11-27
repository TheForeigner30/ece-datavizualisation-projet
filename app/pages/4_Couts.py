"""Axe 4 – Coûts, gouvernance et freins (M4)."""

import plotly.express as px
import streamlit as st

import donnees
from affichage import afficher_population, bandeau_demo, barres
from filtres import barre_filtres, cle_axe
from src.analyse import axe_4
from src.population import population_label

st.set_page_config(page_title="Axe 4 · Coûts et freins", layout="wide")
filtres = barre_filtres(donnees.roles_possibles())
_, demo = donnees.enquete(filtres.annee)
df = donnees.population_courante(filtres)
bandeau_demo(demo)

st.title("Axe 4 · Coûts, gouvernance et freins")
st.markdown("**Question pour l'ESN :** qu'est-ce qui bloque l'adoption, et comment en maîtriser le coût ?")

# Filtre propre à l'axe : secteur
secteurs = sorted(df["secteur"].dropna().unique()) if "secteur" in df else []
choix = st.multiselect("Secteurs (vide = tous)", secteurs, key=cle_axe(4, "secteurs"))
df = df[df["secteur"].isin(choix)] if choix else df

# 4a – Freins
if afficher_population(population_label(df, "freins_ia", filtres)):
    st.plotly_chart(barres(axe_4.freins(df), "Freins à l'adoption de l'IA"), use_container_width=True)

# 4b – Freins par taille d'entreprise (carte de chaleur)
st.subheader("Les freins selon la taille d'entreprise")
par_taille = axe_4.freins_par_taille(df)
if not par_taille.empty:
    table = par_taille.pivot(index="modalite", columns="taille", values="part")
    fig = px.imshow(table, text_auto=".0%", color_continuous_scale="Blues", aspect="auto",
                    title="Part des répondants citant chaque frein")
    fig.update_layout(coloraxis_showscale=False, xaxis_title=None, yaxis_title=None)
    st.plotly_chart(fig, use_container_width=True)
    effectifs = par_taille.drop_duplicates("taille").set_index("taille")["n_taille"]
    st.caption("n par taille : " + " · ".join(f"{t} : {n}" for t, n in effectifs.items()))

# 4c – Critères de choix d'un modèle
st.subheader("Ce qui décide l'achat")
if afficher_population(population_label(df, "criteres_modele", filtres)):
    st.plotly_chart(barres(axe_4.criteres_modele(df), "Critères de choix d'un modèle"), use_container_width=True)
