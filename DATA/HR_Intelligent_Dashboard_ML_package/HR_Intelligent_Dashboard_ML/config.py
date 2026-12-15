from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent
DATA_PATH = PROJECT_DIR / "hr_attrition_dataset.csv"
OUTPUT_DIR = PROJECT_DIR / "outputs"
FIGURES_DIR = OUTPUT_DIR / "figures"
REPORTS_DIR = OUTPUT_DIR / "reports"
MODELS_DIR = OUTPUT_DIR / "models"
for folder in (FIGURES_DIR, REPORTS_DIR, MODELS_DIR):
    folder.mkdir(parents=True, exist_ok=True)

RANDOM_STATE = 42
TEST_SIZE = 0.20
VALIDATION_SIZE = 0.20
N_SPLITS = 5
ID_COLUMN = "EmployeeNumber"
TARGET_COLUMN = "Attrition"
FEATURES = [
    "DailyRate", "MonthlyIncome", "HourlyRate", "PerformanceRating",
    "EnvironmentSatisfaction", "JobSatisfaction", "JobInvolvement",
    "RelationshipSatisfaction", "TotalWorkingYears",
    "YearsSinceLastPromotion", "NumCompaniesWorked", "YearsInCurrentRole",
    "JobLevel_numeric",
]
EXPECTED_SOURCE_COLUMNS = [
    ID_COLUMN, "DailyRate", "MonthlyIncome", "HourlyRate",
    "PerformanceRating", "EnvironmentSatisfaction", "JobSatisfaction",
    "JobInvolvement", "RelationshipSatisfaction", "TotalWorkingYears",
    "YearsSinceLastPromotion", "NumCompaniesWorked", "YearsInCurrentRole",
    "JobLevel", TARGET_COLUMN,
]


def load_dataset() -> pd.DataFrame:
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset introuvable : {DATA_PATH}\n"
            "Place hr_attrition_dataset.csv dans le même dossier que config.py."
        )
    df = pd.read_csv(DATA_PATH, sep=";", encoding="utf-8-sig")
    if len(df.columns) == 1:
        raise ValueError("Le CSV semble être lu dans une seule colonne. Vérifie le séparateur ;.")
    missing = [c for c in EXPECTED_SOURCE_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Colonnes absentes du CSV : {missing}")
    if df.empty:
        raise ValueError("Le dataset est vide.")
    df["Attrition"] = df["Attrition"].astype(str).str.strip().str.title()
    df["JobLevel"] = df["JobLevel"].astype(str).str.strip().str.lower()
    invalid = sorted(set(df["Attrition"].dropna()) - {"Yes", "No"})
    if invalid:
        raise ValueError(f"Valeurs Attrition non reconnues : {invalid}")
    level = df["JobLevel"].str.extract(r"(\d+)")[0]
    df["JobLevel_numeric"] = pd.to_numeric(level, errors="coerce")
    required = [ID_COLUMN, TARGET_COLUMN] + FEATURES
    missing_values = df[required].isna().sum()
    missing_values = missing_values[missing_values > 0]
    if not missing_values.empty:
        raise ValueError("Valeurs manquantes dans les colonnes utilisées :\n" + missing_values.to_string())
    duplicates = int(df[ID_COLUMN].duplicated().sum())
    if duplicates:
        raise ValueError(f"{duplicates} EmployeeNumber dupliqué(s) : une ligne par employé est attendue.")
    return df


def prepare_xy(df: pd.DataFrame):
    X = df[FEATURES].copy()
    y = df[TARGET_COLUMN].map({"No": 0, "Yes": 1}).astype(int)
    return X, y
