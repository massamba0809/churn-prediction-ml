"""À propos du modèle : performances, comparaison, lecture du score et limites."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import theme
from churn import scoring

theme.page_head("Le modèle", "Ce qu'il fait, ce qu'il vaut et ce qu'il ne sait pas faire.")
perf = scoring.performance_summary()

k = st.columns(4, gap="medium")
k[0].markdown(theme.kpi("Algorithme", "Logistique", "régression, C = 0,01, classes pondérées", theme.ORANGE, 0), unsafe_allow_html=True)
k[1].markdown(theme.kpi("Variables", "", "58 après encodage (43 en entrée)", theme.BLUE, 1, count=58), unsafe_allow_html=True)
k[2].markdown(theme.kpi("Seuil de décision", f"{scoring.load_threshold():.2f}".replace(".", ","), "rapport de coûts de 5 (partie 5)",
                        theme.GREEN, 2), unsafe_allow_html=True)
k[3].markdown(theme.kpi("Qualité (AUC)", f"{perf['roc_auc']:.3f}".replace(".", ","), "sur 1 409 clients de test", theme.PURPLE, 3),
              unsafe_allow_html=True)

theme.section_title("Les trois modèles comparés", "même niveau de performance : le plus simple a été retenu")
try:
    test = pd.read_csv(scoring.REPORTS_DIR / "evaluation_test_seuil_05.csv", index_col=0)
    cv = pd.read_csv(scoring.REPORTS_DIR / "tableau_comparatif_experiences.csv").set_index("experience")
    names = {"Régression logistique": "Régression logistique optimisée", "Forêt aléatoire": "Forêt aléatoire optimisée",
             "Arbre de décision": "Arbre de décision optimisé"}
    a, b = st.columns(2, gap="medium")
    with a:
        fig = go.Figure()
        fig.add_trace(go.Bar(name="Validation croisée", x=list(names), y=[cv.loc[v, "f1_moy"] for v in names.values()],
                             marker=dict(color="#CCCCCC"), error_y=dict(type="data", array=[cv.loc[v, "f1_std"] for v in names.values()],
                                                                       color="#333")))
        fig.add_trace(go.Bar(name="Test", x=list(names), y=test["f1"].reindex(list(names)), marker=dict(color=theme.ORANGE)))
        fig.update_layout(barmode="group", title="F1 de la classe « départ » : validation croisée et test",
                          yaxis=dict(range=[0.5, 0.7], title="F1"), bargap=0.35)
        theme.plot(fig, 340, key="f1_compare")
    with b:
        fig = go.Figure()
        for label, col, color in [("AUC", "roc_auc", "#000000"), ("Recall", "recall", theme.ORANGE), ("Précision", "precision", theme.BLUE)]:
            fig.add_trace(go.Bar(name=label, x=list(names), y=test[col].reindex(list(names)), marker=dict(color=color)))
        fig.update_layout(barmode="group", title="Résultats sur le jeu de test (seuil 0,5)", yaxis=dict(range=[0, 1]), bargap=0.3)
        theme.plot(fig, 340, key="test_metrics")
except (OSError, KeyError):
    st.info("Les tableaux de résultats ne sont pas disponibles dans ce déploiement.")

theme.section_title("Lire un score", "ce que signifie l'indice")
l1, l2, l3 = st.columns(3, gap="medium")
l1.markdown(theme.icon_card("🧭", "Un classement, pas une probabilité",
            "Le modèle gonfle le risque pour ne pas rater de départs. 60/100 ne veut pas dire 60 % de chances de partir : "
            "il veut dire « plus à risque » que les clients plus bas.", 0), unsafe_allow_html=True)
l2.markdown(theme.icon_card("⚖️", "Le seuil traduit un coût",
            "Sous 0,37, un client n'est pas contacté. Plus un départ raté coûte cher par rapport à un contact inutile, "
            "plus le seuil baisse et plus on contacte de monde.", 1), unsafe_allow_html=True)
l3.markdown(theme.icon_card("🔍", "Association, pas causalité",
            "Les facteurs affichés sont des corrélations observées. Avant de généraliser une action, testez-la sur un groupe "
            "témoin.", 2), unsafe_allow_html=True)

theme.section_title("Limites à connaître", "par honnêteté")
st.markdown("""
- **Plus d'une alerte sur deux est inutile** : à ce seuil, 46 % seulement des clients signalés partent vraiment. C'est le prix d'une détection d'environ 9 départs sur 10.
- **Les départs « imprévisibles »** (concurrence, déménagement, insatisfaction) ne laissent aucune trace dans les 19 variables : les clients ratés ressemblent à des clients stables.
- **Le plafond du modèle est atteint** : régression logistique, forêt et arbre donnent le même résultat (F1 ≈ 0,63) ; seules de nouvelles données (réclamations, usage, prix des concurrents) l'amélioreraient.
- **Données de 2018, sans dimension temporelle** : rien ne garantit que le modèle tienne dans le temps. Il faudrait surveiller sa dérive.
- **Hypothèses de coût** : les montants du tableau de bord sont les vôtres, pas des mesures.
""")
theme.html('<div class="tip">Méthode, tableaux complets et analyse des erreurs : <code>docs/partie-4-entrainement-optimisation.md</code> '
           "et <code>docs/partie-5-evaluation.md</code>.</div>")
