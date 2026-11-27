"""Télécharge les deux CSV officiels 2026 dans data/raw/2026/.

Usage : python scripts/telecharger.py --annee 2026
Les fichiers sont stockés avec Git LFS dans StackExchange/Survey ; l'URL
media.githubusercontent.com sert leur contenu, contrairement à raw.githubusercontent.com.
"""

import argparse
import hashlib
import sys
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
BASE = "https://media.githubusercontent.com/media/StackExchange/Survey/main/packages/archive/2026"
FICHIERS = {
    "survey_results_public.csv": (122407316, "ad520b4d5d71f240141e63f0d6f81a3b1898cbdc69efe9ea985496533b15fc2c"),
    "survey_results_schema.csv": (93937, "0892967cacdac5cdd1a7668de6f5edd8947bcc0ab204b7ec3e2d81084eb00b63"),
}


def verifier(chemin: Path, taille: int, empreinte: str) -> bool:
    """Vérifie taille et SHA-256 du contenu réel, jamais un pointeur LFS."""
    if not chemin.is_file() or chemin.stat().st_size != taille:
        return False
    h = hashlib.sha256()
    with chemin.open("rb") as fichier:
        for bloc in iter(lambda: fichier.read(1024 * 1024), b""):
            h.update(bloc)
    return h.hexdigest() == empreinte


def telecharger(annee: int) -> Path:
    if annee != 2026:
        raise ValueError("Seule l'archive 2026 a été validée ; 2025 est désactivé.")
    cible = RACINE / "data" / "raw" / "2026"
    cible.mkdir(parents=True, exist_ok=True)
    for nom, (taille, empreinte) in FICHIERS.items():
        destination = cible / nom
        if verifier(destination, taille, empreinte):
            print(f"Déjà vérifié : {destination}")
            continue
        url = f"{BASE}/{nom}"
        provisoire = destination.with_suffix(".csv.part")
        print(f"Téléchargement de {url} …")
        try:
            with urllib.request.urlopen(url) as reponse, provisoire.open("wb") as sortie:
                while bloc := reponse.read(1024 * 1024):
                    sortie.write(bloc)
            if not verifier(provisoire, taille, empreinte):
                raise ValueError(f"Taille ou SHA-256 incorrect pour {nom} ; possible pointeur Git LFS")
            provisoire.replace(destination)
            print(f"Vérifié : {destination} ({taille} octets)")
        finally:
            provisoire.unlink(missing_ok=True)
    return cible


if __name__ == "__main__":
    parseur = argparse.ArgumentParser(description=__doc__)
    parseur.add_argument("--annee", type=int, default=2026)
    args = parseur.parse_args()
    try:
        telecharger(args.annee)
    except Exception as erreur:
        sys.exit(f"Échec du téléchargement : {erreur}")
