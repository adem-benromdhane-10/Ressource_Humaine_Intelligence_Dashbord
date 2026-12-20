"""
Routes du dashboard web : reproduisent les indicateurs et graphiques du rapport Power BI
(pages Home, Detailed et indemnité), avec les mêmes définitions que les mesures DAX.
"""
from fastapi import APIRouter, Depends, Query

from auth import get_current_user, require_roles
from data import load_employees

# Toutes les routes du dashboard exigent une connexion
router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"], dependencies=[Depends(get_current_user)])

DISTANCE_ORDER = ["very close", "close", "far", "very far"]


def _sum_income_by(column: str, numeric_sort: bool = False):
    df = load_employees()
    g = df.groupby(column)["MonthlyIncome"].sum()
    g = g.sort_index() if numeric_sort else g.sort_values(ascending=False)
    return [{"label": str(k), "value": int(v)} for k, v in g.items()]


@router.get("/kpis")
def kpis(user: dict = Depends(get_current_user)):
    """Les 19 mesures du tableau 'all KPI's' de Power BI. Le nom du top salaire est réservé admin/hr."""
    df = load_employees()
    total = len(df)
    male = int((df["Gender"] == "Male").sum())
    female = int((df["Gender"] == "Female").sum())
    on_service = int((df["retrenched"] == "non").sum())
    off_services = int((df["Will be retrenched"] == 1).sum())
    due = int(df["PromotionEligible"].sum())
    not_due = int((df["PromotionEligible"] == 0).sum())
    top = df.sort_values(["MonthlyIncome", "EmployeeNumber"], ascending=[False, True]).iloc[0]
    return {
        "total_employees": total,
        "male": male, "female": female,
        "pct_male": round(male / total, 4), "pct_female": round(female / total, 4),
        "on_service": on_service, "pct_on_service": round(on_service / total, 4),
        "off_services": off_services, "pct_retrenchement": round(off_services / total, 4),
        "due_to_promotion": due, "not_due_to_promotion": not_due,
        "pct_due_to_promotion": round(due / total, 4),
        "pct_not_due_to_promotion": round(not_due / total, 4),
        "average_salary": round(float(df["MonthlyIncome"].mean()), 2),
        "max_salary": int(df["MonthlyIncome"].max()),
        "payroll_monthly": int(df["MonthlyIncome"].sum()),
        "top_salary_employee": str(top["EmployeeName"]) if user["role"] in ("admin", "hr") else None,
    }


@router.get("/distance")
def distance():
    """Donut 'Distance from office'."""
    counts = load_employees()["DistanceType"].value_counts()
    return [{"label": k, "value": int(counts.get(k, 0))} for k in DISTANCE_ORDER]


@router.get("/job-level")
def job_level():
    """Colonnes 'Total Employees by JobLevel'."""
    counts = load_employees()["JobLevelLabel"].value_counts().sort_index()
    return [{"label": k, "value": int(v)} for k, v in counts.items()]


@router.get("/service")
def service():
    """Barres 'Total Employees' par ancienneté (YearsAtCompany)."""
    counts = load_employees()["YearsAtCompany"].value_counts().sort_index()
    return [{"label": f"{k} Years", "value": int(v)} for k, v in counts.items()]


@router.get("/age-groups")
def age_groups():
    """Mesure 'age decomp' : effectifs par tranche d'âge."""
    counts = load_employees()["AgeGroup"].value_counts()
    return [{"label": k, "value": int(counts.get(k, 0))} for k in ["18-25", "26-45", "46-65"]]


@router.get("/salary/by-department")
def salary_by_department():
    return _sum_income_by("Department")


@router.get("/salary/by-job-role")
def salary_by_job_role():
    return _sum_income_by("JobRole")


@router.get("/salary/by-education-field")
def salary_by_education_field():
    return _sum_income_by("EducationField")


@router.get("/salary/by-years-at-company")
def salary_by_years_at_company():
    return _sum_income_by("YearsAtCompany", numeric_sort=True)


@router.get("/salary/vs-hike")
def salary_vs_hike():
    """Nuage de points : augmentation (%) et salaire mensuel, un point par employé (sans nom)."""
    df = load_employees()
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
