import numpy as np
import pandas as pd
import pytest

from src.analyse.commun import part_parmi, parts_choix_multiples, repartition
from src.chargement import experience_en_annees


def test_repartition_somme_a_un():
    df = pd.DataFrame({"q": ["a", "a", "b", np.nan]})
    res = repartition(df, "q")
    assert res["part"].sum() == pytest.approx(1)
    assert res.set_index("modalite").loc["a", "part"] == pytest.approx(2 / 3)


def test_choix_multiples_denominateur_repondants():
    df = pd.DataFrame({"q": ["A;B", "A", np.nan, "B;C"]})
    res = parts_choix_multiples(df, "q").set_index("modalite")
    assert res.loc["A", "part"] == pytest.approx(2 / 3)   # 3 répondants, pas 4
    assert res["part"].sum() > 1                           # ne somme pas à 100 %


def test_part_parmi_ignore_les_vides():
    df = pd.DataFrame({"q": ["x", "y", np.nan]})
    assert part_parmi(df, "q", ["x"]) == pytest.approx(0.5)


def test_experience_libelles_textuels():
    res = experience_en_annees(pd.Series(["Less than 1 year", "12", "More than 50 years"]))
    assert res.tolist() == [0, 12, 51]
