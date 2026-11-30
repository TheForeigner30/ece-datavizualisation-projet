"""Téléchargement de l'enquête Stack Overflow dans data/raw/<année>/ (sans Streamlit).

Les fichiers sont dans le dépôt public StackExchange/Survey, stockés avec Git LFS :
l'adresse « raw » ne renvoie qu'un pointeur de quelques octets, il faut l'adresse « media ».
On essaie chaque source dans l'ordre et on vérifie que le fichier reçu est bien le CSV.
"""

import io
import urllib.request
import zipfile
from pathlib import Path

from src.config import DOSSIER_BRUT

NOM_FICHIER = "survey_results_public.csv"
SCHEMA = "survey_results_schema.csv"
MEDIA = "https://media.githubusercontent.com/media/StackExchange/Survey/main/packages/archive/{annee}/{fichier}"
ZIP = "https://survey.stackoverflow.co/datasets/stack-overflow-developer-survey-{annee}.zip"


def _est_csv_enquete(contenu: bytes) -> bool:
    """Vrai si le contenu ressemble au CSV de l'enquête, et non à un pointeur Git LFS ou à une page d'erreur."""
    debut = contenu[:200].decode("utf-8-sig", errors="ignore")
    return len(contenu) > 1_000_000 and "ResponseId" in debut


def _lire(url: str) -> bytes:
    requete = urllib.request.Request(url, headers={"User-Agent": "projet-ia-esn"})
    with urllib.request.urlopen(requete, timeout=300) as reponse:
        return reponse.read()


def telecharger(annee: int, afficher=print) -> Path:
    """Télécharge le CSV de l'année (et son schéma si possible). Renvoie le chemin du CSV."""
    cible = DOSSIER_BRUT / str(annee)
    cible.mkdir(parents=True, exist_ok=True)
    erreurs = []

    # 1. Archive GitHub (adresse « media » de Git LFS)
    try:
        afficher(f"Téléchargement de l'enquête {annee} depuis GitHub…")
        contenu = _lire(MEDIA.format(annee=annee, fichier=NOM_FICHIER))
        if _est_csv_enquete(contenu):
            (cible / NOM_FICHIER).write_bytes(contenu)
            try:
                (cible / SCHEMA).write_bytes(_lire(MEDIA.format(annee=annee, fichier=SCHEMA)))
            except Exception:  # le schéma est utile mais pas indispensable
                pass
            return cible / NOM_FICHIER
        erreurs.append("GitHub : le fichier reçu n'est pas le CSV de l'enquête")
    except Exception as erreur:
        erreurs.append(f"GitHub : {erreur}")

    # 2. Zip du site officiel (format des années précédentes)
    try:
        afficher(f"Essai du zip officiel {annee}…")
        with zipfile.ZipFile(io.BytesIO(_lire(ZIP.format(annee=annee)))) as archive:
            for nom in archive.namelist():
                if Path(nom).name in (NOM_FICHIER, SCHEMA):
                    (cible / Path(nom).name).write_bytes(archive.read(nom))
        if (cible / NOM_FICHIER).exists():
            return cible / NOM_FICHIER
        erreurs.append("zip officiel : pas de survey_results_public.csv dedans")
    except Exception as erreur:
        erreurs.append(f"zip officiel : {erreur}")

    raise RuntimeError(f"Téléchargement {annee} impossible ({' ; '.join(erreurs)}). "
                       f"Placez survey_results_public.csv dans {cible} à la main.")
