import numpy as np
import pandas as pd

from churn import features


def test_variables_identiques_a_la_partie_3(clean):
    """Le code de src/ reproduit exactement le fichier produit par le notebook 03."""
    reference = pd.read_csv("notebooks/outputs/telco_clean_features.csv")
    assert list(clean.columns) == list(reference.columns)
    for col in clean.columns:
        if pd.api.types.is_numeric_dtype(reference[col]):
            np.testing.assert_allclose(clean[col].astype(float), reference[col].astype(float), err_msg=col)
        else:
            assert (clean[col].astype(str) == reference[col].astype(str)).all(), col


def test_decoupage_identique_a_la_partie_3(split):
    _, test = split
    ref = pd.read_csv("notebooks/outputs/test_processed.csv", usecols=["customerID"])
    assert set(test["customerID"]) == set(ref["customerID"])
    assert len(test) == 1409


def test_un_client_brut_donne_43_colonnes(exemple_client):
    prepared = features.prepare_customers(exemple_client)
    assert prepared.shape == (1, 43)
    assert prepared.loc[0, "tenure_group"] == "0-6m"
    assert prepared.loc[0, "fiber_month_to_month"] == 1
    assert prepared.loc[0, "n_security_services"] == 0


def test_total_charges_vide_devient_zero(exemple_client):
    exemple_client["tenure"] = 0
    exemple_client["TotalCharges"] = " "
    prepared = features.prepare_customers(exemple_client)
    assert prepared.loc[0, "TotalCharges"] == 0
    assert prepared.loc[0, "avg_monthly_spend"] == 70.0


def test_validation_detecte_les_colonnes_manquantes(exemple_client):
    assert features.validate_raw(exemple_client) == []
    assert "Colonnes manquantes" in features.validate_raw(exemple_client.drop(columns=["Contract"]))[0]


def test_validation_detecte_les_valeurs_inconnues(exemple_client):
    exemple_client["Contract"] = "Trois ans"
    assert any("Contract" in p for p in features.validate_raw(exemple_client))
