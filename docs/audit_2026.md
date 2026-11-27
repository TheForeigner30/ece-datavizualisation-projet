# Audit des données Stack Overflow 2026

Audit réalisé le 27 novembre 2026 sur les **CSV réels**. Les données de démonstration n'entrent dans aucun chiffre ci-dessous.

## Provenance et intégrité

- Archive officielle : [StackExchange/Survey, `packages/archive/2026`](https://github.com/StackExchange/Survey/tree/main/packages/archive/2026) et son [README](https://github.com/StackExchange/Survey/blob/main/packages/archive/2026/README.md).
- Fichiers locaux non versionnés : `data/raw/2026/survey_results_public.csv` (122 407 316 octets ; SHA-256 `ad520b4d5d71f240141e63f0d6f81a3b1898cbdc69efe9ea985496533b15fc2c`) et `survey_results_schema.csv` (93 937 octets ; SHA-256 `0892967cacdac5cdd1a7668de6f5edd8947bcc0ab204b7ec3e2d81084eb00b63`).
- Les URL `raw.githubusercontent.com` renvoient des pointeurs Git LFS de 134 et 130 octets, pas les CSV. Le téléchargement utilise `media.githubusercontent.com` et vérifie taille et SHA-256. L'ancienne URL ZIP du script renvoie HTTP 404.
- Lecture `pandas.read_csv(..., low_memory=False)` réussie : **30 903 lignes × 212 colonnes** pour les réponses et **212 lignes × 10 colonnes** pour le schéma. `ResponseId` est l'identifiant public. `Country` est renseigné pour 21 370 réponses.

## Effectifs géographiques

« Europe de l'Ouest » est **la liste de neuf pays définie par le projet** dans `src/config.py`, pas une région officielle de l'enquête. « Monde » inclut les 9 533 réponses sans pays.

| Population | Réponses totales | Role valide | WorkExp valide | AIFreq_1 valide | AITrust valide | AIWorkNext valide | KnowledgeSourceAI valide |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| France | 794 | 792 | 755 | 379 | 487 | 447 | 534 |
| Europe de l'Ouest | 5 668 | 5 633 | 5 407 | 2 961 | 3 808 | 3 503 | 3 933 |
| Monde | 30 903 | 25 767 | 24 607 | 11 431 | 14 304 | 13 162 | 13 945 |

Autres effectifs valides Monde : `AISelect` 17 464 ; `AICodeAgentHaveWorkedWith` 11 739 ; `AICodeAgentWantToUseNext6Months` 7 648 ; `AIWorkCurrentlyUse` 11 210 ; `LLMHaveWorkedWith` 11 637 ; `AIAvoid` 13 857. France : 648, 418, 382, 419 et 551 respectivement pour `AISelect`, `AICodeAgentHaveWorkedWith`, `AIWorkCurrentlyUse`, `LLMHaveWorkedWith` et `AIAvoid`.

## Correspondances validées

Les types viennent du texte des questions, des colonnes sources du schéma et des séparateurs observés dans le CSV. Le code `MC` du schéma ne signifie pas toujours choix unique : plusieurs colonnes `MC` sont des sélections multiples concaténées par `;`.

| Concept / nom logique | Colonne 2026 | Type et portée |
| --- | --- | --- |
| Identifiant / `id` | `ResponseId` | entier dérivé |
| Pays / `pays` | `Country` | choix unique |
| Rôle / `role` | `Role` | choix unique ; `RoleFunctions` est une autre question, multiple |
| Expérience professionnelle / `experience` | `WorkExp` | années numériques ; `YearsCode` mesure le codage total, études incluses |
| Types d'outils IA / `types_ia` | `AISelect` | choix multiples ; **pas une fréquence** |
| Fréquence / `usage_ia` | `AIFreq_1` | ligne de matrice : assistants/agents de code au travail ; uniquement leurs utilisateurs |
| Opinion / `sentiment_ia` | `AISentiment` | choix unique |
| Tâches IA / `taches_ia` | `AIWorkCurrentlyUse` | sélection multiple exportée d'une matrice ; usages actuels |
| Assistants utilisés / `outils_utilises` | `AICodeAgentHaveWorkedWith` | sélection multiple exportée d'une matrice ; année écoulée |
| Assistants souhaités / `outils_voulus` | `AICodeAgentWantToUseNext6Months` | sélection multiple ; souhait pour les six prochains mois, pas forcément continuation |
| Fournisseurs de LLM / `fournisseurs_llm` | `LLMHaveWorkedWith` | sélection multiple de **fournisseurs**, pas de modèles précis |
| Confiance / `confiance_ia` | `AITrust` | **choix unique** |
| Actions de vérification / `verification_ia` | `AIWorkNext` | choix multiples ; actions habituelles avant utilisation |
| Importance des sources / `importance_sources` | `KnowledgeSourceAI` | choix unique |
| Raison d'évitement / `freins_ia` | `AIAvoid` | choix unique ; indicateur limité à la raison déclarée d'évitement |

`criteres_modele` n'a **pas** de correspondance validée : `AIAdopt` concerne les facteurs d'adoption d'un outil ou modèle par l'organisation, concept distinct du choix d'un modèle précis. La vue correspondante reste masquée. `modeles_utilises` n'est pas associé à `LLMHaveWorkedWith`, car cette colonne porte sur les fournisseurs ; la vue des modèles reste masquée.

## Modalités réelles et effectifs, Monde

Chaque `n` ci-dessous est calculé sur les réponses valides **à la question**, sans filtre pays ou rôle. Pour les questions multiples, une personne peut contribuer à plusieurs modalités et les effectifs ne somment pas au dénominateur.

### Types d'outils IA — `AISelect`, choix multiples, n = 17 464

| Modalité exacte | Effectif |
| --- | ---: |
| AI coding assistants or coding agents | 11 509 |
| General-purpose AI chat tools | 10 920 |
| AI agents or automated workflows | 4 582 |
| Internal AI tools built by my company | 3 115 |
| I don’t use AI tools | 3 003 |

### Fréquence des assistants de code — `AIFreq_1`, matrice, n = 11 431

| Modalité exacte | Effectif |
| --- | ---: |
| Daily | 8 403 |
| Weekly | 2 316 |
| Monthly or Infrequent | 712 |

`AIFreq_2`, `AIFreq_3` et `AIFreq_4` concernent respectivement le chat généraliste, les agents/automatisations et les outils internes : elles ne sont pas fusionnées artificiellement en une fréquence générale. Les **73,5 % quotidiens** de `AIFreq_1` ne décrivent que les répondants à cette ligne. Le croisement `AIFreq_1` × `AITrust` comprend 11 286 personnes Monde et 374 France, moins que chacun des dénominateurs séparés.

### Confiance — `AITrust`, choix unique, n = 14 304

| Modalité exacte | Effectif |
| --- | ---: |
| I trust it when I can easily verify the output | 6 872 |
| I trust it for many tasks, but not important work decisions | 2 329 |
| I trust it for low-risk work tasks only | 2 326 |
| I do not trust it for most work tasks | 1 754 |
| I trust it for many tasks, including important work decisions | 949 |
| Not sure / I do not use AI tools | 74 |

La modalité « I trust it when I can easily verify the output » est bien présente dans le CSV. L'indicateur de confiance conditionnelle est `6 872 / 14 304 = 48,0 %` Monde. `AITrustConditions` et `AIAcc` n'existent pas en 2026. Les quatre modalités commençant par « I trust it » définissent la « forme de confiance » utilisée pour le croisement du dashboard ; elles ne sont pas une échelle commune avec 2025.

### Actions avant utilisation — `AIWorkNext`, choix multiples, n = 13 162

| Modalité exacte | Effectif |
| --- | ---: |
| Run it locally | 10 067 |
| Compare against codebase context | 8 411 |
| Inspect tests/security implications | 6 977 |
| Read official docs | 4 998 |
| Search Stack Overflow | 1 601 |
| Use as-is | 1 265 |
| Ask a coworker | 907 |
| I do not use AI tools. | 228 |

### Attribution des sources — `KnowledgeSourceAI`, choix unique, n = 13 945

| Modalité exacte | Effectif |
| --- | ---: |
| Very important | 7 269 |
| Important | 3 701 |
| Somewhat important | 1 956 |
| Not very important | 753 |
| Least important | 266 |

« Very important » + « Important » = `10 970 / 13 945 = 78,7 %` Monde.

### Raison d'évitement — `AIAvoid`, choix unique, n = 13 857

| Modalité exacte | Effectif |
| --- | ---: |
| I do not avoid using AI at work or school | 5 728 |
| Concern over losing job skills or training an AI to replace you | 2 367 |
| Moral or ethical concerns | 2 108 |
| Issues with privacy or security | 1 802 |
| Environmental concerns | 1 129 |
| Other, please specify: | 369 |
| Difficulty or lack of training | 354 |

La première modalité est exclue du classement des raisons d'évitement, mais reste dans le dénominateur des parts.

### Rôle, expérience, assistants

`Role` est unique (n = 25 767 Monde ; principaux effectifs : « Developer, full-stack » 7 042, « Developer, back-end » 3 473, « Student » 1 823, « Architect, software or solutions » 1 792). `WorkExp` est numérique (n = 24 607). `AICodeAgentHaveWorkedWith` est multiple (n = 11 739 ; Claude Code 8 030, GitHub Copilot 7 196, OpenAI Codex 3 620, Cursor 3 127). Les noms d'assistants sont les modalités du CSV, non des catégories inventées.

## Confrontation à la restitution officielle

- [Trust in AI tools](https://survey.stackoverflow.co/2026/ai/data/ai-trust) : même population « All Respondents », n = 14 304 ; les six effectifs ci-dessus correspondent exactement, dont 6 872 / 14 304 = 48,0 % pour la vérification facile.
- [Source attribution for AI answers](https://survey.stackoverflow.co/2026/knowledge/data/knowledge-source-ai) : même population, n = 13 945 ; les cinq effectifs correspondent exactement, dont 7 269 « Very important » et 3 701 « Important » (78,7 % cumulés, résumé officiel arrondi à 79 %).

## Incompatibilités et limites restantes

- Le sélecteur 2025 est désactivé. `data/harmonisation.csv` est un exemple non validé et ne doit pas servir à une comparaison. Les libellés et populations 2025 n'ont pas été audités.
- La fréquence du dashboard porte sur les **assistants de code**, non sur tout usage IA. Les non-utilisateurs n'ont pas de modalité `AIFreq_1` et sont exclus de ce dénominateur. Les libellés historiques de la page d'axe 1 sont plus généraux que cette portée.
- La page d'axe 2 parle de « modèles » et de « continuer à utiliser », tandis que les données disponibles portent sur des fournisseurs LLM et des souhaits à six mois. La vue « modèles » est masquée ; la terminologie de la page 2 reste à revoir par son responsable.
- La page d'axe 4 conserve le titre « freins à l'adoption », alors que `AIAvoid` demande la raison principale d'éviter l'IA au travail ou à l'école. La vue des critères de modèle est masquée, faute de colonne équivalente validée.
- La vue de l'axe 3 sur l'importance des sources reste à développer ; `KnowledgeSourceAI` est identifié et audité. Aucune interprétation causale ou représentative de la population française ne découle de cette enquête volontaire.

## Annexe : modalités complètes des filtres et outils du dashboard

Effectifs Monde, calculés directement depuis le CSV réel. Pour les sélections multiples, le dénominateur est le nombre de réponses valides à la colonne, indiqué plus haut.

### Rôles (choix unique) — `Role`, n = 25 767

| Modalité exacte | Effectif |
| --- | ---: |
| Developer, full-stack | 7 042 |
| Developer, back-end | 3 473 |
| Student | 1 823 |
| Architect, software or solutions | 1 792 |
| Developer, desktop or enterprise applications | 1 030 |
| Developer, front-end | 933 |
| Developer, embedded applications or devices | 731 |
| Academic researcher | 705 |
| Developer, mobile | 685 |
| Engineering manager | 603 |
| Other | 545 |
| DevOps engineer or professional | 527 |
| AI/ML engineer | 455 |
| Data engineer | 426 |
| Senior executive (C-suite, VP, etc.) | 374 |
| Founder or entrepreneur | 350 |
| Retired | 330 |
| Developer, game or graphics | 316 |
| Data scientist | 301 |
| System administrator | 299 |
| Data or business analyst | 254 |
| Solutions engineer, implementation engineer, or forward-deployed engineer | 244 |
| Cybersecurity or InfoSec professional | 228 |
| Software engineer | 219 |
| Cloud infrastructure engineer | 218 |
| Developer, QA or test | 203 |
| Developer, AI apps or physical AI | 200 |
| Applied scientist | 183 |
| Educator or instructor | 175 |
| Project manager | 158 |
| Product manager | 149 |
| Hardware engineer | 145 |
| Support engineer or analyst | 123 |
| Site reliability engineer | 119 |
| UX, research, or UI design professional | 97 |
| Database administrator or engineer | 94 |
| Developer advocate or developer relations professional | 61 |
| Financial analyst or engineer | 45 |
| Technical writer or documentation professional | 41 |
| Platform engineer | 37 |
| Marketing/Sales professional | 34 |

### Assistants de code utilisés (sélection multiple) — `AICodeAgentHaveWorkedWith`, n = 11 739

| Modalité exacte | Effectif |
| --- | ---: |
| Claude Code | 8 030 |
| GitHub Copilot | 7 196 |
| OpenAI Codex | 3 620 |
| Cursor | 3 127 |
| Google Antigravity | 1 956 |
| Gemini Code Assist | 1 789 |
| Open Code | 1 662 |
| JetBrains AI | 1 569 |
| Windsurf | 796 |
| Warp | 641 |
| Cline | 551 |
| Pi | 535 |
| Amazon Q Developer | 476 |
| Continue | 466 |
| Mistral Vibe | 393 |
| Kilo Code | 392 |
| Devin | 360 |
| Google Jules | 307 |
| Replit Agent | 285 |
| Tabnine | 257 |
| Aider | 256 |
| Codium (Qodo) | 206 |
| BLACKBOX AI | 202 |
| Supermaven | 158 |
| Trae | 154 |
| Augment Code | 145 |
| Sourcegraph Cody | 114 |
| Emdash | 85 |
| Approxima | 69 |
| ECA | 68 |
| Sweep | 68 |
| Syntropy | 63 |
| Kavia AI | 63 |

### Tâches IA actuelles (sélection multiple de matrice) — `AIWorkCurrentlyUse`, n = 11 210

| Modalité exacte | Effectif |
| --- | ---: |
| Generating code in a familiar area | 8 402 |
| Debugging, troubleshooting, or refactoring code | 7 684 |
| Answering straightforward technical questions | 7 017 |
| Writing or improving tests | 6 915 |
| Generating code in an unfamiliar area | 6 707 |
| Writing documentation, comments, or knowledge base content | 6 036 |
| Answering complex or ambiguous technical questions | 5 874 |
| Understanding or onboarding to a new codebase | 5 870 |
| Searching, summarizing, or interpreting internal knowledge | 5 786 |
| Architecture or technical design exploration | 5 656 |
| Analyzing data, logs, metrics, or query results | 4 848 |
| Reviewing code, pull requests, or design decisions | 4 757 |
| Finding or fixing security issues | 4 018 |
| Product, UX, or visual design | 3 551 |
| Creating or configuring development/test environments | 3 219 |
| Writing tickets, requirements, plans, or project updates | 3 187 |
| Writing emails, messages, summaries, or other communication | 2 700 |
| Deploying, operating, or troubleshooting production systems | 2 264 |
| Generating visual, audio, or multimedia elements | 1 997 |
