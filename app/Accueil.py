"""Tableau de bord collectif – AI Deployment Insights 2026."""

import streamlit as st

import donnees
from affichage import COULEURS_TRUST, afficher_population, cartes_kpi, fig_distribution
from filtres import barre_filtres
from src.analyse.dashboard import distributions_dashboard, indicateurs_dashboard
from src.config import N_MASQUE
from src.population import population_label

st.set_page_config(page_title="AI Deployment Insights 2026", layout="wide")

st.title("AI Deployment Insights 2026")
st.markdown(
    "Aide à la décision pour une ESN française qui étudie l'équipement de ses développeurs "
    "en assistants d'intelligence artificielle."
)
st.markdown("**Problématique business :** comment déployer des assistants utiles tout en organisant la vérification de leurs réponses ?")

filtres = barre_filtres(donnees.roles_possibles())
df_complet, demo = donnees.enquete(filtres.annee)
if demo:
    st.error("Le dashboard collectif exige les réponses réelles 2026. Téléchargez-les avec `uv run python scripts/telecharger.py --annee 2026`.")
    st.stop()
df = donnees.population_courante(filtres)

st.subheader("Population sélectionnée")
st.caption(
    f"Stack Overflow Developer Survey {filtres.annee} · {filtres.zone} · "
    f"{len(df):,} répondants après filtres (sur {len(df_complet):,} dans l'année sélectionnée).".replace(",", " ")
)
if len(df) < N_MASQUE:
    st.warning(f"La population filtrée compte moins de {N_MASQUE} répondants. Les indicateurs concernés sont masqués.")
if len(df_complet) and df["pays"].notna().sum() < len(df):
    inconnus = len(df) - int(df["pays"].notna().sum())
    st.caption(f"{inconnus:,} répondants de cette sélection n'ont pas indiqué leur pays.".replace(",", " "))

indicateurs = indicateurs_dashboard(df)


def valeur_kpi(cle: str) -> tuple[str, str]:
    part, n, ok = indicateurs[cle]
    if not ok:
        return "Masqué", f"n = {n:,} · seuil : {N_MASQUE}".replace(",", " ")
    return f"{part:.1%}", f"n = {n:,}".replace(",", " ")


pct_usage, n_usage = valeur_kpi("quotidien")
pct_confiance, n_confiance = valeur_kpi("confiance_verifiable")
pct_sources, n_sources = valeur_kpi("sources_importantes")
cartes_kpi([
    ("Répondants dans la population sélectionnée", f"{len(df):,}".replace(",", " "), f"Année {filtres.annee} · {filtres.zone}"),
    ("Assistants de code utilisés quotidiennement", pct_usage, f"Parmi les réponses AIFreq_1 valides · {n_usage}"),
    ("Confiance si résultat facilement vérifiable", pct_confiance, f"Parmi les réponses AITrust valides · {n_confiance}"),
    ("Sources jugées importantes ou très importantes", pct_sources, f"Parmi les réponses KnowledgeSourceAI valides · {n_sources}"),
])

st.subheader("Ce que les répondants déclarent sur la confiance")
st.caption(
    "Constat descriptif, sans lien causal avec la fréquence d'utilisation. Les modalités de confiance "
    "restent distinctes ; « Not sure / I do not use AI tools » est conservée dans le dénominateur."
)
distributions = distributions_dashboard(df)
pop_confiance = population_label(df, "confiance_ia", filtres)
if afficher_population(pop_confiance):
    st.altair_chart(
        fig_distribution(distributions["confiance"], "modalite", "Confiance dans les réponses d'IA",
                         filtres.zone, f"Stack Overflow Developer Survey {filtres.annee}", COULEURS_TRUST),
        width="stretch", alt="Distribution des réponses valides sur la confiance dans les réponses IA",
    )
else:
    st.warning("Distribution de confiance masquée : moins de 30 réponses valides dans cette population.")

st.subheader("Repères complémentaires")
col_usage, col_sources = st.columns(2)
with col_usage:
    pop_usage = population_label(df, "usage_ia", filtres)
    if afficher_population(pop_usage):
        st.altair_chart(
            fig_distribution(distributions["frequence"], "modalite", "Fréquence des assistants de code au travail",
                             filtres.zone, f"Stack Overflow Developer Survey {filtres.annee}"),
            width="stretch", alt="Répartition des fréquences d'usage des assistants de code",
        )
    else:
        st.warning("Fréquence masquée : moins de 30 réponses AIFreq_1 valides.")
with col_sources:
    pop_sources = population_label(df, "importance_sources", filtres)
    if afficher_population(pop_sources):
        st.altair_chart(
            fig_distribution(distributions["sources"], "modalite", "Importance de l'attribution des sources",
                             filtres.zone, f"Stack Overflow Developer Survey {filtres.annee}"),
            width="stretch", alt="Importance déclarée de l'attribution des sources dans les réponses IA",
        )
    else:
        st.warning("Importance des sources masquée : moins de 30 réponses valides.")

st.subheader("Synthèse pour l'ESN")
observations = []
for cle, sujet in [
    ("quotidien", "des réponses valides à AIFreq_1 indiquent un usage quotidien des assistants de code"),
    ("confiance_verifiable", "des réponses valides à AITrust expriment la confiance si le résultat est facilement vérifiable"),
    ("sources_importantes", "des réponses valides à KnowledgeSourceAI jugent l'attribution des sources importante ou très importante"),
]:
    part, n, affiche = indicateurs[cle]
    if affiche:
        observations.append(f"{part:.1%} (n = {n:,}) {sujet}".replace(",", " "))
constat = "; ".join(observations) if observations else "les effectifs valides sont insuffisants pour présenter les taux de la sélection."
st.markdown(
    f"- **Constat :** dans la sélection affichée, {constat} Les questions ont des dénominateurs distincts.\n"
    "- **Implication possible :** prévoir des moyens de vérification dans les parcours et l'accompagnement des équipes mérite d'être étudié.\n"
    "- **Ce que les données ne démontrent pas :** elles n'établissent ni causalité entre vérification et confiance, ni ROI, gains de productivité ou économies ; l'échantillon volontaire ne représente pas tous les développeurs.\n"
    "- **Recommandation à tester :** piloter des pratiques de vérification adaptées aux tâches, puis mesurer localement leur adoption, leur qualité et leur coût."
)

st.subheader("Axes d'analyse")
questions = [
    ("1 · Adoption et usages", "Quelles équipes et tâches équiper ?", "pages/1_Adoption.py"),
    ("2 · Outils et modèles", "Quelles solutions présélectionner ?", "pages/2_Outils.py"),
    ("3 · Confiance et vérification", "Quels mécanismes de contrôle mettre en place ?", "pages/3_Confiance.py"),
    ("4 · Coûts, gouvernance et freins", "Comment encadrer le déploiement ?", "pages/4_Couts.py"),
]
colonnes = st.columns(4, border=True)
for colonne, (titre, question, page) in zip(colonnes, questions):
    with colonne:
        st.markdown(f"**{titre}**")
        st.caption(question)
        st.page_link(page, label="Ouvrir cet axe", width="stretch")

st.divider()
st.caption(
    "Source : enquête volontaire Stack Overflow Developer Survey 2026. Les indicateurs sont descriptifs "
    "et soumis aux réponses valides propres à chaque question. Le seuil de 30 est un garde-fou de conception, "
    "pas une garantie de représentativité."
)
st.page_link("pages/5_Methode.py", label="Consulter la méthode", icon=":material/straighten:")
