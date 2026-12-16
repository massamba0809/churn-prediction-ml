"""Point d'entrée : `streamlit run app/streamlit_app.py`.

Définit la navigation, le thème et la barre flottante, puis exécute la page choisie.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "app"))

import streamlit as st  # noqa: E402

import theme  # noqa: E402

st.set_page_config(page_title="Churn Radar", page_icon="🟧", layout="wide", initial_sidebar_state="collapsed")

VIEWS = ROOT / "app" / "views"
home = st.Page(VIEWS / "accueil.py", title="Accueil", url_path="accueil", default=True)
predict = st.Page(VIEWS / "predire.py", title="Analyser un client", url_path="client")
portfolio = st.Page(VIEWS / "portefeuille.py", title="Portefeuille", url_path="portefeuille")
steering = st.Page(VIEWS / "pilotage.py", title="Pilotage", url_path="pilotage")
about = st.Page(VIEWS / "modele.py", title="Le modèle", url_path="modele")
st.session_state["_pages"] = {"home": home, "predict": predict, "portfolio": portfolio, "steering": steering, "about": about}

current = st.navigation([home, predict, portfolio, steering, about], position="hidden")
theme.inject_css()

with st.container(key="topnav"):
    cols = st.columns([2.6, 1, 1.35, 1.2, 1.05, 1.05])
    with cols[0]:
        theme.html('<div class="brand"><div class="brand-mark">CR</div><div>Churn Radar<small>Fidélisation prédictive</small></div></div>')
    for col, page, label in zip(cols[1:], [home, predict, portfolio, steering, about],
                                ["Accueil", "Client", "Portefeuille", "Pilotage", "Modèle"]):
        with col, st.container(key="nav_active" if page is current else f"nav_{page.url_path or 'home'}"):
            st.page_link(page, label=label)

if current is not predict:
    with st.container(key="fab"):
        st.page_link(predict, label="Analyser un client", icon=":material/bolt:")

current.run()
theme.footer()
