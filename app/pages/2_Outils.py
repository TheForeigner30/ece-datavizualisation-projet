"""Axe 2 – Outils et modèles (M2)."""

import plotly.express as px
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

# Filtres propres à l'axe (clés préfixées axe2_)
c1, c2 = st.columns([2, 1])
famille = c1.radio("Famille", ["outils", "modeles"], horizontal=True, key=cle_axe(2, "famille"),
                   format_func={"outils": "Agents de code", "modeles": "Modèles de langage"}.get)
top = c2.slider("Nombre affiché", 5, 15, 10, key=cle_axe(2, "top"))
nom = "agents de code" if famille == "outils" else "modèles"
colonnes = axe_2.FAMILLES[famille]

# 2a – Classement
st.subheader(f"Les {nom} les plus utilisés")
pop = population_label(df, colonnes["utilise"], filtres)
if afficher_population(pop):
    st.plotly_chart(barres(axe_2.classement(df, famille, top), f"Part des répondants ayant utilisé chaque {nom[:-1]}"),
                    use_container_width=True)
    st.caption("Question à choix multiples : les parts ne somment pas à 100 %.")

# 2b – Répandu et gardé : part d'utilisation contre taux de rétention
st.subheader("Répandus, et gardés par ceux qui les utilisent ?")
ret = axe_2.retention(df, famille).head(top)
if colonnes["admire"] not in df:
    st.info(f"Colonne « admiré » introuvable pour les {nom} : vérifier son nom dans src/config.py.")
elif ret.empty:
    st.info("Aucun outil n'atteint 30 utilisateurs avec ces filtres : élargissez la zone.")
else:
    fig = px.scatter(ret, x="part_utilisation", y="retention", text="modalite",
                     hover_data={"n_utilise": True, "n_admire": True},
                     title="Part d'utilisation et taux de rétention",
                     labels={"part_utilisation": "Part des répondants qui l'ont utilisé",
                             "retention": "Parmi ses utilisateurs, part qui veut continuer"})
    fig.update_traces(marker=dict(size=12, color=COULEURS_ZONES["France"]), textposition="top center")
    fig.update_layout(xaxis_tickformat=".0%", yaxis_tickformat=".0%", margin=dict(l=10, r=10, t=50, b=10))
    st.plotly_chart(fig, use_container_width=True)
    st.caption(f"En haut à droite : répandu et gardé. Outils utilisés par moins de 30 répondants retirés. {pop.texte}")
    with st.expander("Voir les effectifs"):
        st.dataframe(ret, use_container_width=True, hide_index=True)

# 2c – Envie : ce qu'ils veulent utiliser dans les 6 prochains mois
st.subheader("Ce qu'ils veulent utiliser dans les 6 prochains mois")
if colonnes["voulu"] in df and afficher_population(population_label(df, colonnes["voulu"], filtres)):
    st.plotly_chart(barres(axe_2.envie(df, famille, top), f"{nom.capitalize()} que les répondants veulent utiliser"),
                    use_container_width=True)

# 2d – Modèles : 2025 contre 2026, seulement après harmonisation
st.subheader("Modèles : 2025 contre 2026")
correspondance = axe_2.lire_correspondance()
try:
    donnees.enquete(2025)
    df_2025 = donnees.population(2025, filtres.zone, tuple(filtres.roles), tuple(filtres.experience))
    df_2026 = donnees.population(2026, filtres.zone, tuple(filtres.roles), tuple(filtres.experience))
except FileNotFoundError:
    df_2025 = None
if df_2025 is None:
    st.info("Données 2025 absentes : téléchargez-les dans data/raw/2025/.")
elif correspondance.empty:
    st.info("Table data/harmonisation_modeles.csv vide : aucune comparaison tant que les modèles "
            "des deux années ne sont pas mis en correspondance.")
else:
    comp = axe_2.comparaison_modeles(df_2025, df_2026, correspondance)
    fig = px.bar(comp, x="part", y="libelle", color="annee", barmode="group", orientation="h",
                 hover_data={"n": True}, title="Part des répondants ayant utilisé chaque modèle",
                 color_discrete_map={"2025": COULEURS_ZONES["Monde"], "2026": COULEURS_ZONES["France"]})
    fig.update_layout(xaxis_tickformat=".0%", xaxis_title=None, yaxis_title=None, legend_title=None)
    st.plotly_chart(fig, use_container_width=True)
    col_m = axe_2.FAMILLES["modeles"]["utilise"]
    n25 = int(df_2025[col_m].notna().sum()) if col_m in df_2025 else 0
    n26 = int(df_2026[col_m].notna().sum()) if col_m in df_2026 else 0
    st.caption(f"{filtres.zone} · n = {n25} répondants en 2025, {n26} en 2026, mêmes filtres. "
               "Seuls les modèles de la table d'harmonisation sont comparés (docs/harmonisation.md).")
