"""Tests de l'API de la plateforme (api/main.py)."""
import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")

from fastapi.testclient import TestClient  # noqa: E402

from api.main import app  # noqa: E402

client = TestClient(app)


def test_meta():
    m = client.get("/api/meta").json()
    assert m["dataset"]["n_test"] == 1409
    assert {p["model"] for p in m["performance"]} == {"logreg", "foret", "arbre"}
    assert 0.05 <= m["threshold"] <= 0.95


def test_exemples_ordonnes():
    ex = {e["key"]: e for e in client.get("/api/examples?model=logreg&threshold=0.37").json()}
    assert ex["high"]["score"] > ex["edge"]["score"] > ex["loyal"]["score"]


@pytest.mark.parametrize("model", ["logreg", "foret", "arbre"])
def test_prediction(model, exemple_client):
    customer = exemple_client.iloc[0].to_dict()
    r = client.post("/api/predict", json={"model": model, "threshold": 0.37, "customer": customer})
    assert r.status_code == 200
    body = r.json()
    assert 0 <= body["score"] <= 1
    assert body["alert"] == (body["score"] >= 0.37)
    assert body["contributions"] and body["actions"]


def test_coherence_services(exemple_client):
    """Sans internet, les options internet sont forcées à « No internet service »."""
    customer = exemple_client.iloc[0].to_dict() | {"InternetService": "No", "OnlineSecurity": "Yes"}
    body = client.post("/api/predict", json={"customer": customer}).json()
    assert body["customer"]["OnlineSecurity"] == "No internet service"


def test_client_invalide_refuse(exemple_client):
    customer = exemple_client.iloc[0].to_dict() | {"Contract": "Three year"}
    assert client.post("/api/predict", json={"customer": customer}).status_code == 422


def test_portefeuille_coherent():
    pf = client.get("/api/portfolio?model=logreg&threshold=0.37&ratio=5").json()
    c = pf["confusion"]
    assert c["vp"] + c["fp"] + c["fn"] + c["vn"] == pf["n"] == 1409
    assert pf["contacted"] == c["vp"] + c["fp"] == len(pf["customers"])
    scores = [x["score"] for x in pf["customers"]]
    assert scores == sorted(scores, reverse=True)
    assert pf["cost"] < pf["cost_nothing"]


def test_client_par_index():
    assert client.get("/api/customers/0").status_code == 200
    assert client.get("/api/customers/99999").status_code == 404
