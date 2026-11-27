"""Axe 3 – Confiance et vérification (M3) : à quelles conditions les développeurs font confiance."""

import pandas as pd

from src.analyse.commun import part_par_groupe, part_parmi, parts_choix_multiples, repartition

CONFIANT = [
    "I trust it when I can easily verify the output",
    "I trust it for many tasks, but not important work decisions",
    "I trust it for low-risk work tasks only",
    "I trust it for many tasks, including important work decisions",
    "I do not trust it for most work tasks",
    "Not sure / I do not use AI tools",
]

VERIFICATIONS = [
    "Run it locally", "Compare against codebase context", "Inspect tests/security implications",
    "Read official docs", "Search Stack Overflow", "Use as-is", "Ask a coworker",
    "I do not use AI tools.",
]
SOURCES = ["Very important", "Important", "Somewhat important", "Not very important", "Least important"]

VERIFICATION = "I trust it when I can easily verify the output"


def conditions_confiance(df: pd.DataFrame, top: int = 10) -> pd.DataFrame:
    """Répartition de la question AITrust, à choix unique."""
    return repartition(df, "confiance_ia", CONFIANT).head(top)


def confiance_par_groupe(df: pd.DataFrame, groupe: str, seuil: int = 30) -> tuple[pd.DataFrame, list[str]]:
    """Distribution AITrust par groupe; les groupes sous le garde-fou sont exclus."""
    valid = df[[groupe, "confiance_ia"]].dropna()
    counts = valid.groupby(groupe, observed=True).size()
    exclus = counts[counts < seuil].index.astype(str).tolist()
    valid = valid[~valid[groupe].isin(exclus)]
    if valid.empty:
        return pd.DataFrame(columns=["groupe", "modalite", "n", "part"]), exclus
    out = (valid.groupby([groupe, "confiance_ia"], observed=True).size().rename("n").reset_index()
           .rename(columns={groupe: "groupe", "confiance_ia": "modalite"}))
    totals = out.groupby("groupe")["n"].transform("sum")
    out["part"] = out["n"] / totals
    return out, exclus


def pratiques_verification(df: pd.DataFrame) -> pd.DataFrame:
    """Parts AIWorkNext; chaque répondant est compté une seule fois par action."""
    serie = df["verification_ia"].dropna().map(lambda value: list(dict.fromkeys(x.strip() for x in str(value).split(";"))))
    if serie.empty:
        return pd.DataFrame(columns=["modalite", "n", "part"])
    counts = serie.explode().value_counts()
    out = counts.rename_axis("modalite").reset_index(name="n")
    out["part"] = out["n"] / len(serie)
    return out.set_index("modalite").reindex(VERIFICATIONS).dropna(subset=["n"]).reset_index()


def repartition_sources(df: pd.DataFrame) -> pd.DataFrame:
    """Distribution ordonnée de KnowledgeSourceAI."""
    return repartition(df, "importance_sources", SOURCES)


def confiance_verification(df: pd.DataFrame, seuil: int = 30) -> tuple[pd.DataFrame, list[str]]:
    """Matrice AITrust x AIWorkNext, parts par répondant valide de chaque ligne."""
    valid = df[["confiance_ia", "verification_ia"]].dropna()
    counts = valid["confiance_ia"].value_counts()
    exclus = counts[counts < seuil].index.astype(str).tolist()
    valid = valid[~valid["confiance_ia"].isin(exclus)]
    rows = []
    for trust in CONFIANT:
        sub = valid[valid["confiance_ia"] == trust]
        if sub.empty: continue
        actions = sub["verification_ia"].astype(str).map(lambda value: list(dict.fromkeys(x.strip() for x in value.split(";")))).explode()
        counts_a = actions.value_counts()
        for action in VERIFICATIONS:
            n = int(counts_a.get(action, 0))
            rows.append({"confiance": trust, "verification": action, "n": n,
                         "denominateur": len(sub), "part": n / len(sub)})
    return pd.DataFrame(rows), exclus


def part_confiance_conditionnelle(df: pd.DataFrame) -> float:
    """Part des réponses AITrust « vérification facile », parmi les réponses valides."""
    return part_parmi(df, "confiance_ia", [VERIFICATION])


def part_confiance_conditionnelle_kpi(df: pd.DataFrame) -> tuple[float, int]:
    """Part de vérification facile et nombre de réponses AITrust valides."""
    n = int(df["confiance_ia"].notna().sum())
    return (part_confiance_conditionnelle(df), n) if n else (float("nan"), 0)


def part_sources_importantes(df: pd.DataFrame) -> float:
    """Part jugeant l'attribution des sources importante ou très importante."""
    return part_parmi(df, "importance_sources", ["Important", "Very important"])


def part_sources_importantes_kpi(df: pd.DataFrame) -> tuple[float, int]:
    """Part des sources importantes et nombre de réponses valides à KnowledgeSourceAI."""
    n = int(df["importance_sources"].notna().sum())
    return (part_sources_importantes(df), n) if n else (float("nan"), 0)


def confiance_selon_usage(df: pd.DataFrame) -> pd.DataFrame:
    """Part ayant une forme de confiance déclarée, par fréquence d'usage, pour l'axe 3."""
    res = part_par_groupe(df, "usage_ia", "confiance_ia", CONFIANT)
    ordre = {m: i for i, m in enumerate(["Daily", "Weekly", "Monthly or Infrequent"])}
    return res.sort_values("groupe", key=lambda s: s.map(ordre)).reset_index(drop=True)
