"""Axe 3 – Confiance et vérification (M3)."""

import streamlit as st

import donnees
from affichage import afficher_population, bandeau_demo, barres, barres_groupes, barres_par_zone
from filtres import barre_filtres, cle_axe
from src.analyse import axe_3
from src.analyse.commun import comparer_zones
from src.population import population_label

st.set_page_config(page_title="Axe 3 · Confiance", layout="wide")
filtres = barre_filtres(donnees.roles_possibles())
df_complet, demo = donnees.enquete(filtres.annee)
df = donnees.population_courante(filtres)
bandeau_demo(demo)

st.title("Axe 3 · Confiance et vérification")
st.markdown("**Question pour l'ESN :** à quelles conditions les développeurs font-ils confiance aux résultats de l'IA ?")

# 3a – Niveaux de confiance (AITrust)
pop = population_label(df, "confiance_ia", filtres)
if afficher_population(pop):
    st.metric("Font confiance à l'IA seulement s'ils peuvent vérifier", f"{axe_3.part_confiance_conditionnelle(df):.0%}")
    comparer = st.toggle("Comparer avec le Monde", key=cle_axe(3, "monde"))
    if comparer and filtres.zone != "Monde":
        niveaux = comparer_zones(df_complet, filtres, [filtres.zone, "Monde"], axe_3.niveaux_confiance)
        st.plotly_chart(barres_par_zone(niveaux, x="modalite", titre="Confiance dans les résultats de l'IA au travail"),
                        use_container_width=True)
    else:
        st.plotly_chart(barres(axe_3.niveaux_confiance(df), "Confiance dans les résultats de l'IA au travail"),
                        use_container_width=True)

# 3b – Confiance selon la fréquence d'usage (figure principale du tableau de bord)
st.subheader("La confiance selon l'usage")
if afficher_population(pop):
    st.plotly_chart(barres_groupes(axe_3.confiance_selon_usage(df),
                                   "Part qui fait confiance quand elle peut vérifier, selon la fréquence d'usage",
                                   "Fréquence d'usage"), use_container_width=True)

# 3c – Signaux de confiance dans l'information de travail (TrustReason)
st.subheader("Ce qui fait qu'on se fie à une information")
if afficher_population(population_label(df, "conditions_confiance", filtres)):
    st.plotly_chart(barres(axe_3.conditions_confiance(df), "Signaux qui comptent pour se fier à une information de travail"),
                    use_container_width=True)
    st.caption("Question sur l'information de travail en général, pas sur l'IA. Jusqu'à 5 choix : "
               "les parts ne somment pas à 100 %.")

