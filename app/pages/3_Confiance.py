"""Axe 3 – confiance, vérification et traçabilité."""
import altair as alt
import pandas as pd
import streamlit as st

import donnees
from affichage import afficher_population, bandeau_demo, cartes_kpi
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

def format_pct(value, n):
    return "Masqué" if n < 30 or pd.isna(value) else f"{value:.1%}"

trust, nt = axe_3.part_confiance_conditionnelle_kpi(df)
sources, ns = axe_3.part_sources_importantes_kpi(df)
verif = axe_3.pratiques_verification(df)
nv = int(df["verification_ia"].notna().sum())
def valeur_action(action):
    row = verif.loc[verif.modalite == action, "part"]
    return float(row.iloc[0]) if not row.empty else float("nan")
cartes_kpi([
    ("Confiance si vérifiable", format_pct(trust, nt), f"n = {nt:,}".replace(",", " ")),
    ("Exécution locale", format_pct(valeur_action("Run it locally"), nv), f"n = {nv:,}".replace(",", " ")),
    ("Sources importantes", format_pct(sources, ns), f"n = {ns:,}".replace(",", " ")),
    ("Utilisées telles quelles", format_pct(valeur_action("Use as-is"), nv), f"n = {nv:,}".replace(",", " ")),
])

st.subheader("1 · Les conditions de confiance diffèrent selon les profils")
seg = st.selectbox("Dimension de segmentation", ["Expérience", "Fréquence d'utilisation", "Rôle"], key=cle_axe(3, "segmentation"))
if seg == "Expérience":
    from src.config import TRANCHES_EXPERIENCE
    labels = pd.Series(index=df.index, dtype="object")
    for label, bas, haut in TRANCHES_EXPERIENCE:
        labels[(df.experience_annees >= bas) & (df.experience_annees < haut)] = label
    work, groupe = df.assign(segment=labels), "segment"
elif seg == "Fréquence d'utilisation":
    work, groupe = df.rename(columns={"usage_ia": "segment"}), "segment"
else:
    work, groupe = df.rename(columns={"role": "segment"}), "segment"
dist, exclus = axe_3.confiance_par_groupe(work, groupe)
if exclus:
    st.info("Groupes masqués sous 30 répondants valides : " + ", ".join(exclus), icon=":material/visibility_off:")
if dist.empty:
    st.info("Aucun groupe ne dépasse 30 répondants valides.")
else:
    dist["libelle"] = dist["modalite"].map(axe_3.TRADUCTIONS_CONFIANCE)
    dist["groupe_n"] = dist.groupby("groupe")["n"].transform("sum")
    freq_labels = {"Daily": "Quotidienne", "Weekly": "Hebdomadaire", "Monthly or Infrequent": "Mensuelle ou occasionnelle"}
    dist["groupe_libelle"] = dist["groupe"].map(freq_labels).fillna(dist["groupe"]) + " (n = " + dist["groupe_n"].astype(str) + ")"
    base = alt.Chart(dist)
    bars = base.mark_bar(size=42).encode(
        x=alt.X("sum(part):Q", stack="normalize", title="Part des réponses valides", axis=alt.Axis(format=".0%", values=[0, .2, .4, .6, .8, 1])),
        y=alt.Y("groupe_libelle:N", title=None, sort=alt.SortField("groupe", order="ascending"), scale=alt.Scale(paddingInner=0.18, paddingOuter=0.12)),
        color=alt.Color("libelle:N", title="Condition de confiance", scale=alt.Scale(domain=list(axe_3.TRADUCTIONS_CONFIANCE.values()), range=["#2563EB", "#55A8C8", "#75B7A1", "#2F6B55", "#E07A5F", "#929AA3"])),
        tooltip=["groupe", "libelle", alt.Tooltip("n:Q", title="Répondants"), alt.Tooltip("part:Q", format=".1%"), alt.Tooltip("groupe_n:Q", title="n groupe")],
    )
    st.altair_chart(bars.properties(height=max(280, 72 * dist.groupe.nunique()), title="AITrust par groupe · parts sur les réponses valides").configure_axis(labelLimit=0, labelLineHeight=16, labelOverlap=False).configure_legend(orient="bottom", columns=2, labelLimit=0), width="stretch")
st.caption("Les modalités originales restent disponibles dans les données ; les libellés français facilitent la lecture. Source : Stack Overflow Developer Survey 2026.")
st.info("**Décision ESN :** dimensionner l'accompagnement et les contrôles selon les profils observés, sans supposer qu'une tranche d'expérience détermine la confiance.", icon=":material/insights:")

st.subheader("2 · La vérification commence surtout par l'exécution locale")
if afficher_population(population_label(df, "verification_ia", filtres)) and not verif.empty:
    verif["libelle"] = verif["modalite"].map(axe_3.TRADUCTIONS_VERIFICATION)
    verif = verif.sort_values("part", ascending=True)
    verif["etiquette"] = verif["n"].astype(int).astype(str) + "/" + str(nv) + " · " + verif["part"].map(lambda x: f"{x:.1%}")
    chart = alt.Chart(verif).mark_bar().encode(
        x=alt.X("part:Q", title="Part des répondants valides", scale=alt.Scale(domain=[0, 1]), axis=alt.Axis(format=".0%", values=[0, .2, .4, .6, .8, 1], grid=False)),
        y=alt.Y("libelle:N", title=None, sort=alt.SortField("part", order="descending"), axis=alt.Axis(labelLimit=0, labelLineHeight=16, labelOverlap=False)),
        color=alt.condition(alt.datum.modalite == "Use as-is", alt.value("#E07A5F"), alt.value("#2563EB")),
        tooltip=["modalite", alt.Tooltip("n:Q", title="Numérateur"), alt.Tooltip("denominateur:Q", title="Dénominateur"), alt.Tooltip("part:Q", format=".1%")],
    )
    labels = chart.mark_text(align="left", dx=5).encode(text="etiquette:N", color=alt.value("#253047"))
    st.altair_chart((chart + labels).properties(height=max(320, 48 * len(verif)), title="Actions déclarées avant l'utilisation d'une réponse IA").configure_axis(labelLimit=0, labelLineHeight=16), width="stretch")
st.caption("Dénominateur : répondants distincts à AIWorkNext. Les choix sont multiples, donc les parts ne somment pas à 100 %. « Utiliser telle quelle » ne signifie pas nécessairement absence de contrôle.")
st.info("**Décision ESN :** intégrer l'exécution locale et la revue du contexte dans les procédures de mise en production.", icon=":material/terminal:")

st.subheader("3 · Les profils qui exigent la vérifiabilité déclarent davantage certains contrôles")
heat, exclus = axe_3.confiance_verification(df)
if exclus:
    st.info("Groupes AITrust masqués sous 30 réponses valides aux deux questions : " + ", ".join(exclus))
if heat.empty:
    st.info("Pas assez de réponses valides pour afficher le croisement.")
else:
    heat["ligne"] = heat["confiance"].map(axe_3.TRADUCTIONS_CONFIANCE) + " (n = " + heat["denominateur"].astype(str) + ")"
    heat["colonne"] = heat["verification"].map(axe_3.TRADUCTIONS_VERIFICATION)
    base = alt.Chart(heat)
    rect = base.mark_rect().encode(x=alt.X("colonne:N", sort=list(axe_3.TRADUCTIONS_VERIFICATION.values()), title=None, axis=alt.Axis(labelAngle=0, labelLimit=0, labelLineHeight=15, labelOverlap=False)), y=alt.Y("ligne:N", sort=list(axe_3.TRADUCTIONS_CONFIANCE.values()), title=None, axis=alt.Axis(labelLimit=0, labelLineHeight=16, labelOverlap=False)), color=alt.Color("part:Q", title="Part", scale=alt.Scale(domain=[0, 1], range=["#F2F6FF", "#174A8B"]), legend=alt.Legend(format=".0%", values=[0, .2, .4, .6, .8, 1])), tooltip=["confiance", "verification", alt.Tooltip("n:Q", title="Numérateur"), alt.Tooltip("denominateur:Q", title="Dénominateur"), alt.Tooltip("part:Q", format=".1%")])
    text = base.mark_text(fontSize=12).encode(x="colonne:N", y="ligne:N", text=alt.Text("part:Q", format=".1%"), color=alt.condition("datum.part > 0.5", alt.value("white"), alt.value("#253047")))
    st.altair_chart((rect + text).properties(height=max(420, 64 * heat.ligne.nunique()), title="Part de chaque pratique par condition de confiance").configure_axis(labelOverlap=False), width="stretch")
st.caption("Chaque cellule utilise comme dénominateur les répondants du groupe AITrust ayant répondu aux deux questions. Association descriptive, sans causalité.")

comparaison, exclus_comparaison = axe_3.comparaison_confiance_verification(df)
if not comparaison.empty:
    comparaison["libelle"] = comparaison["action"].map(axe_3.TRADUCTIONS_VERIFICATION)
    comparaison["etiquette"] = comparaison["ecart_points"].map(lambda x: f"{x:+.1f} pts")
    comp = alt.Chart(comparaison).mark_bar().encode(x=alt.X("part:Q", title="Part des répondants du groupe", stack=None, scale=alt.Scale(domain=[0, 1]), axis=alt.Axis(format=".0%", values=[0, .2, .4, .6, .8, 1], grid=False)), y=alt.Y("libelle:N", title=None, axis=alt.Axis(labelLimit=0, labelOverlap=False)), yOffset=alt.YOffset("groupe:N", sort=["Confiance si vérifiable", "Autres profils"]), color=alt.Color("groupe:N", title=None, scale=alt.Scale(domain=["Confiance si vérifiable", "Autres profils"], range=["#2563EB", "#B7C2D0"])), tooltip=["groupe", "action", alt.Tooltip("n:Q", title="Numérateur"), alt.Tooltip("denominateur:Q", title="Dénominateur"), alt.Tooltip("part:Q", format=".1%"), alt.Tooltip("ecart_points:Q", format="+.1f")])
    comp_text = alt.Chart(comparaison).mark_text(align="left", dx=4).encode(x=alt.X("part:Q", stack=None), y=alt.Y("libelle:N"), yOffset=alt.YOffset("groupe:N", sort=["Confiance si vérifiable", "Autres profils"]), text=alt.Text("part:Q", format=".1%"), color=alt.value("#253047"))
    st.altair_chart((comp + comp_text).properties(height=260, title="Comparaison ciblée · barres groupées, écart calculé avant arrondi").configure_legend(orient="bottom", columns=2), width="stretch")
    max_row = comparaison.loc[comparaison["ecart_points"].abs().idxmax()]
    st.markdown(f"**Constat sélectionné :** l'écart le plus marqué concerne « {axe_3.TRADUCTIONS_VERIFICATION[max_row.action]} » ({max_row.ecart_points:+.1f} points). Ce motif éclaire la conception des contrôles, sans établir de causalité.")
if exclus_comparaison:
    st.info("Comparaison masquée sous 30 répondants valides : " + ", ".join(exclus_comparaison))

st.subheader("4 · L'attribution des sources soutient la traçabilité")
if afficher_population(population_label(df, "importance_sources", filtres)):
    sources_df = axe_3.repartition_sources(df)
    sources_df["libelle"] = sources_df["modalite"].map(axe_3.TRADUCTIONS_SOURCES)
    sources_df["etiquette"] = sources_df["part"].map(lambda x: f"{x:.1%}")
    couleurs = {"Très important": "#2F6B55", "Important": "#55A8C8", "Assez important": "#75B7A1", "Peu important": "#E0A458", "Le moins important": "#929AA3"}
    sources_df["ordre"] = sources_df["modalite"].map({m: i for i, m in enumerate(axe_3.SOURCES)})
    base = alt.Chart(sources_df)
    source_bars = base.mark_bar().encode(x=alt.X("part:Q", title="Part des réponses valides", scale=alt.Scale(domain=[0, 1]), axis=alt.Axis(format=".0%", values=[0, .2, .4, .6, .8, 1], grid=False)), y=alt.Y("libelle:N", sort=alt.SortField("ordre"), title=None, axis=alt.Axis(labelLimit=0, labelOverlap=False)), color=alt.Color("libelle:N", scale=alt.Scale(domain=list(couleurs), range=list(couleurs.values())), legend=None), tooltip=["modalite", alt.Tooltip("n:Q", title="Répondants"), alt.Tooltip("part:Q", format=".1%")])
    source_labels = source_bars.mark_text(align="left", dx=5).encode(text="etiquette:N", color=alt.value("#253047"))
    st.altair_chart((source_bars + source_labels).properties(height=max(240, 48 * len(sources_df)), title=f"Importance de l'attribution des sources · {filtres.zone} · 2026").configure_axis(labelLimit=0, labelOverlap=False), width="stretch")
    st.caption("La part cumulée « Important » + « Très important » est affichée dans le KPI ; elle peut faciliter la vérification, sans garantir l'exactitude des réponses IA.")
st.info("**Décision ESN :** conserver les références et la documentation associées aux réponses dans les workflows à risque.", icon=":material/source:")

st.subheader("Synthèse pour l'ESN")
if not comparaison.empty:
    cible = comparaison[comparaison.groupe == "Confiance si vérifiable"]
    autres = comparaison[comparaison.groupe == "Autres profils"]
    meilleur = comparaison.loc[comparaison.ecart_points.abs().idxmax()]
    savoir = f"Dans la sélection actuelle, le groupe « confiance si vérifiable » compte {int(cible.denominateur.iloc[0])} répondants contre {int(autres.denominateur.iloc[0])}. L'écart le plus marqué concerne {axe_3.TRADUCTIONS_VERIFICATION[meilleur.action]} ({meilleur.ecart_points:+.1f} points)."
else:
    savoir = "La sélection actuelle ne contient pas deux groupes de 30 répondants valides pour comparer les pratiques."
st.markdown(f"**Ce que nous savons.** {savoir} La confiance, les contrôles et l'importance des sources sont des réponses déclarées, avec leurs dénominateurs propres.\n\n**Ce que nous ne savons pas.** L'enquête volontaire et transversale ne mesure pas la qualité réelle du code, le ROI ou une relation causale.\n\n**Ce que nous recommandons.** Déployer progressivement selon le risque, avec exécution locale, tests, revue du contexte, sécurité, documentation des sources et validation humaine.\n\n**Comment vérifier.** Proposer un pilote interne mesurant le temps de vérification, les défauts détectés et la qualité du code ; ces indicateurs seront des mesures futures de l'ESN, pas des résultats Stack Overflow.")
