"""Axe 3 – confiance, vérification et traçabilité."""
import altair as alt
import pandas as pd
import streamlit as st
import donnees
from affichage import afficher_population, bandeau_demo, cartes_kpi, fig_distribution
from filtres import barre_filtres, cle_axe
from src.analyse import axe_3
from src.population import population_label

st.set_page_config(page_title="Axe 3 · Confiance", layout="wide")
filtres = barre_filtres(donnees.roles_possibles())
_, demo = donnees.enquete(filtres.annee)
df = donnees.population_courante(filtres)
bandeau_demo(demo)
st.title("Confiance, vérification et traçabilité")
st.markdown("**Question métier :** quelles conditions de confiance et quelles pratiques de contrôle encadrer pour déployer des assistants IA auprès des développeurs ?")
st.caption(f"Population : {filtres.zone} · année {filtres.annee} · {len(df):,} répondants filtrés".replace(",", " "))

trust, nt = axe_3.part_confiance_conditionnelle_kpi(df)
sources, ns = axe_3.part_sources_importantes_kpi(df)
verif = axe_3.pratiques_verification(df)
nv = int(df["verification_ia"].notna().sum())
def pct(value, n): return "Masqué" if n < 30 or pd.isna(value) else f"{value:.0%}"
local = verif.loc[verif.modalite == "Run it locally", "part"].iloc[0] if "Run it locally" in verif.modalite.values else float("nan")
as_is = verif.loc[verif.modalite == "Use as-is", "part"].iloc[0] if "Use as-is" in verif.modalite.values else float("nan")
cartes_kpi([("Confiance si vérifiable", pct(trust, nt), f"n = {nt}"), ("Exécution locale", pct(local, nv), f"n = {nv}"), ("Sources importantes", pct(sources, ns), f"n = {ns}"), ("Utilisées telles quelles", pct(as_is, nv), f"n = {nv}")])

st.subheader("1 · Conditions de confiance selon les profils")
seg = st.selectbox("Dimension de segmentation", ["Expérience", "Fréquence d'utilisation", "Rôle"], key=cle_axe(3, "segmentation"))
if seg == "Expérience":
    from src.config import TRANCHES_EXPERIENCE
    labels = pd.Series(index=df.index, dtype="object")
    for label, bas, haut in TRANCHES_EXPERIENCE: labels[(df.experience_annees >= bas) & (df.experience_annees < haut)] = label
    work, groupe = df.assign(segment=labels), "segment"
elif seg == "Fréquence d'utilisation": work, groupe = df.rename(columns={"usage_ia": "segment"}), "segment"
else: work, groupe = df.rename(columns={"role": "segment"}), "segment"
dist, exclus = axe_3.confiance_par_groupe(work, groupe)
if exclus: st.info("Groupes masqués sous 30 répondants valides : " + ", ".join(exclus))
if dist.empty: st.info("Aucun groupe ne dépasse 30 répondants valides.")
else:
    st.altair_chart(alt.Chart(dist).mark_bar().encode(x=alt.X("sum(part):Q", stack="normalize", title="Part (%)", axis=alt.Axis(format=".0%")), y=alt.Y("groupe:N", title=None), color=alt.Color("modalite:N", title="Condition"), tooltip=["groupe", "modalite", "n", alt.Tooltip("part:Q", format=".1%")] ).properties(height=max(180, 38 * dist.groupe.nunique()), title="AITrust par groupe"), width="stretch")
st.caption("Source : Stack Overflow Developer Survey 2026 · n = répondants valides de chaque groupe.")

st.subheader("2 · Pratiques de vérification")
if afficher_population(population_label(df, "verification_ia", filtres)) and not verif.empty:
    st.altair_chart(alt.Chart(verif).mark_bar().encode(x=alt.X("part:Q", title="Part des répondants (%)", axis=alt.Axis(format=".0%"), scale=alt.Scale(domain=[0, 1])), y=alt.Y("modalite:N", sort=axe_3.VERIFICATIONS, title=None), color=alt.condition(alt.datum.modalite == "Use as-is", alt.value("#E07A5F"), alt.value("#2563EB")), tooltip=["modalite", "n", alt.Tooltip("part:Q", format=".1%")] ).properties(title="Actions déclarées avant l'utilisation"), width="stretch")
st.caption("Dénominateur : répondants distincts à AIWorkNext. Les choix sont multiples, donc les parts ne somment pas à 100 %. « Use as-is » ne signifie pas nécessairement absence totale de contrôle.")

st.subheader("3 · Relation entre confiance et vérification")
heat, exclus = axe_3.confiance_verification(df)
if exclus: st.info("Groupes AITrust masqués sous 30 répondants valides : " + ", ".join(exclus))
if heat.empty: st.info("Pas assez de réponses valides pour afficher le croisement.")
else: st.altair_chart(alt.Chart(heat).mark_rect().encode(x=alt.X("verification:N", sort=axe_3.VERIFICATIONS, axis=alt.Axis(labelAngle=-35), title=None), y=alt.Y("confiance:N", sort=axe_3.CONFIANT, title=None), color=alt.Color("part:Q", scale=alt.Scale(domain=[0, 1], scheme="blues")), tooltip=["confiance", "verification", "n", "denominateur", alt.Tooltip("part:Q", format=".1%")] ).properties(height=260, title="Pratiques selon la condition de confiance"), width="stretch")
st.caption("Chaque cellule utilise comme dénominateur les répondants du groupe AITrust ayant répondu aux deux questions. Association descriptive, sans causalité.")

st.subheader("4 · Importance de l'attribution des sources")
if afficher_population(population_label(df, "importance_sources", filtres)):
    couleurs = dict(zip(axe_3.SOURCES, ["#2F6B55", "#55A8C8", "#75B7A1", "#E0A458", "#929AA3"]))
    st.altair_chart(fig_distribution(axe_3.repartition_sources(df), "modalite", "Importance de l'attribution des sources", f"{filtres.zone} · 2026", "Stack Overflow Developer Survey 2026", couleurs), width="stretch")

st.subheader("Synthèse pour l'ESN")
st.markdown("**Ce que nous savons.** La confiance déclarée est souvent conditionnée à la vérification et les répondants déclarent des contrôles variés.\n\n**Ce que nous ne savons pas.** L'enquête ne mesure ni la fiabilité réelle des modèles ni la qualité effective du code.\n\n**Recommandation.** Piloter un déploiement à risque gradué avec exécution locale, tests, revue du contexte, documentation officielle et traçabilité des sources. Mesurer séparément défauts détectés, temps de vérification et qualité du code : ces mesures ne proviennent pas de l'enquête.")
