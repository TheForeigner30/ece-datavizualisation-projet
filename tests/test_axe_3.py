import pandas as pd
from pathlib import Path

from src.analyse import axe_3


def test_trust_distribution_order_and_missing():
    df = pd.DataFrame({"confiance_ia": [axe_3.VERIFICATION, "I do not trust it for most work tasks", None]})
    out = axe_3.conditions_confiance(df)
    assert out.n.sum() == 2 and out.part.sum() == 1


def test_multiple_choices_have_question_denominator_and_deduplicate():
    df = pd.DataFrame({"verification_ia": ["Run it locally;Run it locally;Use as-is", "Use as-is", None]})
    out = axe_3.pratiques_verification(df).set_index("modalite")
    assert out.loc["Run it locally", "n"] == 1
    assert out.loc["Run it locally", "part"] == 0.5


def test_cross_tab_uses_group_denominator_and_masks_small_groups():
    rows = [{"confiance_ia": "I trust it when I can easily verify the output", "verification_ia": "Run it locally;Use as-is"} for _ in range(30)]
    rows += [{"confiance_ia": "I do not trust it for most work tasks", "verification_ia": "Run it locally"}]
    out, excluded = axe_3.confiance_verification(pd.DataFrame(rows))
    assert "I do not trust it for most work tasks" in excluded
    assert out.loc[out.verification.eq("Run it locally"), "denominateur"].iloc[0] == 30


def test_sources_order_and_empty():
    df = pd.DataFrame({"importance_sources": ["Important", "Very important", None]})
    assert axe_3.repartition_sources(df).modalite.tolist() == ["Very important", "Important"]
    assert axe_3.repartition_sources(pd.DataFrame({"importance_sources": [None]})).empty


def test_comparison_spec_is_grouped_not_stacked():
    source = Path(__file__).parents[1].joinpath("app/pages/3_Confiance.py").read_text()
    assert 'stack=None' in source
    assert 'yOffset=alt.YOffset("groupe:N"' in source
