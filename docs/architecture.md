# Architecture technique

**Règle centrale :** l'analyse vit dans `src/` et n'importe jamais Streamlit ; `app/` ne fait
qu'appeler ces fonctions et afficher. Pour toute figure, on peut répondre à « où est-elle calculée ? »
en suivant l'import de la page vers `src/analyse/axe_n.py`.

## Flux de données

```text
data/raw/<année>/survey_results_public.csv     (ou data/demo/ si absent)
        │  src/chargement.py   charger_enquete : lecture, noms logiques, expérience en années
        ▼
DataFrame complet de l'année            ── mis en cache : app/donnees.py · enquete()
        │  src/population.py   appliquer_filtres : zone, rôles, tranches d'expérience
        ▼
Population filtrée                      ── mis en cache : app/donnees.py · population()
        │  src/analyse/axe_n.py   une fonction par vue (parts, croisements)
        ▼
Tableau de résultats (modalite, n, part)  ── mis en cache : app/donnees.py · calcul_courant()
        │  app/affichage.py   figure Plotly + population sous la figure
        ▼
Page Streamlit (app/Accueil.py, app/pages/)
```

## Fichiers

| Fichier | Contenu |
| --- | --- |
| `src/config.py` | Noms de colonnes (seul endroit à corriger), zones, tranches d'expérience, seuils de n |
| `src/chargement.py` | Lecture du CSV, choix multiples (`A;B;C` → liste), conversion de l'expérience |
| `src/population.py` | `Filtres`, `appliquer_filtres`, `population_label` (qui, quelle année, combien) |
| `src/analyse/commun.py` | `repartition`, `parts_choix_multiples`, `part_par_groupe`, `comparer_zones` |
| `src/analyse/axe_1.py` … `axe_4.py` | Une fonction par vue de l'axe |
| `app/donnees.py` | Cache `@st.cache_data` |
| `app/filtres.py` | Barre de filtres commune, valeurs dans `st.session_state` |
| `app/affichage.py` | Figures communes, couleurs France / Monde, affichage de la population |
| `app/Accueil.py` | Tableau de bord principal : message, 3 indicateurs, figure principale, 4 cartes |
| `app/pages/` | `1_Adoption.py`, `2_Outils.py`, `3_Confiance.py`, `4_Couts.py`, `5_Methode.py` |

## Cache et données de session

| Élément | Où | Pourquoi |
| --- | --- | --- |
| Enquête chargée | `@st.cache_data` · `donnees.enquete` | Lecture lente : une fois par session serveur |
| Population filtrée | `@st.cache_data` · `donnees.population` | Recalculée seulement si les filtres changent |
| Résultats d'un axe | `@st.cache_data` · `donnees.calcul_courant` | Idem, par fonction d'analyse |
| Zone, année, rôles, expérience | `st.session_state` via `app/filtres.py` | Partagés par toutes les pages |
| Filtres propres à un axe | `st.session_state`, clés `axe1_…` à `axe4_…` (`cle_axe`) | Pas de collision entre membres |

Les clés de widget Streamlit sont effacées au changement de page : `filtres.py` garde chaque valeur
dans une clé à lui (`zone`) et la recopie dans la clé du widget (`_w_zone`) à chaque affichage.

## Population affichée

Sous chaque figure, `population_label` donne : répondants volontaires à l'enquête Stack Overflow,
zone et filtres, année, n = répondants **ayant répondu à la question** après filtres.
Sous 30, la figure est masquée ; sous 100, un avertissement s'affiche (`src/config.py`).

## Ajouter une vue à son axe

1. Écrire la fonction dans `src/analyse/axe_n.py` (entrée : DataFrame filtré ; sortie : tableau).
2. L'appeler dans `app/pages/n_….py` via `donnees.calcul_courant(fonction, filtres)`.
3. Afficher la population avec `afficher_population(population_label(df, colonne, filtres))`.
4. Ajouter un test dans `tests/` si la fonction fait un calcul non trivial.
