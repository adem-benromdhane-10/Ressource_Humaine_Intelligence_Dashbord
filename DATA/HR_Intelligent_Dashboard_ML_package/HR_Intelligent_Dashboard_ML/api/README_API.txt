HR ATTRITION PREDICTION API
===========================

PREREQUISITES
-------------
Run 02_model_training.py successfully first. It must create:
  outputs/models/selected_model.joblib
  outputs/reports/model_metadata.json

Keep these artifacts in the same DATA folder structure produced by the ML package.
Do not load joblib files from untrusted sources. The model file must be the one
created by your own training script and kept under your control.

INSTALL
-------
Open the VS Code terminal in the DATA folder (the folder containing config.py):

  python -m pip install -r api/requirements-api.txt

RUN LOCALLY
-----------
From the DATA folder:

  python -m uvicorn api.main:app --host 127.0.0.1 --port 8000 --reload

OPEN API DOCUMENTATION
----------------------
  http://127.0.0.1:8000/docs

CHECK SERVICE
-------------
  GET http://127.0.0.1:8000/health
  GET http://127.0.0.1:8000/model-info

PREDICTION
----------
  POST http://127.0.0.1:8000/predict

JSON body must contain all 13 features:
{
  "daily_rate": 1102,
  "monthly_income": 5993,
  "hourly_rate": 94,
  "performance_rating": 3,
  "environment_satisfaction": 2,
  "job_satisfaction": 4,
  "job_involvement": 3,
  "relationship_satisfaction": 1,
  "total_working_years": 8,
  "years_since_last_promotion": 0,
  "num_companies_worked": 8,
  "years_in_current_role": 4,
  "job_level_numeric": 2
}

The example is based on a row previously shown in the conversation and is provided
only to test the local API. Do not interpret the result as an employee decision.

IMPORTANT
---------
- This is a local development service, not a production-secured endpoint.
- Do not expose it to the public internet as-is.
- Add authentication, authorization, HTTPS, request logging controls and privacy
  safeguards before deployment.
- Spring Boot should call FastAPI server-to-server. Browser CORS settings are only
  for local development convenience.
- Keep employee identifiers and names out of the model request; the model uses
  only the 13 input features.
- The returned attrition_score is the model's score from predict_proba. It may not
  be calibrated as a real-world probability.
- Do not use predictions to punish, rank, dismiss, or make automated employment
  decisions about individual employees.
