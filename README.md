# L'IA chez les développeurs – tableau de bord pour une ESN

Application Streamlit construite sur l'enquête Stack Overflow 2026 pour une ESN qui équipe ses
développeurs d'assistants de code.

**Constat 2026 :** 48,0 % des répondants à la question de confiance font confiance aux réponses IA
lorsqu'ils peuvent facilement les vérifier. Voir [l'audit des données](docs/audit_2026.md).

## Lancer l'application depuis un clone frais

Installer `uv` au préalable avec la méthode officielle de votre système (par exemple `curl -LsSf https://astral.sh/uv/install.sh | sh`). Pour récupérer une branche : `git fetch origin && git switch <branche>`.

```bash
git clone <url-du-depot>
cd <dossier-du-depot>
uv sync --locked                    # Python 3.12, dépendances figées dans uv.lock
uv run python scripts/telecharger.py --annee 2026
uv run streamlit run app/Accueil.py
```

Le CSV réel et son schéma sont téléchargés dans `data/raw/2026/`, qui est ignoré par Git.
Le script `scripts/generer_demo.py` produit des données **factices** et ne sert pas à l'audit.
La sélection 2025 est désactivée tant que les correspondances ne sont pas validées.

Les décisions du dashboard collectif, dont les dénominateurs et filtres, figurent dans
[DECISIONS.md](DECISIONS.md).

Tests : `uv run pytest`.

## Organisation

| Dossier | Rôle |
| --- | --- |
| `src/` | Toute l'analyse, sans Streamlit : chargement, population, une fonction par vue |
| `app/` | L'interface : cache, filtres en session, accueil, une page par axe, page Méthode |
| `tests/` | Tests des fonctions de `src/` |
| `docs/` | Architecture, audit 2026 et harmonisation en attente |
| `notebooks/` | Explorations, une par membre |
| `scripts/` | Téléchargement des données et données de démonstration |

Détails : [docs/architecture.md](docs/architecture.md).

## Qui fait quoi

| Membre | Socle (main) | Axe (branche) |
| --- | --- | --- |
| M1 | `src/population.py`, `docs/harmonisation.md` | Adoption et usages (`axe-1`) |
| M2 | `scripts/telecharger.py`, `src/chargement.py`, README, requirements | Outils et modèles (`axe-2`) |
| M3 | `app/donnees.py`, `app/filtres.py`, `tests/` | Confiance (`axe-3`) |
| M4 | `app/Accueil.py`, `src/analyse/commun.py`, page Méthode, `docs/architecture.md` | Coûts et freins (`axe-4`) |

## Limites connues

`AIFreq_1` mesure la fréquence des assistants de code uniquement ; `AITrust` est un choix unique.
Les vues non comparables à 2025 restent désactivées ou masquées. Les détails figurent dans
[docs/audit_2026.md](docs/audit_2026.md).
