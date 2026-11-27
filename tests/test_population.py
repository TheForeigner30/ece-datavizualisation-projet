import numpy as np
import pandas as pd

from src.population import Filtres, appliquer_filtres, population_label, tranche_experience


def petit_df():
    return pd.DataFrame({
        "pays": ["France", "France", "Germany", "India"],
        "role": ["Developer, back-end", "Data scientist", "Developer, back-end", "Developer, front-end"],
        "experience_annees": [2, 12, 25, 7],
        "usage_ia": ["Yes, I use AI tools daily", np.nan, "Yes, I use AI tools weekly", "No, and I don't plan to"],
    })


def test_zone_france():
    assert len(appliquer_filtres(petit_df(), Filtres(zone="France"))) == 2


def test_zone_europe_ouest_inclut_allemagne():
    assert len(appliquer_filtres(petit_df(), Filtres(zone="Europe de l'Ouest"))) == 3


def test_monde_ne_filtre_pas():
    assert len(appliquer_filtres(petit_df(), Filtres(zone="Monde"))) == 4


def test_filtre_role_avec_virgule():
    res = appliquer_filtres(petit_df(), Filtres(zone="Monde", roles=["Developer, back-end"]))
    assert len(res) == 2


def test_tranches_experience():
    tranches = tranche_experience(pd.Series([0, 4, 5, 19, 20])).tolist()
    assert tranches == ["Moins de 5 ans", "Moins de 5 ans", "5 à 9 ans", "10 à 19 ans", "20 ans et plus"]


def test_n_compte_les_repondants_a_la_question():
    df = appliquer_filtres(petit_df(), Filtres(zone="France"))
    pop = population_label(df, "usage_ia", Filtres(zone="France"))
    assert pop.n == 1                 # 2 personnes en France, 1 seule a répondu
    assert pop.niveau == "masque"     # sous le seuil de 30
    assert "France" in pop.texte and "2026" in pop.texte and "n = 1" in pop.texte
