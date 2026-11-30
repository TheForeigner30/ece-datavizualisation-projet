import pytest

from src import telechargement as t

POINTEUR_LFS = b"version https://git-lfs.github.com/spec/v1\noid sha256:abc\nsize 122407316\n"
CSV = b'\xef\xbb\xbf"ResponseId","Age"\n' + b'1,"25-34"\n' * 200_000


def test_refuse_un_pointeur_git_lfs():
    assert not t._est_csv_enquete(POINTEUR_LFS)
    assert t._est_csv_enquete(CSV)


def test_telecharge_le_csv_et_le_range(tmp_path, monkeypatch):
    monkeypatch.setattr(t, "DOSSIER_BRUT", tmp_path)
    monkeypatch.setattr(t, "_lire", lambda url: CSV)
    chemin = t.telecharger(2026, afficher=lambda _: None)
    assert chemin == tmp_path / "2026" / "survey_results_public.csv" and chemin.stat().st_size == len(CSV)


def test_message_clair_si_tout_echoue(tmp_path, monkeypatch):
    monkeypatch.setattr(t, "DOSSIER_BRUT", tmp_path)
    monkeypatch.setattr(t, "_lire", lambda url: POINTEUR_LFS)
    with pytest.raises(RuntimeError, match="à la main"):
        t.telecharger(2025, afficher=lambda _: None)


def test_noms_de_fichiers_2025(tmp_path, monkeypatch):
    urls = []
    monkeypatch.setattr(t, "DOSSIER_BRUT", tmp_path)
    monkeypatch.setattr(t, "_lire", lambda url: urls.append(url) or CSV)
    chemin = t.telecharger(2025, afficher=lambda _: None)
    assert urls[0].endswith("/archive/2025/results.csv") and urls[1].endswith("/archive/2025/schema.csv")
    assert chemin.name == "survey_results_public.csv"     # rangé sous le nom attendu par le projet
