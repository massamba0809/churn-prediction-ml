"""Ressources partagées par les pages : modèle, explication, données de démonstration, panneau de résultat."""
from __future__ import annotations

import io

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import theme
from churn import data, features, scoring


@st.cache_resource(show_spinner=False)
def get_model():
    return scoring.load_model()


@st.cache_resource(show_spinner=False)
def get_explainer():
    return scoring.Explainer.load(get_model())


@st.cache_data(show_spinner="Calcul des scores…")
def demo_portfolio() -> pd.DataFrame:
    """Jeu de test de la partie 3 (1 409 clients jamais vus à l'entraînement), avec leur indice de risque."""
    _, test = data.split_train_test()
    out = test.reset_index(drop=True)
    out["score"] = scoring.score_customers(get_model(), data.model_inputs(out))
    return out


def score_upload(raw: pd.DataFrame) -> pd.DataFrame:
    """Score un fichier client importé (colonnes brutes du jeu Telco)."""
    cleaned = features.clean_raw(raw)
    prepared = features.build_features(cleaned)
    inputs = prepared.drop(columns=[c for c in ("customerID", "Churn") if c in prepared.columns])
    prepared["score"] = scoring.score_customers(get_model(), inputs)
    if "customerID" not in prepared.columns:
        prepared.insert(0, "customerID", [f"CLIENT-{i + 1:04d}" for i in range(len(prepared))])
    return prepared


def template_csv() -> bytes:
    """Modèle de fichier à importer : 3 clients fictifs (pas des lignes du jeu de données)."""
    rows = [
        ["DEMO-0001", "Female", 0, "No", "No", 2, "Yes", "No", "Fiber optic", "No", "No", "No", "No", "No", "No",
         "Month-to-month", "Yes", "Electronic check", 70.0, 140.0],
        ["DEMO-0002", "Male", 0, "Yes", "Yes", 58, "Yes", "Yes", "DSL", "Yes", "Yes", "Yes", "Yes", "No", "No",
         "Two year", "No", "Bank transfer (automatic)", 64.5, 3740.0],
        ["DEMO-0003", "Female", 1, "No", "No", 14, "Yes", "No", "Fiber optic", "No", "Yes", "No", "No", "Yes", "Yes",
         "One year", "Yes", "Credit card (automatic)", 95.2, 1330.0],
    ]
    cols = ["customerID"] + features.RAW_COLUMNS
    buf = io.StringIO()
    pd.DataFrame(rows, columns=cols).to_csv(buf, index=False)
    return buf.getvalue().encode("utf-8")


def contributions_chart(contrib: pd.DataFrame, n: int = 5) -> go.Figure:
    """Barres : facteurs qui augmentent (orange) ou réduisent (bleu) le risque par rapport à un client moyen."""
    up = contrib[contrib["effet"] > 0.02].head(n)
    down = contrib[contrib["effet"] < -0.02].tail(n)
    sel = pd.concat([up, down]).sort_values("effet")
    colors = [theme.ORANGE if v > 0 else theme.BLUE for v in sel["effet"]]
    labels = [f"{v}  ·  {val}" if val else v for v, val in zip(sel["variable"], sel["valeur"])]
    fig = go.Figure(go.Bar(
        x=sel["effet"], y=labels, orientation="h", marker=dict(color=colors, line=dict(width=0)),
        hovertemplate="%{y}<br>Effet sur le score : %{x:+.2f}<extra></extra>"))
    fig.update_layout(
        title="Ce qui fait monter ou baisser le risque (par rapport à un client moyen)",
        xaxis=dict(title="← retient   |   pousse au départ →", zeroline=True, zerolinewidth=2, zerolinecolor="#000"),
        yaxis=dict(automargin=True, tickfont=dict(size=13, color="#000")), bargap=0.35, showlegend=False,
        margin=dict(l=20, r=24, t=30, b=20, pad=4))
    return fig


def result_from_features(x: pd.DataFrame, threshold: float):
    """(score, niveau, contributions, actions) pour un client déjà préparé (43 colonnes, une ligne)."""
    score = float(scoring.score_customers(get_model(), x)[0])
    contrib = get_explainer().contributions(x)
    return score, scoring.risk_level(score, threshold), contrib, scoring.recommend_actions(x, contrib)


def result_panel(raw_client: pd.DataFrame, threshold: float):
    """Idem à partir d'un client brut d'une ligne (les 19 colonnes du jeu Telco)."""
    return result_from_features(features.prepare_customers(raw_client), threshold)


def render_result(score: float, level: scoring.RiskLevel, threshold: float, actions: list[scoring.Action]) -> None:
    theme.html(theme.risk_gauge(score, threshold, level.name, level.color, level.message))
    if actions:
        theme.html('<div style="margin-top:18px;font-size:12.5px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;'
                   'color:#595959">Actions recommandées</div>')
        theme.html("".join(theme.action_item(i, a.title, a.detail) for i, a in enumerate(actions, 1)))
    elif score >= threshold:
        theme.html('<div class="tip" style="margin-top:16px">Aucune action ciblée n\'est identifiée : le risque tient à '
                   "l'ensemble du profil. Un contact personnalisé reste conseillé.</div>")
    else:
        theme.html('<div class="tip" style="margin-top:16px">Rien à faire pour le moment : conserver la qualité de service.</div>')


def lever_cards(model_levers: list[dict]) -> str:
    """Cartes « et si on agissait ? » : score avant/après pour chaque action applicable."""
    if not model_levers:
        return '<div class="tip">Aucun levier simulable : le client est déjà engagé, en prélèvement automatique et protégé.</div>'
    cards = []
    for i, lv in enumerate(model_levers):
        drop = lv["gain"] * 100
        cards.append(
            f'<div class="card lift reveal" style="--d:{i}"><div class="chip warn">Simulation</div>'
            f'<div class="h3" style="margin:8px 0 6px;font-size:17px">{theme.esc(lv["titre"])}</div>'
            f'<div style="display:flex;align-items:baseline;gap:10px;margin-top:6px">'
            f'<span style="font-size:15px;color:#595959;text-decoration:line-through">{lv["avant"] * 100:.0f}</span>'
            f'<span style="font-size:15px">→</span><span style="font-size:34px;font-weight:800;letter-spacing:-.03em">{lv["apres"] * 100:.0f}</span>'
            f'<span class="chip" style="background:#E3F6E3;color:#0a5a0a">−{drop:.0f} pts</span></div></div>')
    return '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px">' + "".join(cards) + "</div>"
