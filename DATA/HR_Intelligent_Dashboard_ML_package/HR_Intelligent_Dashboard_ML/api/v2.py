"""
api/v2.py - Route de prédiction du modèle v2 (17 variables)
===========================================================
Ajoute POST /predict-v2 et GET /model-info-v2 à l'API existante, sans toucher à /predict.
Le modèle est chargé à la première requête : si ml-v2 n'est pas entraîné, seule la route v2
répond 503, et l'ancienne API continue de fonctionner.
"""

from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path
from typing import Literal

import joblib
import pandas as pd
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field

# api/v2.py -> parents[4] = racine du dépôt
REPO_ROOT = Path(__file__).resolve().parents[4]
MODEL_DIR = Path(os.getenv("HR_V2_MODEL_DIR", REPO_ROOT / "ml-v2" / "models"))
MODEL_PATH = MODEL_DIR / "attrition_model_full.joblib"
META_PATH = MODEL_DIR / "model_metadata_full.json"

router = APIRouter(tags=["Prediction v2"])


class AttritionRequestV2(BaseModel):
    """Les 17 variables du modèle v2 (mêmes noms que les colonnes de employees_web.csv)."""

    model_config = ConfigDict(extra="forbid")

    OverTime: Literal["Yes", "No"]
    BusinessTravel: Literal["Non-Travel", "Travel_Rarely", "Travel_Frequently"]
    JobRole: Literal[
        "Healthcare Representative",
        "Human Resources",
        "Laboratory Technician",
        "Manager",
        "Manufacturing Director",
        "Research Director",
        "Research Scientist",
        "Sales Executive",
        "Sales Representative",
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


class AttritionResponseV2(BaseModel):
    model_name: str
    attrition_score: float = Field(ge=0, le=1)
    threshold: float = Field(ge=0, le=1)
    prediction: Literal["Yes", "No"]
    explanation: str
    disclaimer: str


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
        raise HTTPException(
            status_code=500, detail=f"Chargement du modèle v2 impossible : {exc}"
        ) from exc
    return model, meta


@router.get("/model-info-v2")
def model_info_v2():
    _, meta = _load()
    return {
        "model_name": meta["model"],
        "features": meta["features"],
        "threshold": meta["threshold"],
        "test_metrics": {
            k: round(meta[k], 3)
            for k in ("accuracy", "precision", "recall", "f1", "roc_auc")
        },
        "sklearn_version": meta["sklearn_version"],
        "purpose": "Experimental decision-support analysis only.",
    }


@router.post("/predict-v2", response_model=AttritionResponseV2)
def predict_v2(payload: AttritionRequestV2):
    model, meta = _load()
    row = pd.DataFrame([payload.model_dump()], columns=meta["features"])
    try:
        score = float(model.predict_proba(row)[0][list(model.classes_).index(1)])
    except Exception as exc:
        raise HTTPException(
            status_code=500, detail=f"Prédiction impossible : {exc}"
        ) from exc

    threshold = float(meta["threshold"])
    prediction = "Yes" if score >= threshold else "No"
    explanation = (
        "Le score est supérieur ou égal au seuil : le profil ressemble à ceux d'employés partis. "
        "C'est une classification du modèle, pas un événement certain."
        if prediction == "Yes"
        else "Le score est inférieur au seuil. Cela ne garantit pas que l'employé restera."
    )
    return AttritionResponseV2(
        model_name=meta["model"],
        attrition_score=round(score, 6),
        threshold=threshold,
        prediction=prediction,
        explanation=explanation,
        disclaimer=(
            "Résultat expérimental, non calibré pour un risque individuel et à ne jamais utiliser "
            "pour une décision automatique. Usage : analyse agrégée avec relecture humaine."
        ),
    )
