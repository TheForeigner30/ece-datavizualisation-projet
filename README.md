# L'IA chez les développeurs – tableau de bord pour une ESN

Application Streamlit construite sur l'enquête Stack Overflow 2026 pour une ESN qui équipe ses
développeurs d'assistants de code.

**Message :** les développeurs ont adopté l'IA, mais ne lui font confiance que s'ils peuvent vérifier :
équiper sans outiller la vérification, c'est payer pour un outil sous-utilisé.

## Lancer l'application depuis un clone frais

```bash
git clone <url-du-depot>
cd <dossier-du-depot>
python -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r requirements.txt

python scripts/telecharger.py --annee 2026   # enquête réelle dans data/raw/2026/
python scripts/telecharger.py --annee 2025   # facultatif, pour la comparaison
streamlit run app/Accueil.py
```

Sans connexion ou en attendant le vrai fichier, `python scripts/generer_demo.py` crée des données
**factices** dans `data/demo/` ; l'app les utilise alors et l'affiche dans un bandeau.

Tests : `pytest`

## Organisation

| Dossier | Rôle |
| --- | --- |
| `src/` | Toute l'analyse, sans Streamlit : chargement, population, une fonction par vue |
| `app/` | L'interface : cache, filtres en session, accueil, une page par axe, page Méthode |
| `tests/` | Tests des fonctions de `src/` |
| `docs/` | Architecture et harmonisation 2025 → 2026 |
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

## À faire en premier

Les noms de colonnes et les libellés de réponse viennent des enquêtes précédentes. Chacun vérifie ceux
de son axe dans le CSV 2026 et les corrige dans `src/config.py` (colonnes) ou en tête de
`src/analyse/axe_n.py` (libellés).
