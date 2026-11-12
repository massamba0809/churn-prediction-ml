import pandas as pd
import pytest

from churn import data, scoring


@pytest.fixture(scope="session")
def clean():
    if not data.raw_data_available():
        pytest.skip("data/raw/telco_customer_churn.csv absent")
    return data.load_clean()


@pytest.fixture(scope="session")
def split(clean):
    return data.split_train_test(clean)


@pytest.fixture(scope="session")
def model():
    return scoring.load_model()


@pytest.fixture()
def exemple_client() -> pd.DataFrame:
    """Un client à risque : récent, contrat mensuel, fibre, chèque électronique, sans protection."""
    return pd.DataFrame([{
        "gender": "Female", "SeniorCitizen": "No", "Partner": "No", "Dependents": "No", "tenure": 2,
        "PhoneService": "Yes", "MultipleLines": "No", "InternetService": "Fiber optic",
        "OnlineSecurity": "No", "OnlineBackup": "No", "DeviceProtection": "No", "TechSupport": "No",
        "StreamingTV": "No", "StreamingMovies": "No", "Contract": "Month-to-month",
        "PaperlessBilling": "Yes", "PaymentMethod": "Electronic check",
        "MonthlyCharges": 70.0, "TotalCharges": 140.0}])
