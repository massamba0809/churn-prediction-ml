"""Chargement du modèle, calcul du score de risque et explication individuelle.

Le modèle final est la régression logistique de la partie 4 (pipeline complet, prétraitement inclus).
Ses probabilités sont gonflées par ``class_weight="balanced"`` : on parle donc d'*indice de risque*,
pas de probabilité réelle (voir docs/partie-5-evaluation.md).
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
MODELS_DIR = ROOT / "models"
REPORTS_DIR = ROOT / "reports"
MODEL_FILE = MODELS_DIR / "logreg_optimisee.joblib"
REFERENCE_FILE = MODELS_DIR / "reference_means.csv"
DEFAULT_THRESHOLD = 0.37          # seuil de la partie 5 (rapport de coûts de 5)

# Noms lisibles des variables (pour l'interface)
FEATURE_LABELS = {
    "tenure": "Ancienneté (mois)", "tenure_group": "Tranche d'ancienneté", "MonthlyCharges": "Mensualité",
    "TotalCharges": "Total facturé", "log_total_charges": "Total facturé cumulé",
    "avg_monthly_spend": "Dépense mensuelle moyenne", "charge_delta": "Évolution de la mensualité",
    "charge_ratio": "Mensualité / dépense moyenne", "charge_per_service": "Prix par service",
    "n_security_services": "Services de sécurité", "n_streaming_services": "Services de streaming",
    "n_services_total": "Nombre de services", "contract_length_m": "Durée du contrat",
    "is_new_customer": "Client récent (≤ 6 mois)", "has_protection_bundle": "Sécurité + support",
    "internet_no_protection": "Internet sans protection", "auto_payment": "Paiement automatique",
    "has_family": "Foyer (conjoint ou enfants)", "fiber_month_to_month": "Fibre sans engagement",
    "new_and_mtm": "Nouveau client sans engagement", "senior_alone": "Senior isolé",
    "gender": "Genre", "SeniorCitizen": "Senior", "Partner": "En couple", "Dependents": "Personnes à charge",
    "PhoneService": "Téléphonie", "MultipleLines": "Lignes multiples", "InternetService": "Accès internet",
    "OnlineSecurity": "Sécurité en ligne", "OnlineBackup": "Sauvegarde en ligne",
    "DeviceProtection": "Protection des appareils", "TechSupport": "Support technique",
    "StreamingTV": "Streaming TV", "StreamingMovies": "Streaming films", "Contract": "Type de contrat",
    "PaperlessBilling": "Facture dématérialisée", "PaymentMethod": "Mode de paiement",
}

VALUE_LABELS = {
    "Month-to-month": "Mensuel", "One year": "1 an", "Two year": "2 ans",
    "Electronic check": "Chèque électronique", "Mailed check": "Chèque postal",
    "Bank transfer (automatic)": "Virement automatique", "Credit card (automatic)": "Carte bancaire automatique",
    "Fiber optic": "Fibre optique", "DSL": "DSL", "No": "Non", "Yes": "Oui",
    "No internet service": "Pas d'internet", "No phone service": "Pas de téléphone",
    "Female": "Femme", "Male": "Homme",
}


BINARY_FLAGS = {"is_new_customer", "has_protection_bundle", "internet_no_protection", "auto_payment", "has_family",
                "fiber_month_to_month", "new_and_mtm", "senior_alone"}
MONEY_FEATURES = {"MonthlyCharges", "TotalCharges", "avg_monthly_spend", "charge_per_service", "charge_delta"}


def label(feature: str) -> str:
    return FEATURE_LABELS.get(feature, feature)


def value_label(value) -> str:
    return VALUE_LABELS.get(value, str(value))


@dataclass(frozen=True)
class RiskLevel:
    name: str
    color: str
    message: str


# Couleurs de la charte Orange (accessibles avec du texte noir)
RISK_LEVELS = {
    "faible": RiskLevel("Faible", "#32C832", "Client probablement fidèle."),
    "modere": RiskLevel("Modéré", "#FFD200", "À surveiller, pas d'action urgente."),
    "eleve": RiskLevel("Élevé", "#FF7900", "Action de fidélisation recommandée."),
    "critique": RiskLevel("Critique", "#CD3C14", "Risque de départ très élevé : à contacter en priorité."),
}


def load_threshold() -> float:
    """Seuil de décision enregistré par la partie 5 (0,37 par défaut)."""
    path = REPORTS_DIR / "evaluation_seuil_final.csv"
    try:
        value = pd.read_csv(path, index_col=0).loc["seuil_final_logreg", "valeur"]
        return float(round(value, 2))
    except (OSError, KeyError, ValueError):
        return DEFAULT_THRESHOLD


def risk_level(score: float, threshold: float) -> RiskLevel:
    """Niveau de risque : au-dessus du seuil = à traiter ; en dessous = faible ou modéré."""
    if score >= max(0.70, threshold + 0.25):
        return RISK_LEVELS["critique"]
    if score >= threshold:
        return RISK_LEVELS["eleve"]
    if score >= threshold * 0.6:
        return RISK_LEVELS["modere"]
    return RISK_LEVELS["faible"]


def load_model(path: Path | str = MODEL_FILE):
    return joblib.load(path)


def score_customers(model, features: pd.DataFrame) -> np.ndarray:
    """Indice de risque (0 à 1) de chaque client, à partir des 43 colonnes préparées."""
    return model.predict_proba(features)[:, 1]


class Explainer:
    """Explique un score : contribution de chaque variable par rapport à un client moyen.

    Pour une régression logistique, logit(client) - logit(moyen) = somme des contributions
    ``coef * (x - x_moyen)``, calculées sur les variables transformées puis regroupées par variable d'origine.
    """

    def __init__(self, model, reference_mean: pd.Series):
        self.prep = model.named_steps["prep"]
        self.clf = model.named_steps["modele"]
        self.names = list(self.prep.get_feature_names_out())
        self.coef = pd.Series(self.clf.coef_[0], index=self.names)
        self.reference_mean = reference_mean.reindex(self.names)
        nominal = next(cols for name, _, cols in self.prep.transformers_ if name == "nom")
        self.source = {n: self._source_of(n, nominal) for n in self.names}

    @classmethod
    def from_reference_data(cls, model, reference: pd.DataFrame) -> "Explainer":
        """Référence = moyenne des variables transformées d'un jeu de clients (le train)."""
        return cls(model, model.named_steps["prep"].transform(reference).mean())

    @classmethod
    def load(cls, model, path: Path | str = REFERENCE_FILE) -> "Explainer":
        """Référence enregistrée (``python -m churn.reference``) : l'appli n'a pas besoin des données brutes."""
        return cls(model, pd.read_csv(path, index_col=0)["moyenne"])

    @staticmethod
    def _source_of(name: str, nominal: list[str]) -> str:
        if name in nominal:
            return name
        matches = [c for c in nominal if name.startswith(c + "_")]
        return max(matches, key=len) if matches else name

    def contributions(self, features: pd.DataFrame) -> pd.DataFrame:
        """Contributions par variable d'origine (une ligne par variable, tri par effet décroissant)."""
        x = self.prep.transform(features.iloc[[0]]).iloc[0]
        per_feature = self.coef * (x - self.reference_mean)
        grouped = per_feature.groupby(self.source).sum()
        out = grouped.rename("effet").to_frame()
        out["variable"] = [label(f) for f in out.index]
        row = features.iloc[0]
        out["valeur"] = [self._display(f, row) for f in out.index]
        return out.sort_values("effet", ascending=False)

    @staticmethod
    def _display(feature: str, row: pd.Series) -> str:
        if feature not in row.index:
            return ""
        v = row[feature]
        if feature in BINARY_FLAGS:
            return "Oui" if v else "Non"
        if feature in ("tenure", "contract_length_m"):
            return f"{int(v)} mois"
        if feature in MONEY_FEATURES:
            return f"{v:,.0f} €".replace(",", " ")
        if isinstance(v, (int, float, np.integer, np.floating)):
            return f"{v:,.0f}".replace(",", " ") if float(v).is_integer() else f"{v:,.2f}".replace(",", " ")
        return value_label(v)


@dataclass(frozen=True)
class Action:
    title: str
    detail: str
    drivers: tuple[str, ...]      # variables du modèle qui justifient l'action


ACTIONS = [
    (lambda r: r["Contract"] == "Month-to-month",
     Action("Proposer un contrat d'un an", "Remise ou avantage en échange d'un engagement de 12 mois.",
            ("Contract", "contract_length_m", "fiber_month_to_month", "new_and_mtm"))),
    (lambda r: r["has_internet"] == 1 and r["n_security_services"] == 0,
     Action("Offrir un essai Sécurité + Support", "Internet sans protection : proposer l'essai gratuit d'un pack.",
            ("OnlineSecurity", "TechSupport", "n_security_services", "internet_no_protection"))),
    (lambda r: r["PaymentMethod"] == "Electronic check",
     Action("Inciter au prélèvement automatique", "Le chèque électronique est associé à un churn plus élevé.",
            ("PaymentMethod", "auto_payment"))),
    (lambda r: r["InternetService"] == "Fiber optic",
     Action("Appel de satisfaction fibre", "Vérifier la qualité de service et le prix de la fibre.",
            ("InternetService", "fiber_month_to_month"))),
    (lambda r: r["tenure"] <= 6,
     Action("Appel d'accueil", "Les premiers mois concentrent les départs : un point de suivi précoce.",
            ("tenure", "tenure_group", "is_new_customer", "new_and_mtm", "log_total_charges"))),
]


def recommend_actions(features: pd.DataFrame, contributions: pd.DataFrame, limit: int = 3) -> list[Action]:
    """Actions applicables au client, classées selon le poids des variables qui les justifient."""
    row = features.iloc[0]
    scored = []
    for applies, action in ACTIONS:
        if applies(row):
            weight = sum(max(contributions["effet"].get(d, 0.0), 0.0) for d in action.drivers)
            scored.append((weight, action))
    scored.sort(key=lambda t: t[0], reverse=True)
    return [a for _, a in scored[:limit]]


def performance_summary() -> dict[str, float]:
    """Chiffres de la partie 5 affichés dans l'interface (lus dans reports/, avec valeurs de repli)."""
    out = {"roc_auc": 0.846, "recall": 0.888, "precision": 0.457, "n_test": 1409, "n_train": 5634}
    try:
        base = pd.read_csv(REPORTS_DIR / "evaluation_test_seuil_05.csv", index_col=0).loc["Régression logistique"]
        out["roc_auc"] = float(base["roc_auc"])
        cost = pd.read_csv(REPORTS_DIR / "evaluation_test_seuil_cout.csv").query(
            "`modèle` == 'Régression logistique' and `règle`.str.startswith('seuil coût')", engine="python")
        out["recall"] = float(cost["recall"].iloc[0]); out["precision"] = float(cost["precision"].iloc[0])
    except (OSError, KeyError, IndexError, ValueError):
        pass
    return out


# Leviers simulables : (titre, condition d'applicabilité, modifications du client)
LEVERS = [
    ("Passer à un contrat d'un an", lambda r: r["Contract"] == "Month-to-month", {"Contract": "One year"}),
    ("Passer au prélèvement automatique", lambda r: r["PaymentMethod"] == "Electronic check",
     {"PaymentMethod": "Bank transfer (automatic)"}),
    ("Ajouter sécurité en ligne et support technique",
     lambda r: r["InternetService"] != "No" and (r["OnlineSecurity"] != "Yes" or r["TechSupport"] != "Yes"),
     {"OnlineSecurity": "Yes", "TechSupport": "Yes"}),
]


def simulate_levers(model, raw_client: pd.DataFrame) -> list[dict]:
    """Score du client après chaque action applicable (estimation du modèle, pas un effet causal prouvé)."""
    from .features import prepare_customers

    base = score_customers(model, prepare_customers(raw_client))[0]
    row = raw_client.iloc[0]
    out = []
    for title, applies, changes in LEVERS:
        if applies(row):
            after = score_customers(model, prepare_customers(raw_client.assign(**changes)))[0]
            out.append({"titre": title, "avant": float(base), "apres": float(after), "gain": float(base - after)})
    return sorted(out, key=lambda d: d["gain"], reverse=True)
