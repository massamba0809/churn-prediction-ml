import numpy as np
from sklearn.metrics import f1_score, roc_auc_score

from churn import data, features, scoring


def test_reproduit_les_resultats_de_la_partie_5(model, split):
    """Test de bout en bout : fichier brut -> variables -> modèle -> métriques du rapport."""
    _, test = split
    proba = scoring.score_customers(model, data.model_inputs(test))
    y = test["Churn"].to_numpy()
    assert round(roc_auc_score(y, proba), 3) == 0.846
    assert round(f1_score(y, proba >= 0.5), 3) == 0.629


def test_seuil_de_la_partie_5():
    assert scoring.load_threshold() == 0.37


def test_niveaux_de_risque_ordonnes():
    t = 0.37
    noms = [scoring.risk_level(s, t).name for s in (0.05, 0.30, 0.50, 0.90)]
    assert noms == ["Faible", "Modéré", "Élevé", "Critique"]


def test_client_a_risque_score_plus_haut_qu_un_client_stable(model, exemple_client):
    risque = scoring.score_customers(model, features.prepare_customers(exemple_client))[0]
    stable = exemple_client.assign(tenure=60, Contract="Two year", TotalCharges=4200.0,
                                   PaymentMethod="Bank transfer (automatic)", InternetService="DSL",
                                   OnlineSecurity="Yes", TechSupport="Yes", Partner="Yes")
    calme = scoring.score_customers(model, features.prepare_customers(stable))[0]
    assert risque > 0.5 > 0.2 > calme


def test_explication_somme_des_contributions(model, split, exemple_client):
    train, _ = split
    explainer = scoring.Explainer.from_reference_data(model, data.model_inputs(train))
    x = features.prepare_customers(exemple_client)
    contrib = explainer.contributions(x)
    logit_client = model.decision_function(x)[0]
    logit_moyen = explainer.coef @ explainer.reference_mean + explainer.clf.intercept_[0]
    assert np.isclose(contrib["effet"].sum(), logit_client - logit_moyen)
    assert set(contrib.index) <= set(x.columns)          # regroupé par variable d'origine


def test_actions_pour_un_client_a_risque(model, split, exemple_client):
    train, _ = split
    explainer = scoring.Explainer.from_reference_data(model, data.model_inputs(train))
    x = features.prepare_customers(exemple_client)
    actions = scoring.recommend_actions(x, explainer.contributions(x))
    assert 1 <= len(actions) <= 3
    assert all(a.title and a.detail for a in actions)


def test_pas_d_action_pour_un_client_stable(model, split, exemple_client):
    train, _ = split
    explainer = scoring.Explainer.from_reference_data(model, data.model_inputs(train))
    stable = exemple_client.assign(tenure=60, Contract="Two year", TotalCharges=4200.0,
                                   PaymentMethod="Bank transfer (automatic)", InternetService="DSL",
                                   OnlineSecurity="Yes", TechSupport="Yes")
    x = features.prepare_customers(stable)
    assert scoring.recommend_actions(x, explainer.contributions(x)) == []


def test_reference_enregistree_equivalente_au_calcul(model, split, exemple_client):
    """models/reference_means.csv donne les mêmes explications que la moyenne recalculée sur le train."""
    train, _ = split
    direct = scoring.Explainer.from_reference_data(model, data.model_inputs(train))
    charge = scoring.Explainer.load(model)
    x = features.prepare_customers(exemple_client)
    np.testing.assert_allclose(direct.contributions(x)["effet"].sort_index(),
                               charge.contributions(x)["effet"].sort_index(), atol=1e-8)


def test_resume_de_performance():
    perf = scoring.performance_summary()
    assert round(perf["roc_auc"], 3) == 0.846 and round(perf["recall"], 3) == 0.888


def test_leviers_reduisent_le_risque_d_un_client_a_risque(model, exemple_client):
    leviers = scoring.simulate_levers(model, exemple_client)
    assert len(leviers) == 3
    assert all(l["apres"] < l["avant"] for l in leviers)
    assert leviers == sorted(leviers, key=lambda l: l["gain"], reverse=True)


def test_aucun_levier_pour_un_client_deja_engage(model, exemple_client):
    engage = exemple_client.assign(Contract="Two year", PaymentMethod="Bank transfer (automatic)",
                                   OnlineSecurity="Yes", TechSupport="Yes")
    assert scoring.simulate_levers(model, engage) == []
