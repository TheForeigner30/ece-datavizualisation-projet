import numpy as np
import pandas as pd
import pytest

from src.analyse.axe_2 import comparaison_modeles, retention


def test_retention_admires_sur_utilisateurs():
    df = pd.DataFrame({
        "outils_utilises": ["A;B", "A", "A;B", "B", np.nan],
        "outils_voulus": ["A", "A", "B;C", "C", np.nan],
        "outils_admires": ["A", "A", "B", np.nan, np.nan],
    })
    res = retention(df, "outils", n_min=1).set_index("modalite")
    assert res.loc["A", "n_utilise"] == 3 and res.loc["A", "n_admire"] == 2
    assert res.loc["A", "retention"] == pytest.approx(2 / 3)
    assert res.loc["B", "retention"] == pytest.approx(1 / 3)
    assert res.loc["A", "part_utilisation"] == pytest.approx(3 / 4)   # 4 répondants, pas 5


def test_retention_ignore_ceux_qui_n_ont_pas_repondu_a_voulu():
    df = pd.DataFrame({
        "outils_utilises": ["A", "A", "A", "A"],
        "outils_voulus": ["A", "B", np.nan, np.nan],   # 2 n'ont pas répondu à « voulu »
        "outils_admires": ["A", np.nan, np.nan, np.nan],
    })
    res = retention(df, "outils", n_min=1).set_index("modalite")
    assert res.loc["A", "n_base_retention"] == 2
    assert res.loc["A", "retention"] == pytest.approx(1 / 2)   # et non 1/4
    assert res.loc["A", "part_utilisation"] == pytest.approx(1)


def test_retention_retire_les_petits_effectifs():
    df = pd.DataFrame({"outils_utilises": ["A;B", "A"], "outils_voulus": ["A", "C"],
                       "outils_admires": ["A", np.nan]})
    assert retention(df, "outils", n_min=2)["modalite"].tolist() == ["A"]


def test_comparaison_regroupe_sans_double_compte():
    df25 = pd.DataFrame({"modeles_utilises": ["GPT-4;GPT-4o", "Claude", np.nan]})
    df26 = pd.DataFrame({"modeles_utilises": ["OpenAI GPT", "Claude;OpenAI GPT", "Mistral"]})
    corr = pd.DataFrame({"modele_2025": ["GPT-4|GPT-4o"], "modele_2026": ["OpenAI GPT"], "libelle": ["GPT"]})
    res = comparaison_modeles(df25, df26, corr).set_index("annee")
    assert res.loc["2025", "n"] == 1 and res.loc["2025", "part"] == pytest.approx(1 / 2)
    assert res.loc["2026", "n"] == 2 and res.loc["2026", "part"] == pytest.approx(2 / 3)
