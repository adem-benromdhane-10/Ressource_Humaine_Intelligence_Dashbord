"""Chemins et réglages de l'API web (hr-api)."""
import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = Path(os.getenv("HR_DATA_FILE", REPO_ROOT / "DATA" / "web" / "employees_web.csv"))
MODEL_DIR = Path(os.getenv("HR_V2_MODEL_DIR", REPO_ROOT / "ml-v2" / "models"))

# Adresses autorisées à appeler l'API depuis un navigateur (React/Vite = 5173)
ALLOWED_ORIGINS = [
    o.strip()
    for o in os.getenv("HR_ALLOWED_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",")
    if o.strip()
]