"""Axe 1 – Adoption et usages (M1)."""

import plotly.express as px
import streamlit as st

import donnees
from affichage import COULEURS_ZONES, afficher_population, bandeau_demo, barres, barres_groupes, barres_par_zone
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

c1, c2 = st.columns(2)
c1.metric("Utilisent au moins un outil d'IA au travail", f"{axe_1.part_utilisateurs(df):.0%}")
c2.metric("Utilisent l'IA chaque jour", f"{axe_1.part_quotidiens(df):.0%}")

# 1a – Fréquence d'usage, zone choisie contre Monde
zones = [filtres.zone, "Monde"] if filtres.zone != "Monde" else ["Monde"]
pop = population_label(df, "frequence_ia", filtres)
if afficher_population(pop):
    freq = comparer_zones(df_complet, filtres, zones, axe_1.frequence_usage)
    st.plotly_chart(barres_par_zone(freq, x="modalite", titre="Fréquence d'usage de l'IA au travail, tous outils confondus",
                                    x_titre="Fréquence"), use_container_width=True)
st.caption("Fréquence la plus forte parmi les outils utilisés : un usage quotidien d'un seul outil compte comme quotidien.")

# 1b – Usage quotidien par tranche d'expérience
st.subheader("Qui adopte le plus ?")
if afficher_population(pop):
    par_exp = donnees.calcul_courant(axe_1.quotidien_par_experience, filtres)
    st.plotly_chart(barres_groupes(par_exp, "Part d'utilisateurs quotidiens par expérience", "Expérience"),
                    use_container_width=True)

# 1c / 1d – Types d'outils et fréquence par type
st.subheader("Quels types d'outils, et à quel rythme ?")
if afficher_population(population_label(df, "usage_ia", filtres)):
    st.plotly_chart(barres(axe_1.types_outils(df), "Types d'outils d'IA utilisés au travail"), use_container_width=True)
    st.caption("Question à choix multiples : les parts ne somment pas à 100 %.")
par_type = axe_1.frequence_par_type(df)
if not par_type.empty:
    fig = px.bar(par_type, x="part", y="type", color="modalite", orientation="h", barmode="stack",
                 title="Fréquence d'usage par type d'outil (parmi ses utilisateurs)", hover_data={"n": True},
                 category_orders={"modalite": axe_1.FREQUENCES},
                 color_discrete_sequence=[COULEURS_ZONES["France"], "#93C5FD", "#E5E7EB"])
    fig.update_layout(xaxis_tickformat=".0%", xaxis_title=None, yaxis_title=None, legend_title=None)
    st.plotly_chart(fig, use_container_width=True)

# 1e – Temps passé par les utilisateurs quotidiens, avec un filtre propre à l'axe (clé axe1_)
st.subheader("Combien de temps par jour ?")
comparer_monde = st.toggle("Comparer avec le Monde", key=cle_axe(1, "temps_monde"))
if afficher_population(population_label(df, "temps_quotidien", filtres)):
    if comparer_monde and filtres.zone != "Monde":
        temps = comparer_zones(df_complet, filtres, zones, axe_1.temps_quotidien)
        st.plotly_chart(barres_par_zone(temps, x="modalite", titre="Temps passé avec l'IA, utilisateurs quotidiens"),
                        use_container_width=True)
    else:
        st.plotly_chart(barres(axe_1.temps_quotidien(df), "Temps passé avec l'IA, utilisateurs quotidiens"),
                        use_container_width=True)

# 1f – Tâches (format de AIWorkCurrentlyUse à vérifier)
st.subheader("Sur quelles parties du travail ?")
if afficher_population(population_label(df, "taches_ia", filtres)):
    st.plotly_chart(barres(axe_1.taches(df), "Parties du travail déjà confiées à l'IA"), use_container_width=True)

