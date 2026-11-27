"""Contrôles des ruptures de schéma 2026 les plus risquées."""

import pandas as pd
import pytest

from src.analyse import axe_1, axe_3, axe_4
from src.chargement import charger_enquete, est_choix_multiple
from src.config import ANNEES, DOSSIER_BRUT
from src.population import Filtres, appliquer_filtres


def test_correspondances_2026_et_questions_uniques(tmp_path):
    chemin = tmp_path / "reponses.csv"
    pd.DataFrame({
        "Country": ["France", "France"],
        "Role": ["Developer, back-end", "Developer, full-stack"],
        "WorkExp": [3, 12],
        "AISelect": ["AI coding assistants or coding agents", "I don’t use AI tools"],
        "AIFreq_1": ["Daily", None],
        "AITrust": [axe_3.VERIFICATION, "I do not trust it for most work tasks"],
        "AIWorkNext": ["Run it locally;Read official docs", None],
        "KnowledgeSourceAI": ["Very important", "Important"],
        "AIAvoid": ["I do not avoid using AI at work or school", "Issues with privacy or security"],
    }).to_csv(chemin, index=False)
    df = charger_enquete(chemin)

    assert ANNEES == [2026]
    assert df["experience_annees"].tolist() == [3, 12]
    assert df["usage_ia"].iloc[0] == "Daily"
    assert df["types_ia"].iloc[0] == "AI coding assistants or coding agents"
    assert df["importance_sources"].tolist() == ["Very important", "Important"]
    assert not est_choix_multiple("role")
    assert not est_choix_multiple("confiance_ia")
    assert est_choix_multiple("verification_ia")
    assert len(appliquer_filtres(df, Filtres(roles=["Developer, back-end"]))) == 1


def test_confiance_et_frein_2026_sans_fausse_modalite():
    df = pd.DataFrame({
        "confiance_ia": [axe_3.VERIFICATION, "I do not trust it for most work tasks", None],
        "freins_ia": [axe_4.SANS_FREIN, "Issues with privacy or security", None],
        "usage_ia": ["Daily", "Weekly", None],
    })
    assert axe_3.part_confiance_conditionnelle(df) == pytest.approx(0.5)
    assert axe_3.conditions_confiance(df)["part"].sum() == pytest.approx(1)
    assert axe_4.premier_frein(df) == "Issues with privacy or security"
    assert axe_1.part_quotidiens(df) == pytest.approx(0.5)


def test_archive_reelle_si_presente():
    chemin = DOSSIER_BRUT / "2026" / "survey_results_public.csv"
    if not chemin.exists():
        pytest.skip("CSV brut non versionné")
    df = charger_enquete(chemin)
    assert df.shape[0] == 30903
    assert df["confiance_ia"].notna().sum() == 14304
    assert df["confiance_ia"].eq(axe_3.VERIFICATION).sum() == 6872
    assert df["importance_sources"].eq("Very important").sum() == 7269
    assert df["pays"].eq("France").sum() == 794
