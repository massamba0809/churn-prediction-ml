"""Page d'accueil : promesse, parcours et chiffres clés du modèle."""
import streamlit as st

import theme
from churn import scoring

pages = st.session_state["_pages"]
perf = scoring.performance_summary()

with st.container(key="hero"):
    theme.html(f"""
    <span class="blob b1"></span><span class="blob b2"></span><span class="blob b3"></span>
    <div class="float-stack" aria-hidden="true">
      <div class="fcard" style="--i:0"><div class="k">Départs détectés</div>
        <div class="v"><b>{perf['recall'] * 100:.0f}</b> %</div><div class="s">sur des clients jamais vus</div></div>
      <div class="fcard" style="--i:1"><div class="k">Qualité du classement</div>
        <div class="v">AUC <b>{perf['roc_auc']:.2f}</b></div><div class="s">1,00 = parfait, 0,50 = hasard</div></div>
      <div class="fcard" style="--i:2"><div class="k">Clients testés</div>
        <div class="v"><b>{theme.fmt_int(perf['n_test'])}</b></div><div class="s">validation indépendante</div></div>
    </div>
    <span class="eyebrow">Fidélisation prédictive</span>
    <div class="hero-title" role="heading" aria-level="1">Repérez les clients <em>avant</em> qu'ils ne partent.</div>
    <p class="hero-sub">Un score de risque par client, les raisons derrière ce score et les actions les plus efficaces :
    pour concentrer vos efforts de rétention là où ils comptent.</p>
    """)
    c1, c2, _ = st.columns([1.35, 1.45, 1.2])
    with c1:
        st.page_link(pages["predict"], label="Analyser un client", icon=":material/bolt:")
    with c2:
        with st.container(key="hero-ghost"):
            st.page_link(pages["portfolio"], label="Voir le portefeuille", icon=":material/table_view:")

theme.section_title("Trois outils, un même modèle", "du client isolé à la vision d'ensemble")
a, b, c = st.columns(3, gap="medium")
a.markdown(theme.icon_card("🎯", "Analyser un client", "Saisissez un profil et obtenez un indice de risque, les facteurs "
           "qui le font monter ou baisser, et des actions simulées avant/après.", 0), unsafe_allow_html=True)
b.markdown(theme.icon_card("📋", "Prioriser le portefeuille", "Importez vos clients, classez-les par risque, filtrez "
           "et exportez la liste des clients à contacter.", 1), unsafe_allow_html=True)
c.markdown(theme.icon_card("📊", "Piloter la rétention", "Réglez vos coûts et votre taux de succès : le tableau de "
           "bord trouve le seuil le plus rentable et chiffre le bénéfice de la campagne.", 2), unsafe_allow_html=True)

theme.section_title("Comment ça marche", "en trois étapes")
s1, s2, s3 = st.columns(3, gap="medium")
s1.markdown(theme.step_card(1, "On décrit le client", "19 informations : contrat, ancienneté, services, facturation. "
            "Le même prétraitement qu'à l'entraînement est appliqué automatiquement.", 0), unsafe_allow_html=True)
s2.markdown(theme.step_card(2, "Le modèle calcule un indice", "Une régression logistique, choisie pour sa lisibilité : "
            "chaque variable pèse un poids qu'on peut montrer et expliquer.", 1), unsafe_allow_html=True)
s3.markdown(theme.step_card(3, "On agit sur les bons clients", "Au-dessus du seuil de décision, le client est à contacter. "
            "Le seuil traduit le coût d'un départ raté contre celui d'un contact inutile.", 2), unsafe_allow_html=True)

theme.section_title("Ce que vaut le modèle", "mesuré sur des clients jamais vus à l'entraînement")
k1, k2, k3, k4 = st.columns(4, gap="medium")
k1.markdown(theme.kpi("Départs détectés", " %", "des clients qui sont réellement partis", theme.ORANGE, 0,
                      count=perf["recall"] * 100), unsafe_allow_html=True)
k2.markdown(theme.kpi("Précision des alertes", " %", "des clients signalés partent vraiment", theme.BLUE, 1,
                      count=perf["precision"] * 100), unsafe_allow_html=True)
k3.markdown(theme.kpi("Qualité du classement", f"{perf['roc_auc']:.2f}".replace(".", ","),
                      "AUC : 1 = parfait, 0,5 = hasard", theme.GREEN, 2), unsafe_allow_html=True)
k4.markdown(theme.kpi("Clients d'apprentissage", theme.fmt_int(perf["n_train"]), "7 043 clients au total", theme.PURPLE, 3),
            unsafe_allow_html=True)

st.markdown("")
theme.html("""<div class="tip reveal"><b>À savoir.</b> Le modèle détecte environ 9 départs sur 10, au prix de nombreuses alertes
inutiles (moins d'une alerte sur deux se confirme) : c'est le choix voulu quand rater un départ coûte bien plus cher qu'un appel de
fidélisation. Les raisons de départ absentes des données (concurrence, déménagement) restent invisibles. Détails dans
« Le modèle ».</div>""")
