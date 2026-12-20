"""Chargement des données du dashboard (créées par data-prep/prepare_dashboard_data.py).
Le fichier est relu automatiquement dès qu'il change : pas besoin de redémarrer l'API."""
from functools import lru_cache

import pandas as pd
from fastapi import HTTPException

from config import DATA_FILE


@lru_cache(maxsize=2)
def _read(mtime_ns: int) -> pd.DataFrame:
    return pd.read_csv(DATA_FILE)


def load_employees() -> pd.DataFrame:
    if not DATA_FILE.is_file():
        raise HTTPException(
            status_code=503,
            detail="Données introuvables. Lancez : python data-prep/prepare_dashboard_data.py",
        )
    return _read(DATA_FILE.stat().st_mtime_ns)
