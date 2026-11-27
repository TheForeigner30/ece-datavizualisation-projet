"""Page Méthode (M4) : population, biais, seuils et harmonisation 2025."""

import streamlit as st

import donnees
from filtres import barre_filtres
from src.config import FICHIER_HARMONISATION, N_AVERTISSEMENT, N_MASQUE

st.set_page_config(page_title="Méthode", layout="wide")
barre_filtres(donnees.roles_possibles())

st.title("Méthode")
st.markdown(f"""
**Qui ?** Des développeurs volontaires qui ont répondu à l'enquête en ligne de Stack Overflow
(collecte de sept semaines à l'été 2026, annoncée « pour développeurs humains uniquement »).
Toute part affichée est celle de ces répondants, jamais celle « des développeurs français ».

**Combien ?** Sous chaque figure, n = nombre de répondants ayant répondu à la question après filtres.
Sous {N_MASQUE} répondants la figure est masquée ; sous {N_AVERTISSEMENT}, un avertissement s'affiche.

**Questions à choix multiples :** les parts ne somment pas à 100 % ; le dénominateur est le nombre
de répondants à la question.

**Biais connus :** surreprésentation des utilisateurs de Stack Overflow, des anglophones et des profils
techniques ; enquête longue, donc beaucoup moins de réponses aux questions de fin (dont l'IA).

**Comparaison 2025 :** seulement pour les questions présentes les deux années avec des modalités
alignables, selon la table d'harmonisation ci-dessous. Sinon, on ne compare pas.
""")

st.subheader("Table d'harmonisation 2025 → 2026")
if FICHIER_HARMONISATION.exists():
    import pandas as pd
    st.dataframe(pd.read_csv(FICHIER_HARMONISATION), use_container_width=True)
