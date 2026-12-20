"""
prepare_dashboard_data.py
=========================
Reproduit en Python les transformations Power Query du dashboard Power BI, pour que
l'interface web utilise EXACTEMENT les mêmes données et les mêmes règles.

Sortie (dans DATA/web/) :
  - employees_web.csv  : une ligne par employé (tables DIM_EMPLOYEE + FACT_* de Power BI)
  - kpi_reference.csv  : les KPI calculés ici, à comparer avec les cartes Power BI

Lancer depuis la racine du dépôt :   python data-prep/prepare_dashboard_data.py
"""

import io
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "DATA"
OUT = RAW / "web"
OUT.mkdir(exist_ok=True)
REF_DATE = pd.Timestamp(2026, 1, 1)  # même date de référence que Power BI

# 1. Lecture du fichier principal (lignes entre guillemets, séparées par tabulation)
lines = (RAW / "HR Analytics Data.csv").read_text(encoding="utf-8-sig").splitlines()
df = pd.read_csv(
    io.StringIO("\n".join(l.strip().strip('"') for l in lines if l.strip())), sep="\t"
)
for c in df.select_dtypes(include=["object", "string"]).columns:
    df[c] = df[c].str.strip()

# 2. Colonnes calculées (mêmes règles que la requête "HR Analytics Data" de Power BI)
df["Service"] = df["YearsAtCompany"].astype(str) + " Years"
df["JobLevelLabel"] = "level " + df["JobLevel"].astype(
    str
)  # colonne "level " dans Power BI
df["AgeGroup"] = pd.cut(
    df["Age"], [-1, 25, 45, 200], labels=["18-25", "26-45", "46-65"]
).astype(str)
df["DistanceType"] = (
    pd.cut(
        df["DistanceFromHome"],
        [-1, 5, 10, 15, 30],
        labels=["very close", "close", "far", "very far"],
    )
    .astype(str)
    .replace("nan", "Non classé")
)  # règle de DIM_EMPLOYEE

# 3. Noms, licenciements, promotions (jointure par NOM, comme dans Power BI)
names = pd.read_csv(RAW / "HR employee data.csv").rename(
    columns={"Emplyee name": "EmployeeName"}
)
retr = pd.read_csv(RAW / "data.csv Retrenchment.csv").rename(
    columns={"Emplyee name": "EmployeeName"}
)
df = df.merge(names, on="EmployeeNumber", how="left").merge(
    retr, on="EmployeeName", how="left"
)
df["retrenched"] = df["Will be retrenched"].map({0: "non", 1: "retrenched"})
df["PromotionEligible"] = (df["YearsSinceLastPromotion"] >= 10).astype(
    int
)  # règle FACT_PROMOTION

# 4. Dates estimées (comme DateEmbaucheEstimee / DateDernierePromotionEstimee)
df["DateEmbaucheEstimee"] = [
    REF_DATE - pd.DateOffset(years=int(y)) for y in df["YearsAtCompany"]
]
df["DateDernierePromotionEstimee"] = [
    REF_DATE - pd.DateOffset(years=int(y)) for y in df["YearsSinceLastPromotion"]
]

# 5. Contrôles : si une ligne échoue, le script s'arrête avec un message clair
assert len(df) == 1470, "Nombre d'employés inattendu"
assert df["EmployeeNumber"].is_unique, "EmployeeNumber en double"
assert df["EmployeeName"].notna().all(), "Employé sans nom"
assert df["Will be retrenched"].notna().all(), "Employé sans info de licenciement"
promo = pd.read_csv(RAW / "data.csv promomtion.csv").rename(
    columns={"Emplyee name": "EmployeeName"}
)
assert set(promo["EmployeeName"]) == set(
    df.loc[df["PromotionEligible"] == 1, "EmployeeName"]
), "La liste de promotion ne correspond pas à la règle >= 10 ans"

df.sort_values("EmployeeNumber").to_csv(
    OUT / "employees_web.csv", index=False, encoding="utf-8"
)

# 6. KPI de référence (mêmes définitions que les mesures DAX de 'all KPI''s')
total = len(df)
kpi = {
    "Total Employees": total,
    "Male": int((df.Gender == "Male").sum()),
    "Female": int((df.Gender == "Female").sum()),
    "% Male": round((df.Gender == "Male").mean(), 4),
    "% Female": round((df.Gender == "Female").mean(), 4),
    "on service": int((df.retrenched == "non").sum()),
    "off services": int((df["Will be retrenched"] == 1).sum()),
    "% on service": round((df.retrenched == "non").mean(), 4),
    "%retrenchement": round(df["Will be retrenched"].sum() / total, 4),
    "Due to promotion": int(df.PromotionEligible.sum()),
    "Not due to promotion": int((df.PromotionEligible == 0).sum()),
    "%Due to promotion": round(df.PromotionEligible.mean(), 4),
    "Salaire moyen": round(df.MonthlyIncome.mean(), 2),
    "Salaire maximum": int(df.MonthlyIncome.max()),
    "Masse salariale mensuelle": int(df.MonthlyIncome.sum()),
}
pd.Series(kpi, name="valeur").rename_axis("mesure").reset_index().to_csv(
    OUT / "kpi_reference.csv", index=False
)
print(f"OK : {len(df)} employés -> {OUT / 'employees_web.csv'}\n")
for k, v in kpi.items():
    print(f"{k:28s} {v}")
