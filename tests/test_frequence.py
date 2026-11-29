import numpy as np
import pandas as pd

from src.chargement import NON_UTILISATEUR, PAS_D_USAGE, frequence_ia


def test_frequence_la_plus_forte_et_non_utilisateurs():
    df = pd.DataFrame({
        "usage_ia": ["AI coding assistants or coding agents;General-purpose AI chat tools",
                     NON_UTILISATEUR, "General-purpose AI chat tools", np.nan],
        "freq_codage": ["Weekly", np.nan, np.nan, np.nan],
        "freq_chat": ["Daily", np.nan, "Monthly or Infrequent", np.nan],
    })
    assert frequence_ia(df).tolist()[:3] == ["Daily", PAS_D_USAGE, "Monthly or Infrequent"]
    assert pd.isna(frequence_ia(df).iloc[3])   # pas de réponse : reste vide


def test_frequence_2025_harmonisee():
    df = pd.DataFrame({"usage_freq_2025": ["Yes, I use AI tools daily", "No, but I plan to soon",
                                           "Yes, I use AI tools monthly or infrequently", np.nan]})
    res = frequence_ia(df).tolist()
    assert res[:3] == ["Daily", PAS_D_USAGE, "Monthly or Infrequent"] and pd.isna(res[3])
