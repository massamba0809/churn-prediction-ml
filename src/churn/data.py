"""Données de démonstration : reconstitue le jeu de test de la partie 3 à partir du fichier brut."""
from __future__ import annotations

import pandas as pd
from sklearn.model_selection import train_test_split

from .features import build_features, clean_raw
from .scoring import ROOT

RAW_FILE = ROOT / "data" / "raw" / "telco_customer_churn.csv"
SEED = 42


def raw_data_available() -> bool:
    return RAW_FILE.exists()


def load_clean() -> pd.DataFrame:
    """Données nettoyées avec variables dérivées, cible ``Churn`` en 0/1 (identique à la partie 3)."""
    df = clean_raw(pd.read_csv(RAW_FILE))
    df["Churn"] = df["Churn"].map({"No": 0, "Yes": 1}).astype("int8")
    return build_features(df.drop_duplicates(subset="customerID").reset_index(drop=True))


def split_train_test(df: pd.DataFrame | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Même découpage que les parties 3 à 5 (80/20 stratifié, graine 42)."""
    df = load_clean() if df is None else df
    train, test = train_test_split(df, test_size=0.20, stratify=df["Churn"], random_state=SEED)
    return train, test


def model_inputs(df: pd.DataFrame) -> pd.DataFrame:
    return df.drop(columns=["customerID", "Churn"])
