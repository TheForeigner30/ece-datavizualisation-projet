"""Validation des calculs et interactions du dashboard avec l'archive réelle."""

import sys
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

APP_DIR = Path(__file__).resolve().parents[1] / "app"
sys.path.insert(0, str(APP_DIR))

from src.analyse.dashboard import indicateurs_dashboard  # noqa: E402
from src.chargement import charger_enquete  # noqa: E402
from src.config import DOSSIER_BRUT, ZONES  # noqa: E402
from src.population import Filtres, appliquer_filtres  # noqa: E402

ENTRYPOINT = APP_DIR / "Accueil.py"
CSV_REEL = DOSSIER_BRUT / "2026" / "survey_results_public.csv"


@pytest.fixture(scope="module")
def enquete():
    return charger_enquete(CSV_REEL)


def test_kpi_reels_par_zone_correspondent_aux_denominateurs_attendus(enquete):
    attendus = {
        "France": (794, (263 / 379, 379), (237 / 487, 487), (426 / 534, 534)),
        "Europe de l'Ouest": (5668, (2047 / 2961, 2961), (1893 / 3808, 3808), (3123 / 3933, 3933)),
        "Monde": (30903, (8403 / 11431, 11431), (6872 / 14304, 14304), (10970 / 13945, 13945)),
    }
    for zone, (n_total, usage, confiance, sources) in attendus.items():
        df = appliquer_filtres(enquete, Filtres(zone=zone))
        assert len(df) == n_total
        kpis = indicateurs_dashboard(df)
        for cle, (part_attendue, n_attendu) in zip(
            ("quotidien", "confiance_verifiable", "sources_importantes"),
            (usage, confiance, sources),
        ):
            part, n, affiche = kpis[cle]
            assert part == pytest.approx(part_attendue)
            assert n == n_attendu
            assert affiche is True


def test_kpis_masques_sous_seuil_et_population_vide():
    df = pd.DataFrame({
        "usage_ia": ["Daily", None] * 14,
        "confiance_ia": ["I trust it when I can easily verify the output", None] * 14,
        "importance_sources": ["Important", None] * 14,
    })
    for _, (_, n, affiche) in indicateurs_dashboard(df).items():
        assert n == 14
        assert not affiche
    empty = df.iloc[0:0]
    for _, (part, n, affiche) in indicateurs_dashboard(empty).items():
        assert n == 0
        assert not affiche
        assert pd.isna(part)


def test_page_accueil_kpis_graphes_filtres_et_reset_reels(enquete):
    at = AppTest.from_file(str(ENTRYPOINT), default_timeout=60).run()
    assert not at.exception
    assert at.metric[0].value == "794"
    assert at.metric[1].value == "69.4%"
    assert at.metric[2].value == "48.7%"
    assert at.metric[3].value == "79.8%"
    assert len(at.get("vega_lite_chart")) == 3
    assert [link.value for link in at.page_link[:4]] == ["Ouvrir cet axe"] * 4

    at.radio(key="_w_zone").set_value("Monde").run()
    assert not at.exception
    assert at.metric[0].value == "30 903"
    assert at.metric[1].value == "73.5%"

    at.radio(key="_w_zone").set_value("France").run()
    at.multiselect(key="_w_roles").set_value(["Developer, back-end"]).run()
    at.multiselect(key="_w_experience").set_value(["Moins de 5 ans"]).run()
    assert not at.exception
    population = appliquer_filtres(
        enquete, Filtres(zone="France", roles=["Developer, back-end"], experience=["Moins de 5 ans"])
    )
    kpis = indicateurs_dashboard(population)
    assert at.metric[0].value == f"{len(population):,}".replace(",", " ")
    expected_usage = f"{kpis['quotidien'][0]:.1%}" if kpis["quotidien"][2] else "Masqué"
    assert at.metric[1].value == expected_usage
    assert any(f"n = {kpis['quotidien'][1]}" in caption.value for caption in at.caption)

    at.button(key="reinitialiser_filtres").click().run()
    assert not at.exception
    assert at.session_state["zone"] == "France"
    assert at.metric[0].value == "794"


@pytest.mark.parametrize(
    "page",
    ["pages/1_Adoption.py", "pages/2_Outils.py", "pages/3_Confiance.py", "pages/4_Couts.py"],
)
def test_navigation_axes_et_persistance_filtres(page):
    at = AppTest.from_file(str(ENTRYPOINT), default_timeout=60).run()
    at.radio(key="_w_zone").set_value("Europe de l'Ouest").run()
    at.selectbox(key="_w_annee").select(2026).run()
    at.switch_page(page).run()
    assert not at.exception
    assert at.session_state["zone"] == "Europe de l'Ouest"
    assert at.session_state["annee"] == 2026
    assert any("Population" in node.value for node in at.header)


def test_geo_definition_includes_expected_countries():
    assert ZONES["Europe de l'Ouest"] == [
        "France", "Germany", "Belgium", "Netherlands", "Luxembourg",
        "Switzerland", "Austria", "Ireland",
        "United Kingdom of Great Britain and Northern Ireland",
    ]

