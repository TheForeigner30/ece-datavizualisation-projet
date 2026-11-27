"""Ajoute la racine du projet au chemin d'import pour que app/ puisse importer src/.

Importé en premier par donnees.py et filtres.py ; `streamlit run app/Accueil.py`
ne met que le dossier app/ dans le chemin.
"""

import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))
