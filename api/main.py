"""API de la plateforme Churn Radar (FastAPI).

Sert les prédictions des modèles sauvegardés et, en production, l'interface React compilée (web/dist).

Lancer depuis la racine du dépôt :
    uvicorn api.main:app --reload            # développement (l'interface tourne avec `npm run dev`)
    uvicorn api.main:app --port 8000         # production, après `npm run build` dans web/
"""
from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path
from typing import Literal

import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sklearn.metrics import f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from churn import business, scoring  # noqa: E402
from churn.features import RAW_COLUMNS, prepare_customers  # noqa: E402

DATA_FILE = ROOT / "notebooks" / "outputs" / "telco_clean_features.csv"
FIGURES_DIR = scoring.REPORTS_DIR / "figures"
WEB_DIST = ROOT / "web" / "dist"
SEED = 42

MODELS = {
    "logreg": {"name": "Régression logistique", "short": "Logistique", "file": "logreg_optimisee.joblib",
               "final": True},
    "foret": {"name": "Forêt aléatoire", "short": "Forêt", "file": "foret_optimisee.joblib", "final": False},
    "arbre": {"name": "Arbre de décision", "short": "Arbre", "file": "arbre_optimise.joblib", "final": False},
}
ModelId = Literal["logreg", "foret", "arbre"]

FIGURES = [
    ("eval_roc_pr.png", "Courbes ROC et précision-rappel",
     "Capacité des trois modèles à classer les clients qui partent devant ceux qui restent."),
    ("eval_matrices_confusion.png", "Matrices de confusion",
     "Répartition des bonnes et mauvaises décisions sur le jeu de test."),
    ("eval_cout_seuil.png", "Coût selon le seuil",
     "Le seuil de 0,37 minimise le coût quand un départ coûte 5 fois un contact inutile."),
    ("eval_coefficients_logreg.png", "Coefficients de la régression logistique",
     "Les variables qui augmentent ou réduisent le risque de départ."),
    ("eval_importance_permutation.png", "Importance par permutation",
     "Perte de performance quand on brouille chaque variable."),
    ("eval_calibration.png", "Calibration",
     "Le score classe bien les clients mais surestime la probabilité réelle de départ."),
]


# ---------------------------------------------------------------------------
# Données et modèles (chargés une seule fois)
# ---------------------------------------------------------------------------
@lru_cache
def test_set() -> tuple[pd.DataFrame, np.ndarray, np.ndarray]:
    """Jeu de test des parties 3 à 5 : 1 409 clients (découpage 80/20 stratifié, graine 42)."""
    df = pd.read_csv(DATA_FILE)
    X = df.drop(columns=["Churn", "customerID"])
    _, X_test, _, y_test, _, ids = train_test_split(
        X, df["Churn"], df["customerID"], test_size=0.20, stratify=df["Churn"], random_state=SEED)
    return X_test.reset_index(drop=True), y_test.to_numpy().astype(int), ids.to_numpy()


@lru_cache
def model(model_id: str):
    return scoring.load_model(scoring.MODELS_DIR / MODELS[model_id]["file"])


@lru_cache
def test_scores(model_id: str) -> np.ndarray:
    return scoring.score_customers(model(model_id), test_set()[0])


@lru_cache
def explainer() -> scoring.Explainer:
    return scoring.Explainer.load(model("logreg"))


@lru_cache
def default_threshold() -> float:
    return scoring.load_threshold()


# ---------------------------------------------------------------------------
# Schémas
# ---------------------------------------------------------------------------
YesNo = Literal["No", "Yes"]
NetOption = Literal["No", "Yes", "No internet service"]


class Customer(BaseModel):
    gender: Literal["Female", "Male"]
    SeniorCitizen: YesNo
    Partner: YesNo
    Dependents: YesNo
    tenure: int = Field(ge=0, le=72)
    PhoneService: YesNo
    MultipleLines: Literal["No", "Yes", "No phone service"]
    InternetService: Literal["DSL", "Fiber optic", "No"]
    OnlineSecurity: NetOption
    OnlineBackup: NetOption
    DeviceProtection: NetOption
    TechSupport: NetOption
    StreamingTV: NetOption
    StreamingMovies: NetOption
    Contract: Literal["Month-to-month", "One year", "Two year"]
    PaperlessBilling: YesNo
    PaymentMethod: Literal["Electronic check", "Mailed check", "Bank transfer (automatic)",
                           "Credit card (automatic)"]
    MonthlyCharges: float = Field(ge=0, le=200)
    TotalCharges: float = Field(ge=0, le=20000)

    def consistent(self) -> "Customer":
        """Services dépendants cohérents : pas d'option internet sans internet, etc."""
        d = self.model_dump()
        if d["InternetService"] == "No":
            for col in ("OnlineSecurity", "OnlineBackup", "DeviceProtection", "TechSupport",
                        "StreamingTV", "StreamingMovies"):
                d[col] = "No internet service"
        else:
            for col in ("OnlineSecurity", "OnlineBackup", "DeviceProtection", "TechSupport",
                        "StreamingTV", "StreamingMovies"):
                if d[col] == "No internet service":
                    d[col] = "No"
        if d["PhoneService"] == "No":
            d["MultipleLines"] = "No phone service"
        elif d["MultipleLines"] == "No phone service":
            d["MultipleLines"] = "No"
        return Customer(**d)


class PredictRequest(BaseModel):
    model: ModelId = "logreg"
    threshold: float = Field(default=0.37, ge=0.05, le=0.95)
    customer: Customer


# ---------------------------------------------------------------------------
# Application
# ---------------------------------------------------------------------------
app = FastAPI(title="Churn Radar API", version="2.0.0", docs_url="/api/docs", openapi_url="/api/openapi.json")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
                   allow_methods=["*"], allow_headers=["*"])


def _customer_row(i: int) -> dict:
    X, y, ids = test_set()
    raw = X.iloc[i][RAW_COLUMNS].to_dict()
    raw["tenure"] = int(raw["tenure"])
    raw["MonthlyCharges"] = float(raw["MonthlyCharges"])
    raw["TotalCharges"] = float(raw["TotalCharges"])
    return {"index": i, "id": str(ids[i]), "churned": bool(y[i]), "customer": raw}


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/api/meta")
def meta() -> dict:
    X, y, _ = test_set()
    perf = pd.read_csv(scoring.REPORTS_DIR / "evaluation_test_seuil_05.csv", index_col=0)
    by_name = {v["name"]: k for k, v in MODELS.items()}
    performance = [{"model": by_name.get(name, name), **{k: round(float(v), 4) for k, v in row.items()}}
                   for name, row in perf.iterrows()]
    return {
        "models": [{"id": k, **{f: v[f] for f in ("name", "short", "final")}} for k, v in MODELS.items()],
        "threshold": default_threshold(),
        "ratio": 5.0,
        "dataset": {"n_test": int(len(y)), "n_churn": int(y.sum()), "churn_rate": float(y.mean()),
                    "n_train": 5634, "monthly_revenue": float(X["MonthlyCharges"].sum())},
        "performance": performance,
        "figures": [{"file": f, "title": t, "caption": c} for f, t, c in FIGURES if (FIGURES_DIR / f).exists()],
    }


@app.get("/api/examples")
def examples(model_id: ModelId = Query("logreg", alias="model"),
             threshold: float = Query(0.37, ge=0.05, le=0.95)) -> list[dict]:
    p = test_scores(model_id)
    picks = [("high", "Haut risque", int(np.argmax(p))),
             ("edge", "À la limite", int(np.argmin(np.abs(p - threshold)))),
             ("loyal", "Client fidèle", int(np.argmin(p)))]
    return [{"key": k, "label": lab, "score": float(p[i]), **_customer_row(i)} for k, lab, i in picks]


@app.get("/api/customers")
def search_customers(q: str = Query("", max_length=40), limit: int = Query(8, ge=1, le=50)) -> list[dict]:
    _, y, ids = test_set()
    q = q.strip().upper()
    hits = [i for i, cid in enumerate(ids) if q in str(cid).upper()][:limit]
    return [{"index": i, "id": str(ids[i]), "churned": bool(y[i])} for i in hits]


@app.get("/api/customers/{index}")
def get_customer(index: int) -> dict:
    if not 0 <= index < len(test_set()[1]):
        raise HTTPException(404, "Client introuvable")
    return _customer_row(index)


@app.post("/api/predict")
def predict(req: PredictRequest) -> dict:
    customer = req.customer.consistent()
    raw = pd.DataFrame([customer.model_dump()])
    features = prepare_customers(raw)
    score = float(scoring.score_customers(model(req.model), features)[0])
    level = scoring.risk_level(score, req.threshold)

    # Explication et actions : toujours calculées avec le modèle final (régression logistique)
    contrib = explainer().contributions(features)
    actions = scoring.recommend_actions(features, contrib)
    top = contrib.reindex(contrib["effet"].abs().sort_values(ascending=False).index).head(8)
    return {
        "score": score,
        "alert": score >= req.threshold,
        "threshold": req.threshold,
        "level": {"name": level.name, "color": level.color, "message": level.message},
        "customer": customer.model_dump(),
        "contributions": [{"feature": f, "variable": r["variable"], "value": r["valeur"].replace(" €", " $"),
                           "effect": round(float(r["effet"]), 4)} for f, r in top.iterrows()],
        "actions": [{"title": a.title, "detail": a.detail} for a in actions],
        "levers": scoring.simulate_levers(model(req.model), raw),
    }


@app.get("/api/portfolio")
def portfolio(model_id: ModelId = Query("logreg", alias="model"),
              threshold: float = Query(0.37, ge=0.05, le=0.95),
              ratio: float = Query(5.0, ge=1, le=30)) -> dict:
    X, y, ids = test_set()
    p = test_scores(model_id)
    pred = (p >= threshold).astype(int)
    c = business.confusion_counts(y, p, threshold)
    curve = business.cost_curve(y, p, ratio)

    # Distribution des scores par classe réelle (20 intervalles)
    bins = np.linspace(0, 1, 21)
    stay, _ = np.histogram(p[y == 0], bins=bins)
    churn, _ = np.histogram(p[y == 1], bins=bins)

    order = np.argsort(-p)
    flagged = [int(i) for i in order if pred[i] == 1]
    customers = [{
        "index": i, "id": str(ids[i]), "score": round(float(p[i]), 4), "churned": bool(y[i]),
        "tenure": int(X.at[i, "tenure"]), "contract": X.at[i, "Contract"],
        "internet": X.at[i, "InternetService"], "payment": X.at[i, "PaymentMethod"],
        "monthly": float(X.at[i, "MonthlyCharges"]),
    } for i in flagged]

    return {
        "n": int(len(y)), "n_churn": int(y.sum()), "contacted": int(pred.sum()),
        "confusion": c,
        "recall": float(recall_score(y, pred, zero_division=0)),
        "precision": float(precision_score(y, pred, zero_division=0)),
        "f1": float(f1_score(y, pred, zero_division=0)),
        "cost": business.mean_cost(y, p, threshold, ratio),
        "cost_nothing": float(ratio * y.sum() / len(y)),
        "optimal_threshold": business.optimal_threshold(y, p, ratio),
        "monthly_at_risk": float(X["MonthlyCharges"].to_numpy()[pred == 1].sum()),
        "cost_curve": [{"threshold": round(float(t), 2), "cost": round(float(v), 4)}
                       for t, v in zip(curve["seuil"], curve["cout"])],
        "histogram": [{"from": round(float(bins[k]), 2), "to": round(float(bins[k + 1]), 2),
                       "stay": int(stay[k]), "churn": int(churn[k])} for k in range(len(stay))],
        "customers": customers,
    }


# ---------------------------------------------------------------------------
# Fichiers statiques : figures du rapport et interface compilée
# ---------------------------------------------------------------------------
if FIGURES_DIR.exists():
    app.mount("/figures", StaticFiles(directory=FIGURES_DIR), name="figures")

if WEB_DIST.exists():
    app.mount("/assets", StaticFiles(directory=WEB_DIST / "assets"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    def spa(path: str):
        """Toute route hors /api renvoie l'interface (navigation gérée côté navigateur)."""
        if path.startswith("api/"):
            raise HTTPException(404)
        file = WEB_DIST / path
        if path and file.is_file() and WEB_DIST in file.resolve().parents:
            return FileResponse(file)
        return FileResponse(WEB_DIST / "index.html")
