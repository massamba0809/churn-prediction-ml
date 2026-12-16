"""Portefeuille : classer les clients par risque, filtrer, exporter et expliquer un client."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import common
import theme
from churn import data, features, scoring

theme.page_head("Portefeuille clients", "Classez vos clients par risque de départ et exportez la liste à contacter.")

options = ["Importer mon fichier CSV"]
if data.raw_data_available():
    options.insert(0, "Jeu de démonstration (1 409 clients)")
source = st.radio("Source des clients", options, horizontal=True, label_visibility="collapsed")

if source.startswith("Jeu"):
    df = common.demo_portfolio().copy()
    st.caption("Clients du jeu de test, jamais vus par le modèle à l'entraînement.")
else:
    up_col, tpl_col = st.columns([2.2, 1], gap="large")
    with tpl_col:
        theme.html('<div class="tip"><b>Format attendu</b><br>Les 19 colonnes du jeu Telco (contrat, ancienneté, services, '
                   "facturation) et, si possible, un <code>customerID</code>.</div>")
        st.download_button("Télécharger un fichier modèle", common.template_csv(), "modele_clients.csv", "text/csv",
                           width="stretch", icon=":material/download:")
    with up_col:
        uploaded = st.file_uploader("Déposez votre fichier CSV ici", type="csv", help="Séparateur virgule, en-têtes inclus.")
    if uploaded is None:
        theme.html('<div class="tip reveal">Déposez un fichier pour obtenir le classement. Vos données restent dans cette session '
                   "et ne sont pas enregistrées.</div>")
        st.stop()
    try:
        raw = pd.read_csv(uploaded)
    except Exception as exc:  # fichier illisible
        st.error(f"Le fichier n'a pas pu être lu : {exc}")
        st.stop()
    problems = features.validate_raw(raw)
    if problems:
        st.error("Fichier non exploitable :\n\n" + "\n".join(f"- {p}" for p in problems))
        st.stop()
    if len(raw) > 50_000:
        st.warning("Fichier volumineux : seuls les 50 000 premiers clients sont analysés.")
        raw = raw.head(50_000)
    df = common.score_upload(raw)
    st.success(f"{len(df):,} clients analysés.".replace(",", " "))

default_threshold = scoring.load_threshold()
with st.container(key="controls"):
    c1, c2, c3 = st.columns([1.4, 1.3, 1.3])
    threshold = c1.slider("Seuil de décision", 0.05, 0.95, default_threshold, 0.01,
                          help=f"Au-dessus du seuil, le client est à contacter. Seuil recommandé : {default_threshold:.2f}.")
    levels_all = ["Critique", "Élevé", "Modéré", "Faible"]
    chosen_levels = c2.multiselect("Niveaux de risque", levels_all, default=levels_all)
    contracts = sorted(df["Contract"].unique())
    chosen_contracts = c3.multiselect("Type de contrat", contracts, default=contracts, format_func=scoring.value_label)

df["niveau"] = [scoring.risk_level(s, threshold).name for s in df["score"]]
df["a_contacter"] = df["score"] >= threshold
flagged = df[df["a_contacter"]]

k1, k2, k3, k4 = st.columns(4, gap="medium")
k1.markdown(theme.kpi("Clients analysés", "", "dans le fichier", theme.BLACK, 0, count=len(df)), unsafe_allow_html=True)
k2.markdown(theme.kpi("À contacter", "", f"soit {theme.fmt_pct(len(flagged) / max(len(df), 1))} du portefeuille", theme.ORANGE, 1,
                      count=len(flagged)), unsafe_allow_html=True)
k3.markdown(theme.kpi("Facturation mensuelle concernée", " €", "des clients à contacter", theme.BLUE, 2,
                      count=flagged["MonthlyCharges"].sum()), unsafe_allow_html=True)
k4.markdown(theme.kpi("Indice moyen", "", "sur 100", theme.PURPLE, 3, count=df["score"].mean() * 100), unsafe_allow_html=True)

st.markdown("")
g1, g2 = st.columns([1.7, 1], gap="medium")
with g1:
    fig = go.Figure(go.Histogram(x=df["score"] * 100, xbins=dict(start=0, end=100, size=4), marker=dict(color=theme.ORANGE,
                    line=dict(color="#fff", width=1)), hovertemplate="Indice %{x}<br>%{y} clients<extra></extra>"))
    fig.add_vline(x=threshold * 100, line=dict(color="#000", width=3, dash="dash"),
                  annotation=dict(text=f"seuil {threshold * 100:.0f}", font=dict(size=13, color="#000"), yshift=8))
    fig.update_layout(title="Répartition des indices de risque", xaxis_title="Indice de risque (0 à 100)",
                      yaxis_title="Clients", bargap=0.04)
    theme.plot(fig, 330, key="hist")
with g2:
    counts = df["niveau"].value_counts().reindex(levels_all, fill_value=0)
    colors = {v.name: v.color for v in scoring.RISK_LEVELS.values()}
    fig = go.Figure(go.Pie(labels=counts.index, values=counts.values, hole=.62, sort=False, direction="clockwise",
                           marker=dict(colors=[colors[n] for n in counts.index], line=dict(color="#fff", width=3)),
                           textinfo="percent", hovertemplate="%{label} : %{value} clients<extra></extra>"))
    fig.update_layout(title="Niveaux de risque", legend=dict(orientation="v", x=1, y=.5, yanchor="middle"), margin=dict(l=20, r=20, t=70, b=20))
    theme.plot(fig, 330, key="donut")

theme.section_title("Classement des clients", "triés par risque décroissant, cliquez une ligne pour l'expliquer")
view = df[df["niveau"].isin(chosen_levels) & df["Contract"].isin(chosen_contracts)].sort_values("score", ascending=False)
search = st.text_input("Rechercher un identifiant", placeholder="ex. 7590-VHVEG", label_visibility="collapsed")
if search:
    view = view[view["customerID"].str.contains(search, case=False, na=False)]
view = view.reset_index(drop=True)

table = pd.DataFrame({
    "Client": view["customerID"], "Indice": (view["score"] * 100).round(0), "Niveau": view["niveau"],
    "Contrat": view["Contract"].map(scoring.value_label), "Ancienneté": view["tenure"],
    "Mensualité": view["MonthlyCharges"], "Internet": view["InternetService"].map(scoring.value_label),
    "Paiement": view["PaymentMethod"].map(scoring.value_label)})
event = st.dataframe(
    table, hide_index=True, width="stretch", height=420, on_select="rerun", selection_mode="single-row", key="table",
    column_config={"Indice": st.column_config.ProgressColumn("Indice de risque", min_value=0, max_value=100, format="%d"),
                   "Ancienneté": st.column_config.NumberColumn("Ancienneté (mois)", format="%d"),
                   "Mensualité": st.column_config.NumberColumn("Mensualité", format="%.2f €")})
st.caption(f"{len(view):,} clients affichés.".replace(",", " "))

to_export = view[view["a_contacter"]][["customerID", "score", "niveau", "Contract", "tenure", "MonthlyCharges"]].rename(
    columns={"score": "indice_risque", "niveau": "niveau_risque"})
to_export["indice_risque"] = (to_export["indice_risque"] * 100).round(1)
st.download_button("Exporter les clients à contacter (CSV)", to_export.to_csv(index=False).encode("utf-8"), "clients_a_contacter.csv",
                   "text/csv", icon=":material/download:", disabled=to_export.empty)

selected = event.selection.rows if event and event.selection else []
if selected:
    row = view.iloc[[selected[0]]]
    theme.section_title(f"Client {row['customerID'].iloc[0]}", "explication détaillée")
    x = row.drop(columns=[c for c in ("customerID", "Churn", "score", "niveau", "a_contacter") if c in row.columns])
    score, level, contrib, actions = common.result_from_features(x, threshold)
    d1, d2 = st.columns([1, 1.4], gap="large")
    with d1:
        common.render_result(score, level, threshold, actions)
    with d2:
        theme.plot(common.contributions_chart(contrib), 420, key="detail_contrib")
