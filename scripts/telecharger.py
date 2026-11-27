"""Télécharge le jeu de données Stack Overflow d'une année dans data/raw/<année>/.

Usage : python scripts/telecharger.py --annee 2026
(et --annee 2025 pour la comparaison). L'URL suit le schéma des années
précédentes : à vérifier sur https://survey.stackoverflow.co si le
téléchargement échoue, et à corriger dans URL_MODELE.
"""

import argparse
import io
import sys
import urllib.request
import zipfile
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
URL_MODELE = "https://survey.stackoverflow.co/datasets/stack-overflow-developer-survey-{annee}.zip"
A_GARDER = ("survey_results_public.csv", "survey_results_schema.csv")


def telecharger(annee: int) -> Path:
    cible = RACINE / "data" / "raw" / str(annee)
    cible.mkdir(parents=True, exist_ok=True)
    url = URL_MODELE.format(annee=annee)
    print(f"Téléchargement de {url} …")
    with urllib.request.urlopen(url) as reponse:
        contenu = reponse.read()
    with zipfile.ZipFile(io.BytesIO(contenu)) as archive:
        for nom in archive.namelist():
            if Path(nom).name in A_GARDER:
                (cible / Path(nom).name).write_bytes(archive.read(nom))
                print(f"  -> {cible / Path(nom).name}")
    return cible


if __name__ == "__main__":
    parseur = argparse.ArgumentParser(description=__doc__)
    parseur.add_argument("--annee", type=int, default=2026)
    args = parseur.parse_args()
    try:
        telecharger(args.annee)
    except Exception as erreur:  # message clair plutôt qu'une trace
        sys.exit(f"Échec du téléchargement : {erreur}\nTéléchargez le zip à la main et "
                 f"placez survey_results_public.csv dans data/raw/{args.annee}/.")
