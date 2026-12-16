# Bonus — Application Churn Radar, code réutilisable et déploiement

Branche : `bonus-application`

Ce bonus transforme le modèle de la partie 5 en un outil utilisable par une équipe de fidélisation :

1. **Code réutilisable** dans `src/churn/`, avec des tests automatiques ;
2. **Application web** Streamlit (analyse d'un client, portefeuille, pilotage, présentation du modèle) ;
3. **Déploiement** : image Docker et intégration continue GitHub Actions ;
4. **Tableau de bord de pilotage** : bénéfice d'une campagne de rétention selon les coûts de l'entreprise.

## 1. Lancer l'application

```bash
pip install -r requirements.txt
streamlit run app/streamlit_app.py
```

L'application s'ouvre sur <http://localhost:8501>.

## 2. Les pages

| Page | Pour qui | Ce qu'elle fait |
|---|---|---|
| **Accueil** | tous | Promesse, parcours, chiffres clés du modèle |
| **Client** | conseiller | Formulaire en 3 onglets, indice de risque mis à jour en direct, facteurs qui expliquent le score, actions recommandées, simulation « et si on agissait ? » (score avant/après chaque action) |
| **Portefeuille** | responsable fidélisation | Jeu de démonstration ou import CSV, filtres, classement par risque, export des clients à contacter, explication d'un client en cliquant sa ligne |
| **Pilotage** | direction | Hypothèses (valeur d'un client, coût d'une action, taux de réussite), bénéfice net, ROI, seuil optimal, courbe de gain, taux de départ par décile et par segment |
| **Modèle** | tous | Comparaison des 3 modèles, lecture du score, limites |

Le **jeu de démonstration** est le jeu de test des parties 3 à 5 : 1 409 clients jamais vus à l'entraînement.

## 3. Choix de conception

### Fidélité au modèle

- `src/churn/features.py` reprend **à l'identique** la création de variables du notebook 03. Un test vérifie que le fichier brut redonne exactement `notebooks/outputs/telco_clean_features.csv`.
- Un test de bout en bout part du fichier brut, recalcule les scores et retrouve **les chiffres de la partie 5** (ROC-AUC 0,846, F1 0,629).
- Le seuil de décision (0,37) est lu dans `reports/evaluation_seuil_final.csv`.

### Explication d'un score

Pour une régression logistique, l'écart de score entre un client et un client moyen se décompose exactement en une somme de contributions `coefficient × (valeur − valeur moyenne)`, regroupées par variable d'origine. Pas besoin de SHAP. La moyenne de référence est stockée dans `models/reference_means.csv` (58 moyennes, aucune donnée client), régénérable avec :

```bash
python -c "import sys; sys.path.insert(0, 'src'); from churn import reference; reference.main()"
```

### Honnêteté de l'affichage

- On parle d'**indice de risque** sur 100 et non de probabilité : les probabilités sont gonflées par `class_weight="balanced"` (partie 5, section 4).
- Les facteurs et les simulations sont présentés comme des **associations**, à valider par un test terrain.
- Le tableau de bord rappelle que ses montants dépendent des hypothèses saisies, et que son seuil « optimal » est calculé sur le jeu de test (en production, il se fixe sur des données de validation).
- Le rapport de coûts est déduit des hypothèses : `valeur d'un client × taux de réussite ÷ coût d'une action`. Les valeurs par défaut (600 €, 25 %, 30 €) redonnent le rapport de 5 de la partie 5.

### Design

- Palette inspirée de la charte Orange : orange `#FF7900`, noir, gris, couleurs d'appoint (bleu, vert, jaune, violet). **Aucun logo ni nom commercial n'est repris**, et le pied de page précise que l'application n'est pas un produit Orange.
- Barre de navigation flottante (effet verre dépoli), cartes flottantes animées dans le hero, bouton d'action flottant, panneau de résultat qui reste visible au défilement, jauge et compteurs animés, transitions au survol.
- Accessibilité : texte noir sur orange (contraste 6,9:1), orange jamais utilisé pour du petit texte sur fond blanc, titres avec rôles ARIA, valeurs animées doublées d'un texte lisible par les lecteurs d'écran, animations coupées si le système demande de réduire les mouvements.
- Responsive : sur mobile, la navigation défile horizontalement et le score passe avant le formulaire.

## 4. Structure ajoutée

```
app/
├── streamlit_app.py     # point d'entrée, navigation, barre flottante
├── theme.py             # design system (CSS, composants, thème des graphiques)
├── common.py            # modèle en cache, panneau de résultat, graphiques partagés
├── requirements.txt     # dépendances minimales (Docker, Streamlit Cloud)
└── views/               # accueil, predire, portefeuille, pilotage, modele
src/churn/
├── features.py          # nettoyage et variables (copie de la partie 3)
├── scoring.py           # modèle, indice, niveaux de risque, explication, actions, simulations
├── business.py          # coût, seuil optimal, bilan de campagne
├── data.py              # jeu de démonstration (même découpage que les parties 3-5)
└── reference.py         # génère models/reference_means.csv
tests/                   # 28 tests : variables, scoring, calculs métier, pages de l'application
.streamlit/config.toml   # thème
Dockerfile, .dockerignore, .github/workflows/ci.yml
```

## 5. Tests

```bash
pytest -q
```

28 tests :
- variables identiques à la partie 3 et même découpage ;
- résultats de la partie 5 retrouvés ;
- cohérence de l'explication (la somme des contributions est égale à l'écart de score) ;
- calculs métier ;
- les 5 pages s'exécutent sans erreur, et charger un profil type change bien le niveau de risque.

## 6. Déploiement

### Docker

```bash
docker build -t churn-radar .
docker run -p 8501:8501 -v "$(pwd)/data/raw:/app/data/raw:ro" churn-radar
```

Les données brutes **ne sont pas copiées dans l'image**, car leur licence n'autorise pas la redistribution (partie 1). Sans le volume, les pages Client, Portefeuille (import CSV) et Modèle fonctionnent, et la page Pilotage affiche un message.

### Intégration continue

`.github/workflows/ci.yml` lance les tests à chaque push sur `main` et à chaque Pull Request, puis construit l'image Docker et vérifie que l'application démarre (point de santé `/_stcore/health`).

### Mise en ligne

**Streamlit Community Cloud** (gratuit) : *New app* → dépôt, branche `main`, fichier `app/streamlit_app.py`. Le fichier `app/requirements.txt` est utilisé automatiquement.

**Attention, à décider en groupe avant une mise en ligne publique :**
- une application publique donnerait accès au jeu de démonstration (pages Portefeuille et Pilotage), donc à des données dont la licence interdit la redistribution publique. Il faut soit restreindre l'accès (application privée, invitations), soit retirer `data/raw` du déploiement ;
- le dépôt est privé : Streamlit Cloud doit être autorisé à y accéder.

## 7. Limites du bonus

- L'application reprend les limites du modèle (partie 5, section 8).
- Les fichiers importés sont traités en mémoire, sans authentification ni journalisation : suffisant pour une démonstration, pas pour des données clients réelles en production.
- L'image Docker n'a pas pu être construite sur le poste de développement (moteur Docker arrêté). Elle est construite et testée par la CI.
