# Prédiction du churn client — Projet Machine Learning

Projet de groupe (5 membres) : prédire quels clients d'un opérateur télécom risquent de résilier leur abonnement (*churn*) à partir de leurs caractéristiques et de leur historique, puis en tirer des recommandations métier.

- **Données** : *Telco Customer Churn* (IBM, Kaggle) : 7 043 clients × 21 colonnes, fichier `data/raw/telco_customer_churn.csv`
- **Tâche** : classification binaire supervisée, cible `Churn` (Yes / No)
- **Modèle final** : régression logistique, avec un seuil de décision de **0,37** choisi par minimisation du coût

---

## Démarrage rapide (5 minutes)

### 1. Prérequis

- **Python 3.12** (vérifier avec `python3 --version`)
- **Git**
- Un compte GitHub ajouté comme collaborateur du dépôt

### 2. Récupérer le projet

Première fois :

```bash
git clone https://github.com/massamba0809/churn-prediction-ml.git
cd churn-prediction-ml
```

Si vous avez déjà le dépôt, mettez-le à jour :

```bash
cd churn-prediction-ml
git checkout main
git pull origin main
```

### 3. Créer l'environnement et installer les dépendances

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

> ⚠️ **Ne changez pas les versions de `requirements.txt`.** Les modèles `.joblib` ne se rechargent qu'avec la même version de scikit-learn (1.9.1) et d'imbalanced-learn (0.14.2). Une autre version provoque des erreurs ou des avertissements au chargement.

À chaque nouvelle session, réactivez l'environnement avec `source .venv/bin/activate` (ou `.venv\Scripts\activate` sous Windows).

### 4. Lancer l'interface de démonstration

Depuis la **racine du dépôt** :

```bash
streamlit run app/app.py
```

Le navigateur s'ouvre sur http://localhost:8501. L'interface a trois onglets :

| Onglet | Contenu |
|---|---|
| 🧑 Prédire un client | Saisir le profil d'un client et obtenir son score de risque |
| 📋 Portefeuille de clients | Clients du jeu de test classés par score, avec les métriques au seuil choisi |
| 📊 Résultats du projet | Tableaux et figures de l'évaluation |

Dans la barre latérale, vous pouvez changer de modèle (régression logistique, forêt aléatoire, arbre de décision), le seuil de décision et le rapport de coûts C_FN / C_FP.

> Le score sert à **classer** les clients. Ce n'est pas une probabilité calibrée : ne pas annoncer « 75 % de risque » (voir la partie 5).

### 5. Ouvrir les notebooks

```bash
jupyter notebook notebooks/
```

Lisez-les dans l'ordre, de `01` à `05`. Chacun s'exécute de haut en bas.

---

## Structure du dépôt

```
.
├── app/
│   └── app.py                      # interface Streamlit de démonstration
├── data/
│   ├── raw/                        # données brutes (ne jamais les modifier)
│   └── processed/                  # données préparées (non versionnées)
├── docs/                           # documents de synthèse par partie
├── notebooks/
│   ├── 01_comprehension_donnees.ipynb
│   ├── 02_eda.ipynb
│   ├── 03_preprocessing.ipynb
│   ├── 04_entrainement_optimisation.ipynb
│   ├── 05_evaluation_interpretation.ipynb
│   └── outputs/                    # données transformées et preprocessor (partie 3)
├── models/                         # modèles optimisés .joblib (partie 4)
├── reports/
│   ├── figures/                    # graphiques EDA et évaluation
│   └── *.csv                       # tableaux de résultats
├── src/                            # code réutilisable
├── requirements.txt
└── README.md
```

## Pipeline du projet

| Étape | Notebook | Produit | Document |
|---|---|---|---|
| 1. Compréhension métier & données | `01_comprehension_donnees.ipynb` | Description du dataset et des variables | [`docs/partie-1-comprehension-metier.md`](docs/partie-1-comprehension-metier.md) |
| 2. Analyse exploratoire | `02_eda.ipynb` | `reports/figures/eda_*.png` | — |
| 3. Prétraitement & feature engineering | `03_preprocessing.ipynb` | `notebooks/outputs/*.csv`, `preprocessor.joblib` | — |
| 4. Entraînement & optimisation | `04_entrainement_optimisation.ipynb` | `models/*.joblib`, `reports/tableau_comparatif_experiences.csv` | [`docs/partie-4-entrainement-optimisation.md`](docs/partie-4-entrainement-optimisation.md) |
| 5. Évaluation & interprétation | `05_evaluation_interpretation.ipynb` | `reports/evaluation_*.csv`, `reports/figures/eval_*.png` | [`docs/partie-5-evaluation.md`](docs/partie-5-evaluation.md) |

Découpage train / test : 80 / 20 stratifié, `random_state=42` (test de 1 409 clients), identique dans toutes les parties et dans l'interface.

## Résultats principaux

Sur le jeu de test, au seuil 0,5 :

| Modèle | Precision | Recall | F1 | ROC-AUC |
|---|---|---|---|---|
| **Régression logistique** (finale) | 0,519 | 0,800 | 0,630 | 0,846 |
| Forêt aléatoire | 0,522 | 0,781 | 0,626 | 0,842 |
| Arbre de décision | 0,513 | 0,808 | 0,627 | 0,829 |

Les trois modèles ont des performances statistiquement équivalentes. Nous avons retenu la régression logistique parce qu'elle est la plus simple et la plus facile à interpréter.

**Seuil de décision.** On suppose qu'un client perdu coûte 5 fois plus cher qu'un contact inutile. Avec cette hypothèse, le seuil optimal (choisi sur le train) est 0,37. Sur le test, ce seuil fait passer les churners ratés de 75 à 42 (recall de 0,89), et le coût moyen baisse d'environ 7 %.

Détails, interprétation, recommandations métier et limites : [`docs/partie-5-evaluation.md`](docs/partie-5-evaluation.md).

## Reproduire les résultats

Les sorties sont déjà versionnées. Pour tout régénérer, exécutez les notebooks dans l'ordre :

```bash
cd notebooks
for nb in 0*.ipynb; do
  jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 "$nb"
done
```

---

## Équipe et responsabilités

| Membre | Responsabilité | Branche | Livrable |
|---|---|---|---|
| 1 — Massamba Fall Séne ([@Massamba0809](https://github.com/Massamba0809)) | Compréhension métier & collecte des données | `partie-1-comprehension-donnees` | Dataset choisi, description des variables, présentation du problème |
| 2 — [@sinendoye](https://github.com/sinendoye) | Analyse exploratoire (EDA) | `partie-2-eda` | Notebook EDA avec graphiques et interprétations |
| 3 — [@dinho325](https://github.com/dinho325) | Prétraitement & Feature Engineering | `partie-3-preprocessing` | Données préparées + pipeline reproductible |
| 4 — [@maigadems](https://github.com/maigadems) | Entraînement & optimisation | `partie-4-modeles` | Modèles entraînés + tableau comparatif |
| 5 — [@harounambaye](https://github.com/harounambaye) | Évaluation & interprétation | `partie-5-evaluation` | Bilan d'évaluation, interprétation, conclusion |

Chaque membre doit comprendre le pipeline complet et pouvoir présenter le projet de bout en bout.

## Règles de collaboration

1. **Ne jamais pousser directement sur `main`.** Travaillez sur une branche :
   ```bash
   git checkout main
   git pull origin main
   git checkout -b ma-branche
   ```
2. Faites des commits fréquents avec des messages clairs, par exemple `eda: distribution de tenure par churn`.
3. Poussez votre branche, puis ouvrez une **Pull Request** vers `main` :
   ```bash
   git push -u origin ma-branche
   ```
   Le groupe relit et valide la PR avant le merge.
4. Après chaque merge, chacun se remet à jour avec `git checkout main && git pull origin main`.
5. Un notebook par partie, nommé `0X_nom.ipynb`, exécutable de haut en bas.
6. Ne modifiez jamais `data/raw/`. Ne changez pas les versions de `requirements.txt` sans prévenir le groupe.

## Problèmes fréquents

| Symptôme | Solution |
|---|---|
| `ModuleNotFoundError: No module named 'streamlit'` (ou autre) | L'environnement n'est pas activé : `source .venv/bin/activate`, puis `pip install -r requirements.txt` |
| `FileNotFoundError` au lancement de l'application | Lancez la commande depuis la racine du dépôt : `streamlit run app/app.py` |
| Avertissement `InconsistentVersionWarning` ou erreur au chargement d'un `.joblib` | Mauvaise version de scikit-learn : `pip install -r requirements.txt` dans un environnement propre |
| `pip install` échoue sur numpy ou pandas | Vérifiez que vous utilisez Python 3.12 |
| Le port 8501 est déjà utilisé | `streamlit run app/app.py --server.port 8502` |
