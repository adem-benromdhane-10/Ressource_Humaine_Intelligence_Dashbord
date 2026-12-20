"""
train_full_model.py - Modèle de prédiction de départ avec TOUTES les variables utiles
======================================================================================
Lit DATA/web/employees_web.csv (créé par data-prep/prepare_dashboard_data.py),
compare 3 modèles, choisit le meilleur par validation croisée, règle le seuil de
décision sans toucher au jeu de test, puis sauvegarde le modèle dans ml-v2/models/.

Lancer depuis la racine du dépôt :   python ml-v2/train_full_model.py
"""

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import (
    StratifiedKFold,
    cross_val_predict,
    cross_val_score,
    train_test_split,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.utils.class_weight import compute_sample_weight

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "DATA" / "web" / "employees_web.csv"
MODELS = Path(__file__).resolve().parent / "models"
MODELS.mkdir(exist_ok=True)

df = pd.read_csv(DATA)
y = (df["Attrition"] == "Yes").astype(int)

# Variables retenues (17), choisies sur la preuve : chacune apporte de la performance
# (validation croisée) et le jeu complet de 27 colonnes ne fait pas mieux (AUC 0,82).
# Exclus volontairement : genre, âge, statut marital (attributs sensibles, risque de
# discrimination), identifiants, colonnes constantes, décisions futures (licenciement,
# promotion), et les variables sans pouvoir prédictif (HourlyRate, DailyRate, etc.).
FEATURES = [
    "OverTime",
    "StockOptionLevel",
    "JobSatisfaction",
    "EnvironmentSatisfaction",
    "NumCompaniesWorked",
    "BusinessTravel",
    "YearsSinceLastPromotion",
    "JobRole",
    "MonthlyIncome",
    "TotalWorkingYears",
    "YearsInCurrentRole",
    "YearsAtCompany",
    "YearsWithCurrManager",
    "JobInvolvement",
    "JobLevel",
    "WorkLifeBalance",
    "DistanceFromHome",
]
X = df[FEATURES]
cat_cols = list(X.select_dtypes(exclude="number").columns)
num_cols = [c for c in X.columns if c not in cat_cols]
print(
    f"{X.shape[1]} variables : {len(num_cols)} numériques, {len(cat_cols)} catégorielles"
)


def make_pipeline(model):
    pre = ColumnTransformer(
        [
            ("num", StandardScaler(), num_cols),
            ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
        ]
    )
    return Pipeline([("prep", pre), ("model", model)])


candidates = {
    "Logistic Regression": make_pipeline(
        LogisticRegression(C=0.1, class_weight="balanced", max_iter=3000)
    ),
    "Random Forest": make_pipeline(
        RandomForestClassifier(
            n_estimators=400,
            min_samples_leaf=3,
            class_weight="balanced",
            random_state=42,
            n_jobs=-1,
        )
    ),
    "Gradient Boosting": make_pipeline(
        GradientBoostingClassifier(
            n_estimators=150, max_depth=2, learning_rate=0.05, random_state=42
        )
    ),
}

X_tr, X_te, y_tr, y_te = train_test_split(
    X, y, test_size=0.20, stratify=y, random_state=42
)
cv = StratifiedKFold(5, shuffle=True, random_state=42)

# 1) Choix du modèle : validation croisée sur le jeu d'entraînement uniquement
scores = {}
for name, pipe in candidates.items():
    fit_params = (
        {"model__sample_weight": compute_sample_weight("balanced", y_tr)}
        if name == "Gradient Boosting"
        else None
    )
    scores[name] = cross_val_score(
        pipe, X_tr, y_tr, cv=cv, scoring="roc_auc", params=fit_params
    ).mean()
    print(f"CV ROC-AUC  {name:20s} {scores[name]:.3f}")
best_name = max(scores, key=scores.get)
best = candidates[best_name]
print(f"-> Meilleur modèle : {best_name}")

# 2) Seuil de décision : choisi sur des prédictions hors-échantillon du jeu d'entraînement
fit_params = (
    {"model__sample_weight": compute_sample_weight("balanced", y_tr)}
    if best_name == "Gradient Boosting"
    else None
)
oof = cross_val_predict(
    best, X_tr, y_tr, cv=cv, method="predict_proba", params=fit_params
)[:, 1]
threshold = max(
    np.round(np.arange(0.10, 0.90, 0.01), 2),
    key=lambda t: f1_score(y_tr, (oof >= t).astype(int)),
)

# 3) Évaluation finale, UNE seule fois, sur le jeu de test
if best_name == "Gradient Boosting":
    best.fit(X_tr, y_tr, model__sample_weight=compute_sample_weight("balanced", y_tr))
else:
    best.fit(X_tr, y_tr)
proba = best.predict_proba(X_te)[:, 1]
pred = (proba >= threshold).astype(int)
metrics = {
    "model": best_name,
    "threshold": float(threshold),
    "accuracy": accuracy_score(y_te, pred),
    "precision": precision_score(y_te, pred),
    "recall": recall_score(y_te, pred),
    "f1": f1_score(y_te, pred),
    "roc_auc": roc_auc_score(y_te, proba),
}
print("\nRésultats sur le jeu de test (jamais vu pendant le choix) :")
for k, v in metrics.items():
    print(f"  {k:10s} {v if isinstance(v, str) else round(v, 3)}")

# 4) Ré-entraînement sur toutes les données et sauvegarde
if best_name == "Gradient Boosting":
    best.fit(X, y, model__sample_weight=compute_sample_weight("balanced", y))
else:
    best.fit(X, y)
joblib.dump(best, MODELS / "attrition_model_full.joblib")
meta = {
    **metrics,
    "features": list(X.columns),
    "numeric": num_cols,
    "categorical": cat_cols,
    "sklearn_version": sklearn.__version__,
    "n_employees": int(len(df)),
}
(MODELS / "model_metadata_full.json").write_text(
    json.dumps(meta, indent=2, default=float), encoding="utf-8"
)
print(f"\nModèle sauvegardé : {MODELS / 'attrition_model_full.joblib'}")
