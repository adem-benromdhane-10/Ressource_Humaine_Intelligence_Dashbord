"""
API web du projet RH : dashboard + prédiction ML (+ authentification et chatbot ensuite).

Lancer depuis le dossier hr-api :
    python -m uvicorn main:app --reload --port 8000
Documentation interactive : http://127.0.0.1:8000/docs
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import auth
import dashboard
import predict
from config import ALLOWED_ORIGINS

app = FastAPI(
    title="HR Intelligence API",
    description="Indicateurs du dashboard RH et prédiction de départ (modèle v2).",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)

app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(predict.router)


@app.get("/", tags=["Général"])
def root():
    return {"service": "HR Intelligence API", "docs": "/docs", "health": "/health"}


@app.get("/health", tags=["Général"])
def health():
    return {"status": "ok"}
