from __future__ import annotations

import json
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field


# DATA/ is the parent directory containing config.py and outputs/.
PROJECT_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_DIR / "outputs" / "models" / "selected_model.joblib"
METADATA_PATH = PROJECT_DIR / "outputs" / "reports" / "model_metadata.json"

# Map the API's readable JSON field names to the exact training feature names.
API_TO_MODEL_FIELDS = {
    "DailyRate": "daily_rate",
    "MonthlyIncome": "monthly_income",
    "HourlyRate": "hourly_rate",
    "PerformanceRating": "performance_rating",
    "EnvironmentSatisfaction": "environment_satisfaction",
    "JobSatisfaction": "job_satisfaction",
    "JobInvolvement": "job_involvement",
    "RelationshipSatisfaction": "relationship_satisfaction",
    "TotalWorkingYears": "total_working_years",
    "YearsSinceLastPromotion": "years_since_last_promotion",
    "NumCompaniesWorked": "num_companies_worked",
    "YearsInCurrentRole": "years_in_current_role",
    "JobLevel_numeric": "job_level_numeric",
}


class AttritionRequest(BaseModel):
    """The 13 predictors expected by the trained sklearn pipeline."""

    model_config = ConfigDict(extra="forbid")

    daily_rate: float = Field(ge=0, description="Daily rate from the HR dataset")
    monthly_income: float = Field(ge=0, description="Monthly income from the HR dataset")
    hourly_rate: float = Field(ge=0, description="Hourly rate from the HR dataset")
    performance_rating: int = Field(ge=3, le=4)
    environment_satisfaction: int = Field(ge=1, le=4)
    job_satisfaction: int = Field(ge=1, le=4)
    job_involvement: int = Field(ge=1, le=4)
    relationship_satisfaction: int = Field(ge=1, le=4)
    total_working_years: int = Field(ge=0)
    years_since_last_promotion: int = Field(ge=0)
    num_companies_worked: int = Field(ge=0)
    years_in_current_role: int = Field(ge=0)
    job_level_numeric: int = Field(ge=1, le=5)


class AttritionResponse(BaseModel):
    model_name: str
    attrition_score: float = Field(ge=0, le=1)
    threshold: float = Field(ge=0, le=1)
    prediction: Literal["Yes", "No"]
    explanation: str
    disclaimer: str


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load only the locally generated, trusted model at API startup."""
    missing = [str(p) for p in (MODEL_PATH, METADATA_PATH) if not p.is_file()]
    if missing:
        raise RuntimeError(
            "Model artifacts are missing. Run 02_model_training.py first. "
            f"Missing: {', '.join(missing)}"
        )

    try:
        with METADATA_PATH.open("r", encoding="utf-8") as file:
            metadata = json.load(file)
        model = joblib.load(MODEL_PATH)
    except Exception as exc:
        raise RuntimeError(f"Unable to load model artifacts: {exc}") from exc

    expected_features = metadata.get("features", [])
    if expected_features != list(API_TO_MODEL_FIELDS.keys()):
        raise RuntimeError(
            "The feature order in model_metadata.json does not match the API schema. "
            "Check the training configuration and API field mapping."
        )

    threshold = metadata.get("selected_threshold")
    if not isinstance(threshold, (int, float)) or not 0 <= threshold <= 1:
        raise RuntimeError("selected_threshold is missing or invalid in model_metadata.json.")

    classes = getattr(model, "classes_", None)
    if classes is None or 1 not in list(classes):
        raise RuntimeError("The saved model does not expose the expected positive class (1).")

    app.state.model = model
    app.state.metadata = metadata
    app.state.threshold = float(threshold)
    app.state.model_name = str(metadata.get("selected_model", "Unknown model"))
    app.state.features = expected_features

    yield

    # No external resources need explicit cleanup for this small service.


app = FastAPI(
    title="HR Attrition Prediction API",
    description=(
        "Research prototype API for the HR Intelligent Dashboard. "
        "Returns a model score and a threshold-based classification."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# CORS is mainly relevant if a browser calls this API directly.
# In the intended architecture, Spring Boot should call FastAPI server-to-server.
allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "HR_ALLOWED_ORIGINS",
        "http://localhost:3000,http://localhost:5173,http://localhost:8080",
    ).split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)

from api.v2 import router as v2_router  # route /predict-v2 (modèle v2)
app.include_router(v2_router)

@app.get("/", tags=["General"])
def root():
    return {
        "service": "HR Attrition Prediction API",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health", tags=["General"])
def health(request: Request):
    model_loaded = hasattr(request.app.state, "model")
    return {
        "status": "ready" if model_loaded else "not_ready",
        "model_loaded": model_loaded,
        "model_name": getattr(request.app.state, "model_name", None),
    }


@app.get("/model-info", tags=["Model"])
def model_info(request: Request):
    if not hasattr(request.app.state, "model"):
        raise HTTPException(status_code=503, detail="Model is not loaded.")
    return {
        "model_name": request.app.state.model_name,
        "features": request.app.state.features,
        "threshold": request.app.state.threshold,
        "target_mapping": {"No": 0, "Yes": 1},
        "purpose": "Experimental decision-support analysis only.",
    }


@app.post("/predict", response_model=AttritionResponse, tags=["Prediction"])
def predict(payload: AttritionRequest, request: Request):
    if not hasattr(request.app.state, "model"):
        raise HTTPException(status_code=503, detail="Model is not loaded.")

    # Preserve the exact column order used during model training.
    input_values = {
        model_feature: getattr(payload, api_field)
        for model_feature, api_field in API_TO_MODEL_FIELDS.items()
    }
    input_df = pd.DataFrame(
        [input_values],
        columns=request.app.state.features,
    )

    model = request.app.state.model
    try:
        probabilities = model.predict_proba(input_df)[0]
        class_labels = list(model.classes_)
        positive_index = class_labels.index(1)
        score = float(probabilities[positive_index])
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {exc}",
        ) from exc

    threshold = request.app.state.threshold
    prediction = "Yes" if score >= threshold else "No"

    if prediction == "Yes":
        explanation = (
            "The model score is at or above the selected threshold. "
            "This is a model classification, not a confirmed future event."
        )
    else:
        explanation = (
            "The model score is below the selected threshold. "
            "This does not guarantee that the employee will remain."
        )

    return AttritionResponse(
        model_name=request.app.state.model_name,
        attrition_score=round(score, 6),
        threshold=threshold,
        prediction=prediction,
        explanation=explanation,
        disclaimer=(
            "Experimental research output. Not a calibrated individual risk estimate "
            "and not for automated employment decisions. Use only for aggregate, "
            "supportive analysis with human review."
        ),
    )
