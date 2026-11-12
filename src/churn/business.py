"""Calculs métier : coût d'une stratégie de fidélisation et seuil optimal.

Hypothèse de la partie 5 : un faux négatif (client qui part, non contacté) coûte ``ratio`` fois plus
qu'un faux positif (client fidèle contacté pour rien). Le ratio réel doit venir de l'entreprise.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def confusion_counts(y_true: np.ndarray, score: np.ndarray, threshold: float) -> dict[str, int]:
    y = np.asarray(y_true).astype(int)
    pred = np.asarray(score) >= threshold
    return {"vp": int((pred & (y == 1)).sum()), "fp": int((pred & (y == 0)).sum()),
            "fn": int((~pred & (y == 1)).sum()), "vn": int((~pred & (y == 0)).sum())}


def mean_cost(y_true: np.ndarray, score: np.ndarray, threshold: float, ratio: float) -> float:
    """Coût moyen par client, en unités de coût d'un contact inutile."""
    c = confusion_counts(y_true, score, threshold)
    n = c["vp"] + c["fp"] + c["fn"] + c["vn"]
    return (ratio * c["fn"] + c["fp"]) / n


def optimal_threshold(y_true: np.ndarray, score: np.ndarray, ratio: float,
                      grid: np.ndarray | None = None) -> float:
    """Seuil qui minimise le coût moyen sur une grille de 0,05 à 0,95."""
    grid = np.linspace(0.05, 0.95, 91) if grid is None else grid
    costs = [mean_cost(y_true, score, t, ratio) for t in grid]
    return float(round(grid[int(np.argmin(costs))], 2))


def cost_curve(y_true: np.ndarray, score: np.ndarray, ratio: float) -> pd.DataFrame:
    grid = np.linspace(0.05, 0.95, 91)
    return pd.DataFrame({"seuil": grid, "cout": [mean_cost(y_true, score, t, ratio) for t in grid]})


def campaign_value(y_true: np.ndarray, score: np.ndarray, threshold: float, *, client_value: float,
                   contact_cost: float, success_rate: float) -> dict[str, float]:
    """Bilan financier d'une campagne de fidélisation ciblée.

    - ``client_value`` : valeur d'un client conservé ;
    - ``contact_cost`` : coût d'une action de fidélisation ;
    - ``success_rate`` : part des clients à risque contactés qui restent grâce à l'action.
    """
    c = confusion_counts(y_true, score, threshold)
    contacted = c["vp"] + c["fp"]
    saved = c["vp"] * success_rate
    gain = saved * client_value
    cost = contacted * contact_cost
    return {"contactes": contacted, "clients_sauves": saved, "gain": gain, "cout": cost,
            "benefice_net": gain - cost, "roi": (gain - cost) / cost if cost else 0.0,
            "recall": c["vp"] / max(c["vp"] + c["fn"], 1), "precision": c["vp"] / max(contacted, 1)}
