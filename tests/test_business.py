import numpy as np

from churn import business, data, scoring


def test_comptes_de_confusion():
    y = np.array([1, 1, 0, 0, 0])
    s = np.array([0.9, 0.2, 0.6, 0.1, 0.3])
    assert business.confusion_counts(y, s, 0.5) == {"vp": 1, "fp": 1, "fn": 1, "vn": 2}


def test_cout_moyen():
    y = np.array([1, 1, 0, 0, 0]); s = np.array([0.9, 0.2, 0.6, 0.1, 0.3])
    assert business.mean_cost(y, s, 0.5, ratio=5) == (5 * 1 + 1) / 5


def test_seuil_optimal_baisse_quand_le_depart_coute_plus_cher():
    rng = np.random.default_rng(0)
    y = rng.integers(0, 2, 2000)
    s = np.clip(0.35 * y + rng.normal(0.35, 0.2, 2000), 0, 1)
    assert business.optimal_threshold(y, s, ratio=10) < business.optimal_threshold(y, s, ratio=1)


def test_seuil_de_la_partie_5_retrouve(model, split):
    """Sur les prédictions out-of-fold le seuil est 0,37 ; sur le test il reste du même ordre."""
    _, test = split
    s = scoring.score_customers(model, data.model_inputs(test))
    assert 0.25 <= business.optimal_threshold(test["Churn"].to_numpy(), s, ratio=5) <= 0.50


def test_bilan_de_campagne():
    y = np.array([1, 1, 1, 0, 0, 0, 0, 0]); s = np.array([0.9, 0.8, 0.1, 0.7, 0.2, 0.2, 0.1, 0.1])
    r = business.campaign_value(y, s, 0.5, client_value=1000, contact_cost=50, success_rate=0.5)
    assert r["contactes"] == 3 and r["clients_sauves"] == 1.0
    assert r["gain"] == 1000 and r["cout"] == 150 and r["benefice_net"] == 850
