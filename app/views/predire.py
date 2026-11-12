"""Analyse d'un client : formulaire, indice de risque en direct, explication et simulation d'actions."""
import pandas as pd
import streamlit as st

import common
import theme
from churn import scoring

DEFAULTS = dict(gender="Female", senior=False, partner=False, dependents=False, tenure=12, contract="Month-to-month",
                paperless=True, payment="Electronic check", monthly=70.0, phone=True, multiple=False, internet="Fiber optic",
                security=False, backup=False, protection=False, support=False, tv=False, movies=False, override=False,
                total=840.0)

PRESETS = {
    "Client à risque": dict(tenure=3, contract="Month-to-month", payment="Electronic check", internet="Fiber optic", monthly=79.0,
                            security=False, support=False, backup=False, protection=False, tv=True, movies=True,
                            partner=False, dependents=False, paperless=True),
    "Client fidèle": dict(tenure=60, contract="Two year", payment="Bank transfer (automatic)", internet="DSL", monthly=58.0,
                          security=True, support=True, backup=True, protection=True, tv=False, movies=False,
                          partner=True, dependents=True, paperless=False),
    "Nouveau client fibre": dict(tenure=1, contract="One year", payment="Credit card (automatic)", internet="Fiber optic",
                                 monthly=95.0, security=False, support=False, backup=True, protection=False, tv=True,
                                 movies=True, partner=False, dependents=False, paperless=True),
}

for k, v in DEFAULTS.items():
    st.session_state.setdefault(f"c_{k}", v)


def apply_preset(name: str) -> None:
    for k, v in {**DEFAULTS, **PRESETS[name]}.items():
        st.session_state[f"c_{k}"] = v
    st.toast(f"Profil « {name} » chargé", icon="✅")


def fr(options: dict):
    return lambda v: options.get(v, v)


theme.page_head("Analyser un client", "Décrivez le client : l'indice de risque se met à jour à chaque changement.")

# --- profils types
theme.html('<div style="font-size:12.5px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#595959;margin-bottom:6px">'
           "Démarrer avec un profil type</div>")
pcols = st.columns([1, 1, 1, 2.2])
for col, name in zip(pcols, PRESETS):
    col.button(name, on_click=apply_preset, args=(name,), width="stretch", key=f"preset_{name}")
st.markdown("")

left, right = st.columns([1.35, 1], gap="large")

with left:
    with st.container(key="form_card"):
        t_profil, t_contrat, t_services = st.tabs(["① Profil", "② Contrat & facturation", "③ Services"])
        with t_profil:
            g1, g2 = st.columns(2)
            g1.selectbox("Genre", ["Female", "Male"], key="c_gender", format_func=fr({"Female": "Femme", "Male": "Homme"}))
            g2.toggle("Client senior (65 ans et +)", key="c_senior")
            g3, g4 = st.columns(2)
            g3.toggle("En couple", key="c_partner")
            g4.toggle("Personnes à charge", key="c_dependents")
        with t_contrat:
            st.slider("Ancienneté (mois)", 0, 72, key="c_tenure", help="Nombre de mois depuis la souscription.")
            st.radio("Type de contrat", ["Month-to-month", "One year", "Two year"], key="c_contract", horizontal=True,
                     format_func=fr({"Month-to-month": "Mensuel", "One year": "1 an", "Two year": "2 ans"}))
            p1, p2 = st.columns(2)
            p1.selectbox("Mode de paiement", ["Electronic check", "Mailed check", "Bank transfer (automatic)",
                                              "Credit card (automatic)"], key="c_payment", format_func=scoring.value_label)
            p2.number_input("Mensualité (€)", 15.0, 125.0, step=0.5, key="c_monthly")
            st.toggle("Facture dématérialisée", key="c_paperless")
            st.checkbox("Saisir le total facturé (sinon estimé : ancienneté × mensualité)", key="c_override")
            if st.session_state["c_override"]:
                st.number_input("Total facturé (€)", 0.0, 9000.0, step=10.0, key="c_total")
        with t_services:
            phone = st.toggle("Téléphonie", key="c_phone")
            internet = st.radio("Accès internet", ["DSL", "Fiber optic", "No"], key="c_internet", horizontal=True,
                                format_func=fr({"DSL": "DSL", "Fiber optic": "Fibre optique", "No": "Aucun"}))
            st.toggle("Plusieurs lignes", key="c_multiple", disabled=not phone)
            if internet == "No":
                st.info("Sans accès internet, les options en ligne ne sont pas disponibles.")
            o1, o2, o3 = st.columns(3)
            off = internet == "No"
            o1.toggle("Sécurité en ligne", key="c_security", disabled=off)
            o2.toggle("Sauvegarde en ligne", key="c_backup", disabled=off)
            o3.toggle("Protection appareils", key="c_protection", disabled=off)
            o1.toggle("Support technique", key="c_support", disabled=off)
            o2.toggle("Streaming TV", key="c_tv", disabled=off)
            o3.toggle("Streaming films", key="c_movies", disabled=off)


def yes_no(flag: bool, unavailable: bool = False, label: str = "No internet service") -> str:
    return label if unavailable else ("Yes" if flag else "No")


s = st.session_state
no_net = s["c_internet"] == "No"
total = s["c_total"] if s["c_override"] else round(s["c_tenure"] * s["c_monthly"], 2)
client = pd.DataFrame([{
    "gender": s["c_gender"], "SeniorCitizen": "Yes" if s["c_senior"] else "No", "Partner": "Yes" if s["c_partner"] else "No",
    "Dependents": "Yes" if s["c_dependents"] else "No", "tenure": s["c_tenure"],
    "PhoneService": "Yes" if s["c_phone"] else "No",
    "MultipleLines": yes_no(s["c_multiple"], not s["c_phone"], "No phone service"),
    "InternetService": s["c_internet"], "OnlineSecurity": yes_no(s["c_security"], no_net),
    "OnlineBackup": yes_no(s["c_backup"], no_net), "DeviceProtection": yes_no(s["c_protection"], no_net),
    "TechSupport": yes_no(s["c_support"], no_net), "StreamingTV": yes_no(s["c_tv"], no_net),
    "StreamingMovies": yes_no(s["c_movies"], no_net), "Contract": s["c_contract"],
    "PaperlessBilling": "Yes" if s["c_paperless"] else "No", "PaymentMethod": s["c_payment"],
    "MonthlyCharges": s["c_monthly"], "TotalCharges": total}])

threshold = scoring.load_threshold()
score, level, contrib, actions = common.result_panel(client, threshold)

with right:
    theme.html('<span class="sticky-anchor"></span>')
    common.render_result(score, level, threshold, actions)

with left:
    theme.section_title("Pourquoi ce score ?", "comparé à un client moyen")
    st.plotly_chart(common.contributions_chart(contrib).update_layout(height=400, title=None), width="stretch",
                    config={"displayModeBar": False}, key="contrib_chart")
    st.caption("Orange : pousse vers le départ. Bleu : retient le client. Ce sont des associations observées dans les "
               "données, pas des causes démontrées.")


theme.section_title("Et si on agissait ?", "score estimé après chaque action possible")
theme.html(common.lever_cards(scoring.simulate_levers(common.get_model(), client)))
st.caption("Estimation du modèle : l'effet réel d'une offre doit être validé par un test terrain (groupe témoin).")
