"""Interface de démonstration du modèle de churn.

Lancer depuis la racine du dépôt :
    streamlit run app/app.py
"""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parent.parent
MODELS_DIR, REPORTS_DIR = ROOT / "models", ROOT / "reports"
DATA = ROOT / "notebooks" / "outputs" / "telco_clean_features.csv"
SEED = 42

MODELES = {"Régression logistique (modèle final)": "logreg_optimisee.joblib",
           "Forêt aléatoire": "foret_optimisee.joblib",
           "Arbre de décision": "arbre_optimise.joblib"}

st.set_page_config(page_title="Prédiction du churn", page_icon="📉", layout="wide")


# ---------------------------------------------------------------------------
# Feature engineering : copie exacte de build_features (notebook 03)
# ---------------------------------------------------------------------------
def build_features(data: pd.DataFrame) -> pd.DataFrame:
    d = data.copy()
    d["tenure_group"] = pd.cut(
        d["tenure"], bins=[-1, 6, 12, 24, 48, 72],
        labels=["0-6m", "7-12m", "13-24m", "25-48m", "49-72m"]).astype(str)
    d["is_new_customer"] = (d["tenure"] <= 6).astype(int)
    d["tenure_years"] = d["tenure"] / 12
    d["has_internet"] = (d["InternetService"] != "No").astype(int)
    d["has_phone"] = (d["PhoneService"] == "Yes").astype(int)
    security_cols = ["OnlineSecurity", "OnlineBackup", "DeviceProtection", "TechSupport"]
    streaming_cols = ["StreamingTV", "StreamingMovies"]
    d["n_security_services"] = (d[security_cols] == "Yes").sum(axis=1)
    d["n_streaming_services"] = (d[streaming_cols] == "Yes").sum(axis=1)
    d["n_services_total"] = (
        d["n_security_services"] + d["n_streaming_services"]
        + d["has_internet"] + d["has_phone"] + (d["MultipleLines"] == "Yes").astype(int))
    d["has_protection_bundle"] = ((d["OnlineSecurity"] == "Yes") & (d["TechSupport"] == "Yes")).astype(int)
    d["internet_no_protection"] = ((d["has_internet"] == 1) & (d["n_security_services"] == 0)).astype(int)
    d["avg_monthly_spend"] = np.where(d["tenure"] > 0, d["TotalCharges"] / d["tenure"], d["MonthlyCharges"])
    d["charge_delta"] = d["MonthlyCharges"] - d["avg_monthly_spend"]
    d["charge_ratio"] = d["MonthlyCharges"] / d["avg_monthly_spend"].replace(0, np.nan)
    d["charge_per_service"] = d["MonthlyCharges"] / d["n_services_total"].clip(lower=1)
    d["log_total_charges"] = np.log1p(d["TotalCharges"])
    d["is_month_to_month"] = (d["Contract"] == "Month-to-month").astype(int)
    d["contract_length_m"] = d["Contract"].map({"Month-to-month": 1, "One year": 12, "Two year": 24})
    d["auto_payment"] = d["PaymentMethod"].str.contains("automatic").astype(int)
    d["is_electronic_check"] = (d["PaymentMethod"] == "Electronic check").astype(int)
    d["has_family"] = ((d["Partner"] == "Yes") | (d["Dependents"] == "Yes")).astype(int)
    d["is_alone"] = ((d["Partner"] == "No") & (d["Dependents"] == "No")).astype(int)
    d["fiber_month_to_month"] = ((d["InternetService"] == "Fiber optic") & (d["is_month_to_month"] == 1)).astype(int)
    d["new_and_mtm"] = ((d["is_new_customer"] == 1) & (d["is_month_to_month"] == 1)).astype(int)
    d["senior_alone"] = ((d["SeniorCitizen"] == "Yes") & (d["is_alone"] == 1)).astype(int)
    return d


# ---------------------------------------------------------------------------
# Chargement (mis en cache)
# ---------------------------------------------------------------------------
@st.cache_resource
def charger_modele(fichier):
    return joblib.load(MODELS_DIR / fichier)


@st.cache_data
def charger_test():
    """Même découpage que les parties 3 à 5 (test de 1 409 clients)."""
    df = pd.read_csv(DATA)
    X = df.drop(columns=["Churn", "customerID"])
    _, X_test, _, y_test, _, id_test = train_test_split(
        X, df["Churn"], df["customerID"], test_size=0.20, stratify=df["Churn"], random_state=SEED)
    return X_test.reset_index(drop=True), y_test.reset_index(drop=True), id_test.reset_index(drop=True)


@st.cache_data
def seuil_par_defaut():
    s = pd.read_csv(REPORTS_DIR / "evaluation_seuil_final.csv", index_col=0)["valeur"]
    return round(float(s["seuil_final_logreg"]), 2)


@st.cache_data
def scores_test(fichier):
    X_test, _, _ = charger_test()
    return charger_modele(fichier).predict_proba(X_test)[:, 1]


# ---------------------------------------------------------------------------
# Barre latérale
# ---------------------------------------------------------------------------
st.sidebar.title("📉 Churn client")
nom_modele = st.sidebar.selectbox("Modèle", list(MODELES))
modele = charger_modele(MODELES[nom_modele])
seuil = st.sidebar.slider("Seuil de décision", 0.05, 0.95, seuil_par_defaut(), 0.01,
                          help="0,37 = seuil optimal pour un rapport de coûts C_FN/C_FP = 5 (partie 5).")
ratio = st.sidebar.number_input("Rapport de coûts C_FN / C_FP", 1.0, 30.0, 5.0, 0.5,
                                help="Combien de fois un client perdu coûte plus qu'un contact inutile.")
st.sidebar.caption("Le score sert à classer les clients : ce n'est pas une probabilité calibrée "
                   "(les modèles surestiment le risque à cause de class_weight='balanced').")

st.title("Prédiction du départ des clients (churn)")
tab_client, tab_portefeuille, tab_resultats = st.tabs(
    ["🧑 Prédire un client", "📋 Portefeuille de clients", "📊 Résultats du projet"])

X_test, y_test, id_test = charger_test()

# ---------------------------------------------------------------------------
# Onglet 1 : un client
# ---------------------------------------------------------------------------
with tab_client:
    exemples = {"(saisie libre)": None}
    p_lr = scores_test(MODELES[nom_modele])
    for etiquette, i in [("Client à haut risque", int(np.argmax(p_lr))),
                         ("Client fidèle typique", int(np.argmin(p_lr))),
                         ("Client à la limite", int(np.argmin(np.abs(p_lr - seuil))))]:
        exemples[f"{etiquette} — {id_test[i]}"] = i
    choix = st.selectbox("Partir d'un client réel du jeu de test", list(exemples), index=1)
    base = X_test.iloc[exemples[choix]] if exemples[choix] is not None else X_test.iloc[0]

    def opt(col, options, label):
        return st.selectbox(label, options, index=options.index(base[col]), key=f"{col}_{choix}")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.subheader("Profil")
        gender = opt("gender", ["Female", "Male"], "Genre")
        senior = opt("SeniorCitizen", ["No", "Yes"], "Senior (65 ans et plus)")
        partner = opt("Partner", ["No", "Yes"], "En couple")
        dependents = opt("Dependents", ["No", "Yes"], "Personnes à charge")
        tenure = st.slider("Ancienneté (mois)", 0, 72, int(base["tenure"]), key=f"tenure_{choix}")
    with c2:
        st.subheader("Services")
        phone = opt("PhoneService", ["No", "Yes"], "Téléphone")
        multi = opt("MultipleLines", ["No", "Yes", "No phone service"], "Lignes multiples")
        internet = opt("InternetService", ["DSL", "Fiber optic", "No"], "Internet")
        nis = ["No", "Yes", "No internet service"]
        security = opt("OnlineSecurity", nis, "Sécurité en ligne")
        backup = opt("OnlineBackup", nis, "Sauvegarde en ligne")
        protection = opt("DeviceProtection", nis, "Protection de l'appareil")
        support = opt("TechSupport", nis, "Support technique")
        tv = opt("StreamingTV", nis, "Streaming TV")
        movies = opt("StreamingMovies", nis, "Streaming films")
    with c3:
        st.subheader("Contrat et facturation")
        contract = opt("Contract", ["Month-to-month", "One year", "Two year"], "Contrat")
        paperless = opt("PaperlessBilling", ["No", "Yes"], "Facture dématérialisée")
        payment = opt("PaymentMethod", ["Electronic check", "Mailed check", "Bank transfer (automatic)",
                                        "Credit card (automatic)"], "Moyen de paiement")
        monthly = st.number_input("Mensualité ($)", 18.0, 120.0, float(base["MonthlyCharges"]), 0.5,
                                  key=f"monthly_{choix}")
        total = st.number_input("Total facturé ($)", 0.0, 9000.0, float(base["TotalCharges"]), 10.0,
                                key=f"total_{choix}", help="Environ ancienneté × mensualité.")

    # Cohérence des services dépendants
    if internet == "No":
        security = backup = protection = support = tv = movies = "No internet service"
    if phone == "No":
        multi = "No phone service"

    brut = pd.DataFrame([{
        "gender": gender, "SeniorCitizen": senior, "Partner": partner, "Dependents": dependents,
        "tenure": tenure, "PhoneService": phone, "MultipleLines": multi, "InternetService": internet,
        "OnlineSecurity": security, "OnlineBackup": backup, "DeviceProtection": protection,
        "TechSupport": support, "StreamingTV": tv, "StreamingMovies": movies, "Contract": contract,
        "PaperlessBilling": paperless, "PaymentMethod": payment,
        "MonthlyCharges": monthly, "TotalCharges": total}])
    x = build_features(brut)
    score = float(modele.predict_proba(x)[:, 1][0])
    alerte = score >= seuil

    st.divider()
    r1, r2, r3 = st.columns([1, 1, 2])
    r1.metric("Score de risque", f"{score:.2f}", f"seuil {seuil:.2f}", delta_color="off")
    if alerte:
        r2.error("⚠️ **À contacter** : risque de départ")
    else:
        r2.success("✅ **Client stable**")
    r2.progress(min(score, 1.0))
    if exemples[choix] is not None:
        verite = "est parti" if y_test[exemples[choix]] == 1 else "est resté"
        r2.caption(f"En réalité, ce client {verite} (valeurs d'origine).")

    with r3:
        if hasattr(modele.named_steps["modele"], "coef_"):
            prep, clf = modele.named_steps["prep"], modele.named_steps["modele"]
            contrib = pd.Series(prep.transform(x).to_numpy()[0] * clf.coef_[0],
                                index=prep.get_feature_names_out())
            contrib = contrib[contrib.abs() > 1e-6]
            top = contrib.reindex(contrib.abs().sort_values(ascending=False).index).head(8)
            st.markdown("**Ce qui pèse sur ce score** (coefficient × valeur)")
            st.bar_chart(top.rename("contribution").to_frame(), horizontal=True, color="#c0392b")
            st.caption("Positif : augmente le risque ; négatif : le réduit. Associations, pas des causes.")
        else:
            st.info("Le détail des contributions est disponible avec la régression logistique.")

# ---------------------------------------------------------------------------
# Onglet 2 : portefeuille (jeu de test)
# ---------------------------------------------------------------------------
with tab_portefeuille:
    p = scores_test(MODELES[nom_modele])
    pred = (p >= seuil).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_test, pred).ravel()
    cout = (ratio * fn + fp) / len(y_test)
    cout_rien = ratio * y_test.sum() / len(y_test)

    st.markdown(f"**{len(y_test)} clients du jeu de test**, dont {int(y_test.sum())} sont réellement partis. "
                "Déplacez le seuil dans la barre latérale pour voir l'arbitrage.")
    m = st.columns(5)
    m[0].metric("Clients à contacter", f"{int(pred.sum())}")
    m[1].metric("Départs détectés", f"{tp} / {tp + fn}", f"rappel {recall_score(y_test, pred):.0%}",
                delta_color="off")
    m[2].metric("Fausses alertes", f"{fp}", f"précision {precision_score(y_test, pred):.0%}",
                delta_color="off")
    m[3].metric("F1", f"{f1_score(y_test, pred):.3f}")
    m[4].metric("Coût moyen / client", f"{cout:.3f}", f"{cout - cout_rien:+.3f} vs ne rien faire",
                delta_color="inverse")

    g, d = st.columns([1, 2])
    with g:
        st.markdown("**Matrice de confusion**")
        st.dataframe(pd.DataFrame([[tn, fp], [fn, tp]], index=["Resté (réel)", "Parti (réel)"],
                                  columns=["Prédit : reste", "Prédit : part"]))
        seuils = np.linspace(0.05, 0.95, 91)
        couts = [(ratio * ((p < s) & (y_test == 1)).sum() + ((p >= s) & (y_test == 0)).sum()) / len(y_test)
                 for s in seuils]
        st.markdown("**Coût moyen selon le seuil**")
        st.line_chart(pd.DataFrame({"seuil": seuils, "coût moyen": couts}).set_index("seuil"))
    with d:
        st.markdown("**Clients à contacter en priorité**")
        liste = X_test[["tenure", "Contract", "InternetService", "PaymentMethod", "MonthlyCharges"]].copy()
        liste.insert(0, "client", id_test)
        liste.insert(1, "score", p.round(3))
        liste["réalité"] = np.where(y_test == 1, "parti", "resté")
        liste = liste[pred == 1].sort_values("score", ascending=False)
        st.dataframe(liste, hide_index=True, height=480,
                     column_config={"score": st.column_config.ProgressColumn("score", min_value=0, max_value=1,
                                                                             format="%.2f")})
        st.download_button("Télécharger la liste (CSV)", liste.to_csv(index=False), "clients_a_contacter.csv")

# ---------------------------------------------------------------------------
# Onglet 3 : résultats
# ---------------------------------------------------------------------------
with tab_resultats:
    st.markdown("**Performance sur le jeu de test (seuil 0,5)** — les trois modèles sont statistiquement "
                "équivalents ; la régression logistique est retenue pour sa simplicité et son interprétabilité.")
    st.dataframe(pd.read_csv(REPORTS_DIR / "evaluation_test_seuil_05.csv", index_col=0).round(3))
    figures = [("eval_roc_pr.png", "Courbes ROC et précision-rappel"),
               ("eval_matrices_confusion.png", "Matrices de confusion"),
               ("eval_cout_seuil.png", "Coût selon le seuil"),
               ("eval_coefficients_logreg.png", "Coefficients de la régression logistique"),
               ("eval_importance_permutation.png", "Importance par permutation"),
               ("eval_calibration.png", "Calibration")]
    for i in range(0, len(figures), 2):
        cols = st.columns(2)
        for col, (f, titre) in zip(cols, figures[i:i + 2]):
            if (REPORTS_DIR / "figures" / f).exists():
                col.markdown(f"**{titre}**")
                col.image(str(REPORTS_DIR / "figures" / f), width="stretch")
