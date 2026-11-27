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

TRADUCTIONS_CONFIANCE = {
    "I trust it when I can easily verify the output": "Confiance si vérifiable",
    "I trust it for many tasks, but not important work decisions": "Nombreuses tâches,\nhors décisions importantes",
    "I trust it for low-risk work tasks only": "Tâches à faible risque",
    "I trust it for many tasks, including important work decisions": "Nombreuses tâches,\ny compris importantes",
    "I do not trust it for most work tasks": "Pas confiance pour\nla plupart des tâches",
    "Not sure / I do not use AI tools": "Ne sait pas / n'utilise\npas les outils IA",
}
TRADUCTIONS_VERIFICATION = {
    "Run it locally": "Exécuter localement",
    "Compare against codebase context": "Comparer avec le contexte\ndu code",
    "Inspect tests/security implications": "Inspecter les tests et\nles implications de sécurité",
    "Read official docs": "Lire la documentation\nofficielle",
    "Search Stack Overflow": "Rechercher sur Stack Overflow",
    "Use as-is": "Utiliser telle quelle",
    "Ask a coworker": "Demander à un collègue",
    "I do not use AI tools.": "Ne pas utiliser\nles outils IA",
}
TRADUCTIONS_SOURCES = {
    "Very important": "Très important", "Important": "Important",
    "Somewhat important": "Assez important", "Not very important": "Peu important",
    "Least important": "Le moins important",
}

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


def comparaison_confiance_verification(df: pd.DataFrame, seuil: int = 30) -> tuple[pd.DataFrame, list[str]]:
    """Compare le groupe « vérifiable » aux autres profils sur quatre pratiques."""
    valid = df[["confiance_ia", "verification_ia"]].dropna()
    groupes = {"Confiance si vérifiable": valid["confiance_ia"].eq(VERIFICATION),
               "Autres profils": ~valid["confiance_ia"].eq(VERIFICATION)}
    tailles = {nom: int(mask.sum()) for nom, mask in groupes.items()}
    exclus = [nom for nom, n in tailles.items() if n < seuil]
    actions = ["Run it locally", "Compare against codebase context", "Inspect tests/security implications", "Use as-is"]
    rows = []
    for nom, mask in groupes.items():
        sous = valid.loc[mask]
        if len(sous) < seuil:
            continue
        selections = sous["verification_ia"].map(lambda v: set(x.strip() for x in str(v).split(";")))
        for action in actions:
            n = int(selections.map(lambda choix: action in choix).sum())
            rows.append({"groupe": nom, "action": action, "n": n, "denominateur": len(sous), "part": n / len(sous)})
    out = pd.DataFrame(rows)
    if not out.empty:
        ecarts = out.pivot(index="action", columns="groupe", values="part")
        out["ecart_points"] = out["action"].map((ecarts.get("Confiance si vérifiable", pd.Series()) - ecarts.get("Autres profils", pd.Series())) * 100)
    return out, exclus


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
