"""Axe 3 – Confiance et vérification (M3)."""

import streamlit as st

import donnees
from affichage import afficher_population, bandeau_demo, barres, barres_groupes
from filtres import barre_filtres, cle_axe
from src.analyse import axe_3
from src.population import population_label

st.set_page_config(page_title="Axe 3 · Confiance", layout="wide")
filtres = barre_filtres(donnees.roles_possibles())
_, demo = donnees.enquete(filtres.annee)
df = donnees.population_courante(filtres)
bandeau_demo(demo)

st.title("Axe 3 · Confiance et vérification")
st.markdown("**Question pour l'ESN :** à quelles conditions les développeurs font-ils confiance aux résultats ?")

# 3a – Conditions de confiance
pop = population_label(df, "conditions_confiance", filtres)
if afficher_population(pop):
    part = axe_3.part_confiance_conditionnelle(df)
    st.metric("Ne font confiance qu'en vérifiant", f"{part:.0%}")
    st.plotly_chart(barres(axe_3.conditions_confiance(df), "Conditions de confiance"), use_container_width=True)

# 3b – Confiance selon la fréquence d'usage (figure principale du tableau de bord)
st.subheader("La confiance selon l'usage")
seulement_utilisateurs = st.toggle("Seulement les utilisateurs de l'IA", key=cle_axe(3, "utilisateurs"))
df_3b = df[df["usage_ia"].str.startswith("Yes", na=False)] if seulement_utilisateurs else df
if afficher_population(population_label(df_3b, "confiance_ia", filtres)):
    st.plotly_chart(barres_groupes(axe_3.confiance_selon_usage(df_3b),
                                   "Part qui fait confiance aux résultats, selon la fréquence d'usage",
                                   "Fréquence d'usage"), use_container_width=True)

# 3c – Importance des sources : à construire quand la colonne 2026 sera identifiée.
st.subheader("Importance des sources citées")
st.info("Vue à construire : colonne 2026 à identifier dans le notebook (axe_3.ipynb).")
