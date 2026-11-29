# Harmonisation 2025 → 2026

Aucune comparaison 2025 n'est affichée sans une règle écrite ici. Les correspondances de colonnes
sont dans `src/config.py` (`COLONNES_PAR_ANNEE`), celles des modalités dans les fichiers ci-dessous.

## Ce qui est comparé

| Thème | 2025 | 2026 | Règle | Limite |
| --- | --- | --- | --- | --- |
| Fréquence d'usage de l'IA | `AISelect` (choix unique : daily, weekly, monthly or infrequently, no) | Plus forte fréquence parmi `AIFreq_1` à `AIFreq_4` | Les deux sont ramenés à Daily / Weekly / Monthly or Infrequent / Does not use AI (`src/chargement.py`) | 2026 demande la fréquence par type d'outil : un usage quotidien d'un seul outil compte comme quotidien |
| Fournisseurs de modèles | `AIModelsHaveWorkedWith` (modèles précis) | `LLMHaveWorkedWith` (fournisseurs) | Modèles 2025 regroupés par fournisseur (`data/harmonisation_modeles.csv`) ; un répondant qui a coché deux modèles du même fournisseur compte une fois | 2025 : « pour le développement » ; 2026 : « pour le travail ». Anthropic 2025 ne listait que Claude Sonnet. À lire comme un ordre de grandeur |

## Ce qui n'est pas comparé

| Thème | Pourquoi |
| --- | --- |
| Confiance (`AIAcc` 2025 / `AITrust` 2026) | Questions différentes : précision des résultats contre conditions de confiance |
| Opinion (`AISent` / `AISentiment`) | Échelles différentes |
| Agents de code (`AIAgentExternal` 2025 / `AICodeAgent…` 2026) | En 2025, posée aux seuls utilisateurs d'agents, sans colonne « voulu » |
| Microsoft (modèles) | 2025 ne listait que Phi-4 ; 2026 regroupe tout Microsoft |
| Rôle (`DevType` / `Role`) | Libellés différents : le filtre de rôle n'est pas appliqué aux comparaisons |

## Règles générales

- Même définition de population les deux années (même zone, mêmes tranches d'expérience).
- 2025 compte 53 921 répondants, 2026 en compte 30 903 : la composition a pu changer.
- Un écart très fort signale d'abord une question reformulée : le vérifier avant de l'interpréter.
