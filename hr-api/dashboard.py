"""
Routes du dashboard web : reproduisent les indicateurs et graphiques du rapport Power BI
(pages Home, Detailed et indemnité), avec les mêmes définitions que les mesures DAX.

Toutes les routes acceptent les mêmes FILTRES (comme les segments de Power BI), par exemple :
  /api/dashboard/kpis?department=Sales&gender=Female&age_group=26-45
Plusieurs valeurs pour un même filtre sont possibles : ?job_role=Manager&job_role=Sales Executive
"""
import pandas as pd
from fastapi import APIRouter, Depends, Query

from auth import get_current_user, require_roles
from data import load_employees

# Toutes les routes du dashboard exigent une connexion
router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"], dependencies=[Depends(get_current_user)])

DISTANCE_ORDER = ["very close", "close", "far", "very far"]
AGE_ORDER = ["18-25", "26-45", "46-65"]

# nom du paramètre d'URL -> colonne de employees_web.csv
FILTERS = {
    "department": "Department",
    "job_role": "JobRole",
    "gender": "Gender",
    "age_group": "AgeGroup",
    "distance_type": "DistanceType",
    "job_level": "JobLevelLabel",
    "education_field": "EducationField",
}


def get_filters(
    department: list[str] | None = Query(None),
    job_role: list[str] | None = Query(None),
    gender: list[str] | None = Query(None),
    age_group: list[str] | None = Query(None),
    distance_type: list[str] | None = Query(None),
    job_level: list[str] | None = Query(None),
    education_field: list[str] | None = Query(None),
) -> dict:
    chosen = {
        "department": department, "job_role": job_role, "gender": gender, "age_group": age_group,
        "distance_type": distance_type, "job_level": job_level, "education_field": education_field,
    }
    return {k: v for k, v in chosen.items() if v}


def _df(filters: dict, ignore: tuple[str, ...] = ()) -> pd.DataFrame:
    """Applique les filtres. `ignore` : filtres à ne pas appliquer à ce graphique, pour qu'il montre
    toutes ses catégories (la sélection est surlignée côté site, comme dans Power BI)."""
    df = load_employees()
    for key, values in filters.items():
        if key not in ignore:
            df = df[df[FILTERS[key]].isin(values)]
    return df


def _sum_income_by(df: pd.DataFrame, column: str, numeric_sort: bool = False):
    g = df.groupby(column)["MonthlyIncome"].sum()
    g = g.sort_index() if numeric_sort else g.sort_values(ascending=False)
    return [{"label": str(k), "value": int(v)} for k, v in g.items()]


def _ratio(a: int, b: int) -> float:
    return round(a / b, 4) if b else 0.0


@router.get("/filters/options")
def filter_options():
    """Valeurs disponibles pour chaque filtre (jeu de données complet)."""
    df = load_employees()
    out = {}
    for key, col in FILTERS.items():
        values = [str(v) for v in df[col].dropna().unique()]
        if key == "age_group":
            values = [v for v in AGE_ORDER if v in values]
        elif key == "distance_type":
            values = [v for v in DISTANCE_ORDER if v in values]
        else:
            values = sorted(values)
        out[key] = values
    return out


@router.get("/kpis")
def kpis(user: dict = Depends(get_current_user), f: dict = Depends(get_filters)):
    """Les 19 mesures du tableau 'all KPI's' de Power BI, sur la sélection en cours.
    Le nom du top salaire est réservé aux rôles admin et hr."""
    df = _df(f)
    total = len(df)
    male = int((df["Gender"] == "Male").sum())
    female = int((df["Gender"] == "Female").sum())
    on_service = int((df["retrenched"] == "non").sum())
    off_services = int((df["Will be retrenched"] == 1).sum())
    due = int(df["PromotionEligible"].sum())
    not_due = total - due
    top_name = None
    if total and user["role"] in ("admin", "hr"):
        top_name = str(df.sort_values(["MonthlyIncome", "EmployeeNumber"], ascending=[False, True]).iloc[0]["EmployeeName"])
    return {
        "total_employees": total,
        "male": male, "female": female,
        "pct_male": _ratio(male, total), "pct_female": _ratio(female, total),
        "on_service": on_service, "pct_on_service": _ratio(on_service, total),
        "off_services": off_services, "pct_retrenchement": _ratio(off_services, total),
        "due_to_promotion": due, "not_due_to_promotion": not_due,
        "pct_due_to_promotion": _ratio(due, total), "pct_not_due_to_promotion": _ratio(not_due, total),
        "average_salary": round(float(df["MonthlyIncome"].mean()), 2) if total else 0,
        "max_salary": int(df["MonthlyIncome"].max()) if total else 0,
        "payroll_monthly": int(df["MonthlyIncome"].sum()),
        "top_salary_employee": top_name,
    }


@router.get("/distance")
def distance(f: dict = Depends(get_filters)):
    """Donut 'Distance from office'."""
    counts = _df(f, ("distance_type",))["DistanceType"].value_counts()
    return [{"label": k, "value": int(counts.get(k, 0))} for k in DISTANCE_ORDER]


@router.get("/job-level")
def job_level(f: dict = Depends(get_filters)):
    """Colonnes 'Total Employees by JobLevel'."""
    counts = _df(f, ("job_level",))["JobLevelLabel"].value_counts().sort_index()
    return [{"label": k, "value": int(v)} for k, v in counts.items()]


@router.get("/service")
def service(f: dict = Depends(get_filters)):
    """Barres 'Total Employees' par ancienneté (YearsAtCompany)."""
    counts = _df(f)["YearsAtCompany"].value_counts().sort_index()
    return [{"label": f"{k} Years", "value": int(v)} for k, v in counts.items()]


@router.get("/age-groups")
def age_groups(f: dict = Depends(get_filters)):
    """Mesure 'age decomp' : effectifs par tranche d'âge."""
    counts = _df(f, ("age_group",))["AgeGroup"].value_counts()
    return [{"label": k, "value": int(counts.get(k, 0))} for k in AGE_ORDER]


@router.get("/salary/by-department")
def salary_by_department(f: dict = Depends(get_filters)):
    return _sum_income_by(_df(f, ("department",)), "Department")


@router.get("/salary/by-job-role")
def salary_by_job_role(f: dict = Depends(get_filters)):
    return _sum_income_by(_df(f, ("job_role",)), "JobRole")


@router.get("/salary/by-education-field")
def salary_by_education_field(f: dict = Depends(get_filters)):
    return _sum_income_by(_df(f, ("education_field",)), "EducationField")


@router.get("/salary/by-years-at-company")
def salary_by_years_at_company(f: dict = Depends(get_filters)):
    return _sum_income_by(_df(f), "YearsAtCompany", numeric_sort=True)


@router.get("/salary/vs-hike")
def salary_vs_hike(f: dict = Depends(get_filters)):
    """Nuage de points : augmentation (%) et salaire mensuel, un point par employé (sans nom)."""
    df = _df(f)
    return [{"hike": int(h), "income": int(i)} for h, i in zip(df["PercentSalaryHike"], df["MonthlyIncome"])]


@router.get("/employees", dependencies=[Depends(require_roles("admin", "hr"))])
def employees(
    search: str = Query("", description="Filtre sur le nom"),
    only: str = Query("all", pattern="^(all|promotion|retrenched)$"),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
):
    """Page 'indemnité' : masse salariale, promotion et licenciement prévu par employé.
    Contient des noms : réservé aux rôles admin et hr."""
    df = load_employees()
    if search:
        df = df[df["EmployeeName"].str.contains(search, case=False, na=False)]
    if only == "promotion":
        df = df[df["PromotionEligible"] == 1]
    elif only == "retrenched":
        df = df[df["Will be retrenched"] == 1]
    total = len(df)
    page = df.sort_values("EmployeeNumber").iloc[offset: offset + limit]
    rows = [
        {
            "employee_number": int(num), "name": name, "monthly_income": int(income),
            "due_to_promotion": bool(promo), "retrenched": bool(retr),
        }
        for num, name, income, promo, retr in zip(
            page["EmployeeNumber"], page["EmployeeName"], page["MonthlyIncome"],
            page["PromotionEligible"], page["Will be retrenched"],
        )
    ]
    return {"total": total, "limit": limit, "offset": offset, "items": rows}
