"""Chargement unique des données du dashboard (créées par data-prep/prepare_dashboard_data.py)."""
from functools import lru_cache

import pandas as pd
from fastapi import HTTPException

from config import DATA_FILE


@lru_cache(maxsize=1)
def load_employees() -> pd.DataFrame:
    if not DATA_FILE.is_file():
        raise HTTPException(
            status_code=503,
            detail="Données introuvables. Lancez : python data-prep/prepare_dashboard_data.py",
        )
    return pd.read_csv(DATA_FILE)
