"""Chemins et réglages de l'API web (hr-api)."""
import os
import secrets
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


# --- Authentification -------------------------------------------------------------
HR_API_DIR = Path(__file__).resolve().parent
DB_PATH = Path(os.getenv("HR_DB_PATH", HR_API_DIR / "hr_users.db"))
TOKEN_MINUTES = int(os.getenv("HR_TOKEN_MINUTES", "480"))  # durée d'une session : 8 h


def _load_jwt_secret() -> str:
    """Clé de signature des jetons : variable d'environnement, sinon fichier local (non versionné)."""
    env = os.getenv("HR_JWT_SECRET")
    if env:
        return env
    f = HR_API_DIR / ".jwt_secret"
    if not f.exists():
        f.write_text(secrets.token_hex(32), encoding="utf-8")
    return f.read_text(encoding="utf-8").strip()


JWT_SECRET = _load_jwt_secret()
