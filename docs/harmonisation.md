# Harmonisation 2025 → 2026

Aucune comparaison 2025 n'est affichée sans une ligne validée dans `data/harmonisation.csv`.

| Colonne | Contenu |
| --- | --- |
| `question_2025`, `question_2026` | Nom de la colonne chaque année |
| `modalites_2025`, `modalites_2026` | Libellés de réponse, séparés par `;` |
| `regle` | `identique`, `regroupement` (préciser lequel) ou `non comparable` |
| `commentaire` | Ce qui a changé dans la formulation, et pourquoi on compare ou non |

Règles :

- On compare seulement les questions présentes les deux années avec des modalités alignables.
- On compare sur une population définie de la même façon (même zone, même définition de développeur).
- Un écart très fort (par exemple une part qui triple) signale d'abord une question reformulée : à vérifier.
- 2025 compte environ 49 000 répondants, 2026 environ 31 000 : la composition a pu changer.

Responsable : M1 (avec chaque membre pour les questions de son axe).
