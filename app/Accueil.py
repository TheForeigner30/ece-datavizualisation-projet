"""Tableau de bord principal (M4) : le message pour l'ESN, trois indicateurs,
la figure principale et une carte par axe. Lancement : streamlit run app/Accueil.py"""

from dataclasses import replace

import streamlit as st

import donnees
from affichage import pct, afficher_population, bandeau_demo, barres_par_zone
from filtres import barre_filtres
from src.analyse import axe_1, axe_2, axe_3, axe_4
from src.analyse.commun import comparer_zones
from src.population import appliquer_filtres, population_label

st.set_page_config(page_title="L'IA chez les développeurs – ESN", layout="wide")

filtres = barre_filtres(donnees.roles_possibles())
df_complet, demo = donnees.enquete(filtres.annee)
df = donnees.population_courante(filtres)

bandeau_demo(demo)
st.caption(population_label(df, "frequence_ia", filtres).texte)

st.title("Les développeurs ont adopté l'IA, mais ne lui font confiance que s'ils peuvent vérifier")
st.markdown("**Pour l'ESN :** équiper sans outiller la vérification, c'est payer pour un outil sous-utilisé.")

# Trois indicateurs
c1, c2, c3 = st.columns(3)
c1.metric("Utilisent l'IA chaque jour", pct(axe_1.part_quotidiens(df)))
c2.metric("Font confiance à l'IA seulement s'ils peuvent vérifier", pct(axe_3.part_confiance_conditionnelle(df)))
c3.metric("Première raison d'éviter l'IA", axe_4.premier_frein(df) or "–")

# Figure principale : confiance selon la fréquence d'usage, zone choisie contre Monde
part_reguliers = axe_3.part_verification_reguliers(df)
if part_reguliers == part_reguliers:   # faux seulement pour NaN (question absente cette année-là)
    st.subheader(f"{pct(part_reguliers)} des utilisateurs quotidiens ou hebdomadaires ne font confiance "
                 "à l'IA que s'ils peuvent vérifier le résultat")
else:
    st.subheader("Confiance dans l'IA selon la fréquence d'usage")
zones = [filtres.zone, "Monde"] if filtres.zone != "Monde" else ["Monde"]
resultat = comparer_zones(df_complet, filtres, zones, axe_3.confiance_selon_usage)
st.plotly_chart(
    barres_par_zone(resultat, x="groupe", titre="Part qui fait confiance à l'IA quand elle peut vérifier le résultat, selon la fréquence d'usage",
                    x_titre="Fréquence d'usage"),
    use_container_width=True,
)
st.caption("Les utilisateurs occasionnels (Monthly or Infrequent) choisissent moins souvent cette réponse ; "
           "leur effectif est faible : voir le n en survolant les barres.")
for zone in zones:
    sous = appliquer_filtres(df_complet, replace(filtres, zone=zone))
    afficher_population(population_label(sous, "confiance_ia", replace(filtres, zone=zone)))

# Une carte par axe
st.subheader("Les quatre axes")
cartes = st.columns(4)
with cartes[0]:
    st.metric("1 · Adoption et usages", pct(axe_1.part_quotidiens(df)), help="Utilisateurs quotidiens")
    st.page_link("pages/1_Adoption.py", label="Ouvrir l'axe 1", icon="➡️")
with cartes[1]:
    outils = donnees.calcul_courant(axe_2.classement_outils, filtres)
    st.metric("2 · Outils et modèles", outils.iloc[0]["modalite"] if not outils.empty else "–", help="Outil le plus utilisé")
    st.page_link("pages/2_Outils.py", label="Ouvrir l'axe 2", icon="➡️")
with cartes[2]:
    st.metric("3 · Confiance", pct(axe_3.part_confiance_conditionnelle(df)), help="Confiance seulement si le résultat est vérifiable")
    st.page_link("pages/3_Confiance.py", label="Ouvrir l'axe 3", icon="➡️")
with cartes[3]:
    st.metric("4 · Coûts et freins", axe_4.premier_frein(df) or "–", help="Première raison d'éviter l'IA")
    st.page_link("pages/4_Couts.py", label="Ouvrir l'axe 4", icon="➡️")

st.divider()
st.caption("Répondants volontaires à une enquête en ligne de Stack Overflow : ce ne sont pas « les développeurs "
           "français ». Méthode, biais et harmonisation 2025 : page Méthode.")
st.page_link("pages/5_Methode.py", label="Méthode", icon="📐")
