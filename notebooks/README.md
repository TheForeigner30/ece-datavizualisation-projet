# Notebooks

Une exploration par membre : `axe_1.ipynb` … `axe_4.ipynb`, plus `00_prise_en_main.ipynb` (fourni).

Pour importer `src/` depuis un notebook :

```python
import sys; sys.path.insert(0, "..")
from src.chargement import chemin_enquete, charger_enquete
df = charger_enquete(chemin_enquete(2026)[0])
df.attrs["colonnes_manquantes"]   # colonnes de src/config.py absentes du CSV : à corriger
```

À noter pour son axe : noms exacts des colonnes, libellés de réponse, n France par question.
Le code qui sert à l'app part ensuite dans `src/analyse/axe_n.py` : le notebook explore, il ne calcule pas les figures.
