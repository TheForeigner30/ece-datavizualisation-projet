"""Axe 1 – Adoption et usages (M1)."""

import streamlit as st

import donnees
from affichage import afficher_population, bandeau_demo, barres, barres_groupes, barres_par_zone
from filtres import barre_filtres, cle_axe
from src.analyse import axe_1
from src.analyse.commun import comparer_zones
from src.population import population_label

st.set_page_config(page_title="Axe 1 · Adoption et usages", layout="wide")
filtres = barre_filtres(donnees.roles_possibles())
df_complet, demo = donnees.enquete(filtres.annee)
df = donnees.population_courante(filtres)
bandeau_demo(demo)

st.title("Axe 1 · Adoption et usages")
st.markdown("**Question pour l'ESN :** qui utilise déjà l'IA, à quelle fréquence, et sur quelles tâches ?")

# 1a – Fréquence d'usage, zone choisie contre Monde
zones = [filtres.zone, "Monde"] if filtres.zone != "Monde" else ["Monde"]
freq = comparer_zones(df_complet, filtres, zones, axe_1.frequence_usage)
pop = population_label(df, "usage_ia", filtres)
if afficher_population(pop):
    st.plotly_chart(barres_par_zone(freq, x="modalite", titre="Fréquence d'usage des outils d'IA"),
                    use_container_width=True)

# 1b – Usage quotidien par tranche d'expérience
st.subheader("Qui adopte le plus ?")
par_exp = donnees.calcul_courant(axe_1.quotidien_par_experience, filtres)
if afficher_population(pop):
    st.plotly_chart(barres_groupes(par_exp, "Part d'utilisateurs quotidiens par expérience", "Expérience"),
                    use_container_width=True)

# 1c – Tâches, avec un filtre propre à l'axe (clé préfixée axe1_)
st.subheader("Sur quelles tâches ?")
choix = st.multiselect("Limiter aux fréquences d'usage", axe_1.ORDRE_USAGE[:3], key=cle_axe(1, "frequence"))
df_taches = df[df["usage_ia"].isin(choix)] if choix else df
pop_taches = population_label(df_taches, "taches_ia", filtres)
if afficher_population(pop_taches):
    st.plotly_chart(barres(axe_1.taches(df_taches), "Tâches confiées à l'IA"), use_container_width=True)
st.caption("Question à choix multiples : les parts ne somment pas à 100 %.")
