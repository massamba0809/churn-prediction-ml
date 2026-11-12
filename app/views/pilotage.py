"""Tableau de bord de pilotage : bénéfice d'une campagne de rétention selon vos coûts et le seuil choisi."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import common
import theme
from churn import business, data, scoring

theme.page_head("Pilotage de la rétention",
                "Chiffrez le bénéfice d'une campagne ciblée et trouvez le seuil le plus rentable selon vos coûts.")

if not data.raw_data_available():
    st.warning("Le tableau de bord s'appuie sur le jeu de démonstration (data/raw/telco_customer_churn.csv), absent ici. "
               "Placez le fichier dans le dossier data/raw pour l'activer.")
    st.stop()

df = common.demo_portfolio()
y, score = df["Churn"].to_numpy(), df["score"].to_numpy()
recommended = scoring.load_threshold()

controls, board = st.columns([1, 3.1], gap="large")

with controls:
    theme.html('<span class="sticky-anchor"></span>')
    with st.container(key="controls"):
        theme.html('<div style="font-weight:800;font-size:18px;margin-bottom:4px">Vos hypothèses</div>'
                   '<div style="color:#595959;font-size:13.5px;margin-bottom:10px">Modifiables : le bénéfice se recalcule aussitôt.</div>')
        value = st.number_input("Valeur d'un client conservé (€)", 50, 5000, 600, 50,
                                help="Marge attendue sur la période qui suit la campagne.")
        cost = st.number_input("Coût d'une action de fidélisation (€)", 1, 500, 30, 5, help="Appel, remise, offre…")
        rate = st.slider("Taux de réussite de l'action", 5, 100, 25, 5, format="%d %%",
                         help="Part des clients à risque contactés qui restent grâce à l'action.") / 100
        ratio = value * rate / cost
        theme.html(f'<div class="tip" style="margin:6px 0 12px">Un départ raté coûte <b>{str(round(ratio, 1)).replace('.', ',')}×</b> un contact inutile '
                   f"(valeur × réussite ÷ coût). La partie 5 du projet utilisait un rapport de 5.</div>")
        grid = np.linspace(0.05, 0.95, 91)
        benefits = [business.campaign_value(y, score, t, client_value=value, contact_cost=cost, success_rate=rate)["benefice_net"]
                    for t in grid]
        best_t = float(grid[int(np.argmax(benefits))])
        mode = st.radio("Seuil de décision", ["Recommandé (partie 5)", "Optimal pour mes hypothèses", "Manuel"], index=0)
        if mode.startswith("Recommandé"):
            threshold = recommended
        elif mode.startswith("Optimal"):
            threshold = round(best_t, 2)
        else:
            threshold = st.slider("Seuil", 0.05, 0.95, recommended, 0.01)
        st.caption(f"Seuil utilisé : **{threshold:.2f}** · optimum pour vos hypothèses : {best_t:.2f}".replace(".", ","))

res = business.campaign_value(y, score, threshold, client_value=value, contact_cost=cost, success_rate=rate)
churners = int(y.sum())
everyone = business.campaign_value(y, np.ones_like(score), 0.5, client_value=value, contact_cost=cost, success_rate=rate)

with board:
    k = st.columns(4, gap="medium")
    k[0].markdown(theme.kpi("Bénéfice net", " €", "campagne ciblée par le modèle", theme.GREEN if res["benefice_net"] >= 0 else theme.RED,
                            0, count=res["benefice_net"]), unsafe_allow_html=True)
    k[1].markdown(theme.kpi("Départs détectés", " %", f"{int(res['recall'] * churners)} sur {churners} départs réels",
                            theme.ORANGE, 1, count=res["recall"] * 100), unsafe_allow_html=True)
    k[2].markdown(theme.kpi("Clients contactés", "", f"précision des alertes : {theme.fmt_pct(res['precision'])}", theme.BLUE, 2,
                            count=res["contactes"]), unsafe_allow_html=True)
    k[3].markdown(theme.kpi("Retour sur investissement", " %", f"coût de la campagne : {theme.fmt_money(res['cout'])}",
                            theme.PURPLE, 3, count=res["roi"] * 100), unsafe_allow_html=True)
    st.markdown("")

    a, b = st.columns(2, gap="medium")
    with a:
        strategies = pd.DataFrame({
            "Stratégie": ["Ne rien<br>faire", "Contacter<br>tout le monde", "Cibler avec<br>le modèle"],
            "Bénéfice": [0, everyone["benefice_net"], res["benefice_net"]]})
        fig = go.Figure(go.Bar(
            x=strategies["Stratégie"], y=strategies["Bénéfice"], marker=dict(color=["#CCCCCC", "#000000", theme.ORANGE]),
            text=[theme.fmt_money(v) for v in strategies["Bénéfice"]], textposition="outside", cliponaxis=False,
            hovertemplate="%{y:,.0f} €<extra></extra>"))
        fig.update_layout(title="Bénéfice net selon la stratégie", yaxis_title="€", bargap=0.45, xaxis=dict(tickangle=0),
                          yaxis=dict(range=[min(0, strategies["Bénéfice"].min()) * 1.2, strategies["Bénéfice"].max() * 1.25 + 1]))
        theme.plot(fig, 340, key="strategies")
    with b:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=grid, y=benefits, mode="lines", line=dict(color=theme.ORANGE, width=4), fill="tozeroy",
                                 fillcolor="rgba(255,121,0,.14)", name="Bénéfice net", hovertemplate="Seuil %{x:.2f}<br>%{y:,.0f} €<extra></extra>"))
        fig.add_trace(go.Scatter(x=[threshold], y=[res["benefice_net"]], mode="markers", name="Seuil utilisé",
                                 marker=dict(size=15, color="#000", line=dict(color="#fff", width=3)), hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=[best_t], y=[max(benefits)], mode="markers", name="Optimum",
                                 marker=dict(size=13, color=theme.GREEN, symbol="diamond", line=dict(color="#fff", width=2)), hoverinfo="skip"))
        fig.update_layout(title="Bénéfice net selon le seuil", xaxis_title="Seuil de décision", yaxis_title="€")
        theme.plot(fig, 340, key="benefit_curve")

    c, d = st.columns(2, gap="medium")
    with c:
        order = np.argsort(-score)
        captured = np.cumsum(y[order]) / y.sum()
        share = np.arange(1, len(y) + 1) / len(y)
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=[0, 1], y=[0, 1], mode="lines", line=dict(color="#8F8F8F", dash="dot"), name="Au hasard", hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=share, y=captured, mode="lines", line=dict(color="#000", width=4), name="Modèle", fill="tonexty",
                                 fillcolor="rgba(0,0,0,.06)", hovertemplate="%{x:.0%} des clients contactés<br>%{y:.0%} des départs captés<extra></extra>"))
        frac = res["contactes"] / len(y)
        fig.add_trace(go.Scatter(x=[frac], y=[res["recall"]], mode="markers", name="Seuil utilisé",
                                 marker=dict(size=15, color=theme.ORANGE, line=dict(color="#000", width=3)), hoverinfo="skip"))
        fig.update_layout(title="Courbe de gain",
                          xaxis=dict(title="Part des clients contactés", tickformat=".0%"),
                          yaxis=dict(title="Part des départs captés", tickformat=".0%"))
        theme.plot(fig, 340, key="gain")
    with d:
        decile = pd.qcut(pd.Series(score).rank(method="first"), 10, labels=False)
        rates = pd.Series(y).groupby(decile.values).mean()
        fig = go.Figure(go.Bar(
            x=[f"{i + 1}" for i in range(10)], y=rates.values, marker=dict(color=[theme.ORANGE if r > y.mean() else "#CCCCCC" for r in rates.values]),
            text=[f"{r:.0%}" for r in rates.values], textposition="outside", cliponaxis=False,
            hovertemplate="Décile %{x}<br>%{y:.1%} sont partis<extra></extra>"))
        fig.add_hline(y=y.mean(), line=dict(color="#000", dash="dash"), annotation_text=f"moyenne {y.mean():.0%}", annotation_position="top left")
        fig.update_layout(title="Départs réels par décile de risque",
                          xaxis_title="Décile de risque (10 = clients les plus à risque)", yaxis=dict(tickformat=".0%", title="Départs réels", range=[0, rates.max() * 1.2]),
                          bargap=0.3)
        theme.plot(fig, 340, key="deciles")

theme.section_title("Où se concentre le risque ?", "départs réels et facturation mensuelle des clients à contacter")
seg_options = {"Contrat": "Contract", "Ancienneté": "tenure_group", "Internet": "InternetService", "Paiement": "PaymentMethod"}
tabs = st.tabs(list(seg_options))
order_map = {"tenure_group": ["0-6m", "7-12m", "13-24m", "25-48m", "49-72m"]}
df_seg = df.assign(a_contacter=df["score"] >= threshold)
for tab, (title, col) in zip(tabs, seg_options.items()):
    with tab:
        grp = df_seg.groupby(col).agg(clients=("Churn", "size"), depart=("Churn", "mean"), a_contacter=("a_contacter", "mean"),
                                      revenu=("MonthlyCharges", lambda s: s[df_seg.loc[s.index, "a_contacter"]].sum()))
        if col in order_map:
            grp = grp.reindex(order_map[col])
        labels = [scoring.value_label(i) for i in grp.index]
        fig = go.Figure()
        fig.add_trace(go.Bar(x=labels, y=grp["depart"], name="Départs réels", marker=dict(color=theme.ORANGE),
                             hovertemplate="%{x}<br>%{y:.1%} partent<extra></extra>"))
        fig.add_trace(go.Bar(x=labels, y=grp["a_contacter"], name="Clients à contacter", marker=dict(color="#000"),
                             hovertemplate="%{x}<br>%{y:.1%} à contacter<extra></extra>"))
        fig.add_hline(y=y.mean(), line=dict(color="#8F8F8F", dash="dot"), annotation_text="moyenne", annotation_position="top left")
        fig.update_layout(barmode="group", yaxis=dict(tickformat=".0%"), title=f"Départs réels et alertes par {title.lower()}",
                          bargap=0.3, bargroupgap=0.08)
        theme.plot(fig, 330, key=f"seg_{col}")

st.caption(f"Calcul sur les {len(df):,} clients du jeu de test (jamais vus à l'entraînement). Les montants dépendent entièrement de vos "
           "hypothèses : ce sont des ordres de grandeur pour comparer des stratégies, pas une prévision financière. "
           "Le seuil « optimal » est calculé sur ce même jeu : en production, il se fixe sur des données de validation.".replace(",", " "))
