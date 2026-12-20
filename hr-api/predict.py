"""
predict.py - Prédiction du modèle v2 (17 variables) pour N'IMPORTE QUEL employé
===============================================================================
Le modèle ne dépend pas des employés du jeu de données : il prend un profil (17 champs)
et renvoie un score. Routes :
  POST /api/predict        un employé, avec les facteurs qui expliquent le score
  GET  /api/model-info     description et performances du modèle

Rien n'est enregistré : les profils envoyés ne sont ni stockés ni journalisés.
"""
from __future__ import annotations

import json
from functools import lru_cache
from typing import Literal

import joblib
import numpy as np
import pandas as pd
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from auth import get_current_user
from config import MODEL_DIR
from data import load_employees

MODEL_PATH = MODEL_DIR / "attrition_model_full.joblib"
META_PATH = MODEL_DIR / "model_metadata_full.json"

router = APIRouter(prefix="/api", tags=["Prédiction"], dependencies=[Depends(get_current_user)])


class AttritionRequestV2(BaseModel):
    """Les 17 variables du modèle v2 (mêmes noms que les colonnes de employees_web.csv)."""

    model_config = ConfigDict(extra="forbid")

    OverTime: Literal["Yes", "No"]
    BusinessTravel: Literal["Non-Travel", "Travel_Rarely", "Travel_Frequently"]
    JobRole: Literal[
        "Healthcare Representative", "Human Resources", "Laboratory Technician", "Manager",
        "Manufacturing Director", "Research Director", "Research Scientist",
        "Sales Executive", "Sales Representative",
    ]
    StockOptionLevel: int = Field(ge=0, le=3)
    JobSatisfaction: int = Field(ge=1, le=4)
    EnvironmentSatisfaction: int = Field(ge=1, le=4)
    JobInvolvement: int = Field(ge=1, le=4)
    WorkLifeBalance: int = Field(ge=1, le=4)
    JobLevel: int = Field(ge=1, le=5)
    NumCompaniesWorked: int = Field(ge=0, le=20)
    MonthlyIncome: float = Field(ge=0)
    TotalWorkingYears: int = Field(ge=0, le=50)
    YearsAtCompany: int = Field(ge=0, le=50)
    YearsInCurrentRole: int = Field(ge=0, le=50)
    YearsSinceLastPromotion: int = Field(ge=0, le=50)
    YearsWithCurrManager: int = Field(ge=0, le=50)
    DistanceFromHome: int = Field(ge=0, le=100)


class Factor(BaseModel):
    group: str
    label: str
    details: list[str]
    impact: float = Field(description="Effet sur le score (log-odds) par rapport à un employé moyen")
    direction: Literal["increase", "decrease"]


class AttritionResponseV2(BaseModel):
    model_name: str
    attrition_score: float = Field(ge=0, le=1)
    threshold: float = Field(ge=0, le=1)
    prediction: Literal["Yes", "No"]
    explanation: str
    disclaimer: str
    factors: list[Factor] | None = None


DISCLAIMER = (
    "Résultat expérimental, non calibré pour un risque individuel et à ne jamais utiliser "
    "pour une décision automatique. Usage : analyse agrégée avec relecture humaine."
)


@lru_cache(maxsize=1)
def _load():
    if not MODEL_PATH.is_file() or not META_PATH.is_file():
        raise HTTPException(
            status_code=503,
            detail="Modèle v2 introuvable. Lancez d'abord : python ml-v2/train_full_model.py",
        )
    try:
        meta = json.loads(META_PATH.read_text(encoding="utf-8"))
        model = joblib.load(MODEL_PATH)
    except Exception as exc:  # version de scikit-learn différente, fichier corrompu...
        raise HTTPException(status_code=500, detail=f"Chargement du modèle v2 impossible : {exc}") from exc
    return model, meta


# ------------------------------------------------------------------ explication ----

def _dense(matrix) -> np.ndarray:
    return matrix.toarray() if hasattr(matrix, "toarray") else np.asarray(matrix)


@lru_cache(maxsize=1)
def _explainer():
    """Prépare l'explication des scores (modèles linéaires uniquement).
    Chaque variable contribue au score ; on mesure l'écart avec l'employé moyen du jeu de référence."""
    model, meta = _load()
    clf = model.named_steps.get("model")
    prep = model.named_steps.get("prep")
    if clf is None or prep is None or not hasattr(clf, "coef_"):
        return None
    features = meta["features"]
    coef = clf.coef_[0]
    owners = []
    for name in prep.get_feature_names_out():
        base = name.split("__", 1)[1]
        owners.append(next((f for f in features if base == f), None) or next(f for f in features if base.startswith(f + "_")))
    owners = np.array(owners)
    try:
        ref = load_employees()[features]
        ref_contrib = _dense(prep.transform(ref)) * coef
    except HTTPException:
        return None  # pas de données de référence : on n'explique pas
    ref_mean = {f: float(ref_contrib[:, owners == f].sum(axis=1).mean()) for f in features}
    return prep, coef, owners, ref_mean, features


# Les variables très corrélées entre elles (ancienneté, salaire/niveau...) se compensent dans un modèle
# linéaire : expliquer chacune isolément serait trompeur. On les regroupe en blocs lisibles.
GROUPS = {
    "overtime": ("Heures supplémentaires", ["OverTime"]),
    "travel": ("Déplacements professionnels", ["BusinessTravel"]),
    "role": ("Poste occupé", ["JobRole"]),
    "stock": ("Stock options", ["StockOptionLevel"]),
    "satisfaction": ("Satisfaction et implication",
                     ["JobSatisfaction", "EnvironmentSatisfaction", "JobInvolvement", "WorkLifeBalance"]),
    "level_pay": ("Niveau de poste et salaire", ["JobLevel", "MonthlyIncome"]),
    "career": ("Ancienneté et parcours",
               ["TotalWorkingYears", "YearsAtCompany", "YearsInCurrentRole", "YearsWithCurrManager",
                "YearsSinceLastPromotion", "NumCompaniesWorked"]),
    "distance": ("Distance domicile-travail", ["DistanceFromHome"]),
}


def _factors(row: pd.DataFrame, top: int = 3) -> list[Factor] | None:
    ex = _explainer()
    if ex is None:
        return None
    prep, coef, owners, ref_mean, features = ex
    contrib = (_dense(prep.transform(row)) * coef)[0]
    impacts = {f: float(contrib[owners == f].sum()) - ref_mean[f] for f in features}
    scored = []
    for key, (label, members) in GROUPS.items():
        members = [m for m in members if m in impacts]
        total = sum(impacts[m] for m in members)
        details = [f"{m} = {row.iloc[0][m].item() if hasattr(row.iloc[0][m], 'item') else row.iloc[0][m]}" for m in members]
        scored.append((key, label, details, total))
    scored.sort(key=lambda t: abs(t[3]), reverse=True)
    inc = [t for t in scored if t[3] > 0.1][:top]
    dec = [t for t in scored if t[3] < -0.1][:top]
    return [
        Factor(group=k, label=l, details=d, impact=round(v, 3), direction="increase" if v > 0 else "decrease")
        for k, l, d, v in inc + dec
    ]


# ------------------------------------------------------------------ routes ---------

def _verdict(score: float, threshold: float) -> str:
    return "Yes" if score >= threshold else "No"


@router.get("/model-info")
def model_info():
    _, meta = _load()
    return {
        "model_name": meta["model"],
        "features": meta["features"],
        "threshold": meta["threshold"],
        "test_metrics": {k: round(meta[k], 3) for k in ("accuracy", "precision", "recall", "f1", "roc_auc")},
        "sklearn_version": meta["sklearn_version"],
        "purpose": "Experimental decision-support analysis only.",
    }


@router.post("/predict", response_model=AttritionResponseV2)
def predict(payload: AttritionRequestV2):
    model, meta = _load()
    row = pd.DataFrame([payload.model_dump()], columns=meta["features"])
    try:
        score = float(model.predict_proba(row)[0][list(model.classes_).index(1)])
        factors = _factors(row)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Prédiction impossible : {exc}") from exc

    threshold = float(meta["threshold"])
    prediction = _verdict(score, threshold)
    explanation = (
        "Le score est supérieur ou égal au seuil : le profil ressemble à ceux d'employés partis. "
        "C'est une classification du modèle, pas un événement certain."
        if prediction == "Yes"
        else "Le score est inférieur au seuil. Cela ne garantit pas que l'employé restera."
    )
    return AttritionResponseV2(
        model_name=meta["model"], attrition_score=round(score, 6), threshold=threshold,
        prediction=prediction, explanation=explanation, disclaimer=DISCLAIMER, factors=factors,
    )
