# Décisions du dashboard collectif

## KPI et dénominateurs

- **Population filtrée** : nombre de lignes répondantes restant après zone, rôles et tranches de WorkExp. Pour Monde, les lignes sans pays restent incluses.
- **Usage quotidien** : modalités `Daily` de `AIFreq_1` divisé par les réponses non manquantes à `AIFreq_1`. Cette ligne de matrice porte sur les assistants de code au travail, pas tout usage IA.
- **Confiance sous condition de vérification** : modalité exacte `I trust it when I can easily verify the output` de `AITrust`, divisée par les réponses non manquantes de `AITrust`. Cela ne signifie pas confiance globale.
- **Importance des sources** : réponses `Important` ou `Very important` de `KnowledgeSourceAI`, divisées par les réponses non manquantes de cette question.
- Chaque KPI de part affiche son dénominateur valide propre. La modalité `Not sure / I do not use AI tools` reste parmi les réponses valides au calcul et à la distribution de confiance.

## Population par défaut et filtres

La valeur par défaut est France, 2026, tous les rôles et toutes les expériences. La France contient 794 réponses et au moins 379, 487 et 534 réponses valides aux trois questions des KPI. La sélection de zone est explicite (France, Europe de l'Ouest selon la liste de pays du projet, Monde). Rôle suit les modalités simples de `Role`. L'expérience utilise les années professionnelles numériques `WorkExp`, regroupées en quatre tranches. Le bouton de réinitialisation revient à France et efface les autres filtres.

`st.session_state` conserve les filtres sous des clés applicatives (`zone`, `annee`, `roles`, `experience`) lorsque Streamlit retire les clés de widgets au changement de page ; les callbacks synchronisent les sélections. Le chargement et les calculs courants utilisent `st.cache_data` dans `app/donnees.py`.

## Seuil et visualisations

Le seuil de 30 réponses valides est un garde-fou opérationnel de conception. Il ne garantit ni précision statistique ni représentativité. En dessous, pourcentage ou distribution sont masqués avec un message explicite. Les distributions sont des barres horizontales en part des réponses valides, avec axe de 0 à 100 %, effectifs dans l'infobulle, dénominateur dans le sous-titre, et palette stable pour les modalités de confiance.

Le tableau de bord garde une distribution centrale de `AITrust`, puis au plus deux distributions complémentaires de `AIFreq_1` et `KnowledgeSourceAI`. Il n'ajuste aucune relation causale entre confiance et fréquence.

## Interprétation et limites

Les données sont les réponses volontaires à l'enquête Stack Overflow 2026. Elles ne représentent pas automatiquement une ESN, les développeurs français ou la population mondiale. Elles ne mesurent pas les coûts, le ROI ou les gains de productivité réalisés. L'hypothèse selon laquelle un déploiement devrait s'accompagner de mécanismes de vérification est présentée comme une recommandation à tester, pas comme une causalité établie. Les calculs détaillés et correspondances de colonnes sont dans `docs/audit_2026.md`.
