"""Nettoyage et création des variables (reprend à l'identique le notebook de la partie 3).

Un client « brut » est décrit par les 19 colonnes du fichier Telco ; ``prepare_customers``
renvoie les 43 colonnes attendues par les modèles sauvegardés.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

# Colonnes d'un client brut (hors identifiant et cible)
RAW_COLUMNS = [
    "gender", "SeniorCitizen", "Partner", "Dependents", "tenure", "PhoneService",
    "MultipleLines", "InternetService", "OnlineSecurity", "OnlineBackup", "DeviceProtection",
    "TechSupport", "StreamingTV", "StreamingMovies", "Contract", "PaperlessBilling",
    "PaymentMethod", "MonthlyCharges", "TotalCharges",
]

CONTRACTS = ["Month-to-month", "One year", "Two year"]
PAYMENT_METHODS = ["Electronic check", "Mailed check", "Bank transfer (automatic)", "Credit card (automatic)"]
INTERNET_SERVICES = ["DSL", "Fiber optic", "No"]


def clean_raw(data: pd.DataFrame) -> pd.DataFrame:
    """Nettoyage de la partie 3 : ``TotalCharges`` en numérique (vide = 0) et ``SeniorCitizen`` en Yes/No."""
    d = data.copy()
    d.columns = [c.strip() for c in d.columns]
    d["TotalCharges"] = pd.to_numeric(d["TotalCharges"], errors="coerce").fillna(0)
    if pd.api.types.is_numeric_dtype(d["SeniorCitizen"]):
        d["SeniorCitizen"] = d["SeniorCitizen"].map({0: "No", 1: "Yes"})
    return d


def build_features(data: pd.DataFrame) -> pd.DataFrame:
    """Variables dérivées de la partie 3 (copie fidèle de la fonction du notebook 03)."""
    d = data.copy()

    # Ancienneté
    d["tenure_group"] = pd.cut(
        d["tenure"], bins=[-1, 6, 12, 24, 48, 72],
        labels=["0-6m", "7-12m", "13-24m", "25-48m", "49-72m"]).astype(str)
    d["is_new_customer"] = (d["tenure"] <= 6).astype(int)
    d["tenure_years"] = d["tenure"] / 12

    # Services souscrits
    d["has_internet"] = (d["InternetService"] != "No").astype(int)
    d["has_phone"] = (d["PhoneService"] == "Yes").astype(int)
    security_cols = ["OnlineSecurity", "OnlineBackup", "DeviceProtection", "TechSupport"]
    streaming_cols = ["StreamingTV", "StreamingMovies"]
    d["n_security_services"] = (d[security_cols] == "Yes").sum(axis=1)
    d["n_streaming_services"] = (d[streaming_cols] == "Yes").sum(axis=1)
    d["n_services_total"] = (
        d["n_security_services"] + d["n_streaming_services"]
        + d["has_internet"] + d["has_phone"] + (d["MultipleLines"] == "Yes").astype(int))
    d["has_protection_bundle"] = ((d["OnlineSecurity"] == "Yes") & (d["TechSupport"] == "Yes")).astype(int)
    d["internet_no_protection"] = ((d["has_internet"] == 1) & (d["n_security_services"] == 0)).astype(int)

    # Facturation
    d["avg_monthly_spend"] = np.where(d["tenure"] > 0, d["TotalCharges"] / d["tenure"], d["MonthlyCharges"])
    d["charge_delta"] = d["MonthlyCharges"] - d["avg_monthly_spend"]
    d["charge_ratio"] = d["MonthlyCharges"] / d["avg_monthly_spend"].replace(0, np.nan)
    d["charge_per_service"] = d["MonthlyCharges"] / d["n_services_total"].clip(lower=1)
    d["log_total_charges"] = np.log1p(d["TotalCharges"])

    # Contrat et paiement
    d["is_month_to_month"] = (d["Contract"] == "Month-to-month").astype(int)
    d["contract_length_m"] = d["Contract"].map({"Month-to-month": 1, "One year": 12, "Two year": 24})
    d["auto_payment"] = d["PaymentMethod"].str.contains("automatic").astype(int)
    d["is_electronic_check"] = (d["PaymentMethod"] == "Electronic check").astype(int)

    # Profil et interactions à risque
    d["has_family"] = ((d["Partner"] == "Yes") | (d["Dependents"] == "Yes")).astype(int)
    d["is_alone"] = ((d["Partner"] == "No") & (d["Dependents"] == "No")).astype(int)
    d["fiber_month_to_month"] = ((d["InternetService"] == "Fiber optic") & (d["is_month_to_month"] == 1)).astype(int)
    d["new_and_mtm"] = ((d["is_new_customer"] == 1) & (d["is_month_to_month"] == 1)).astype(int)
    d["senior_alone"] = ((d["SeniorCitizen"] == "Yes") & (d["is_alone"] == 1)).astype(int)
    return d


def validate_raw(data: pd.DataFrame) -> list[str]:
    """Renvoie la liste des problèmes d'un fichier client (vide si le fichier est exploitable)."""
    problems = []
    missing = [c for c in RAW_COLUMNS if c not in [x.strip() for x in data.columns]]
    if missing:
        problems.append("Colonnes manquantes : " + ", ".join(missing))
        return problems
    d = clean_raw(data)
    if d.empty:
        problems.append("Le fichier ne contient aucun client.")
    for col, allowed in [("Contract", CONTRACTS), ("PaymentMethod", PAYMENT_METHODS),
                         ("InternetService", INTERNET_SERVICES)]:
        bad = sorted(set(d[col].dropna()) - set(allowed))
        if bad:
            problems.append(f"Valeurs inconnues dans « {col} » : {', '.join(map(str, bad[:5]))}")
    for col in ["tenure", "MonthlyCharges"]:
        if pd.to_numeric(d[col], errors="coerce").isna().any():
            problems.append(f"Valeurs non numériques ou vides dans « {col} ».")
    return problems


def prepare_customers(data: pd.DataFrame) -> pd.DataFrame:
    """Client(s) brut(s) -> 43 colonnes attendues par les modèles (sans identifiant ni cible)."""
    d = build_features(clean_raw(data))
    return d.drop(columns=[c for c in ("customerID", "Churn") if c in d.columns])
