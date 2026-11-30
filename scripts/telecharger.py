"""Télécharge l'enquête Stack Overflow dans data/raw/<année>/.

Usage : python scripts/telecharger.py              (2026 et 2025)
        python scripts/telecharger.py --annee 2026
Le code de téléchargement est dans src/telechargement.py : l'application l'utilise aussi
quand les données manquent (par exemple une fois déployée en ligne).
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.config import ANNEES  # noqa: E402
from src.telechargement import telecharger  # noqa: E402

if __name__ == "__main__":
    parseur = argparse.ArgumentParser(description=__doc__)
    parseur.add_argument("--annee", type=int, choices=ANNEES, help="une seule année (défaut : toutes)")
    args = parseur.parse_args()
    echec = False
    for annee in ([args.annee] if args.annee else ANNEES):
        try:
            chemin = telecharger(annee)
            print(f"  -> {chemin} ({chemin.stat().st_size / 1e6:.0f} Mo)")
        except RuntimeError as erreur:
            print(erreur, file=sys.stderr)
            echec = True
    sys.exit(1 if echec else 0)
