# Prédiction du churn client — Projet Machine Learning

Projet de groupe (5 membres) : prédire quels clients risquent de résilier leur abonnement (*churn*) à partir de leurs caractéristiques et de leur historique.

## Répartition des responsabilités

| Membre | Responsabilité | Branche | Livrable |
|---|---|---|---|
| 1 — Massamba Fall Séne ([@Massamba0809](https://github.com/Massamba0809)) | Compréhension métier & collecte des données | `partie-1-comprehension-donnees` | Dataset choisi, description des variables, présentation du problème |
| 2 — [@sinendoye](https://github.com/sinendoye) | Analyse exploratoire (EDA) | `partie-2-eda` | Notebook EDA avec graphiques et interprétations |
| 3 — [@dinho325](https://github.com/dinho325) | Prétraitement & Feature Engineering | `partie-3-preprocessing` | Données préparées + pipeline reproductible |
| 4 — [@maigadems](https://github.com/maigadems) | Entraînement & optimisation | `partie-4-modeles` | Modèles entraînés + tableau comparatif |
| 5 — [@harounambaye](https://github.com/harounambaye) | Évaluation & interprétation | `partie-5-evaluation` | Bilan d'évaluation, interprétation, conclusion |

## Structure du dépôt

```
.
├── data/
│   ├── raw/          # données brutes (jamais modifiées)
│   └── processed/    # données préparées (partie 3)
├── docs/             # description du problème et des variables (partie 1)
├── notebooks/        # un notebook par partie
├── src/churn/        # code réutilisable : variables, scoring, calculs métier (bonus)
├── app/              # application web Streamlit « Churn Radar » (bonus)
├── api/              # API FastAPI de la plateforme web
├── web/              # interface React de la plateforme web
├── tests/            # tests automatiques (pytest)
├── models/           # modèles sauvegardés (partie 4)
├── reports/          # figures et tableaux de résultats
├── requirements.txt
└── README.md
```

## Installation

```bash
git clone <url-du-depot>
cd <nom-du-depot>
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt
```

## Application « Churn Radar » (bonus)

Application web qui exploite le modèle final : analyse d'un client avec explication du score, classement d'un portefeuille, tableau de bord de pilotage de la rétention.

```bash
streamlit run app/streamlit_app.py     # application sur http://localhost:8501
pytest -q                              # tests
docker build -t churn-radar .          # image Docker
```

Détails, choix de conception et déploiement : [`docs/bonus-application.md`](docs/bonus-application.md).

## Plateforme web « Churn Radar » (React + FastAPI)

Refonte de l'interface de démonstration (`app/app.py`) en plateforme web : vue d'ensemble, analyse d'un client (score, explication, actions, simulations « et si »), portefeuille priorisé avec export CSV, comparaison des modèles. L'API (`api/`) réutilise `src/churn` et les modèles de `models/` ; l'interface (`web/`) est en React, TypeScript, Tailwind CSS, Motion et Recharts.

Prérequis : Python (dépendances de `requirements.txt`) et Node.js 20 ou plus.

```bash
python lancer.py                       # une seule commande : http://localhost:8000
```

Au premier lancement, `lancer.py` installe et compile l'interface (environ une minute), puis ouvre le navigateur ; ensuite il démarre directement. Pour travailler sur le code :

```bash
# Développement : deux terminaux, rechargement automatique
uvicorn api.main:app --reload          # API sur http://localhost:8000 (doc : /api/docs)
cd web && npm install && npm run dev   # interface sur http://localhost:5173

# Production : un seul serveur
cd web && npm install && npm run build && cd ..
uvicorn api.main:app --port 8000       # plateforme complète sur http://localhost:8000
```

## Règles de collaboration

1. Chaque membre travaille **uniquement sur sa branche** (`partie-X-...`). Ne pas pousser directement sur `main`.
2. Commits fréquents, messages clairs (ex. `eda: distribution de tenure par churn`).
3. Quand un livrable est prêt, ouvrir une **Pull Request** vers `main` ; le groupe relit et valide avant de passer à l'étape suivante.
4. Avant de commencer, mettre sa branche à jour : `git pull origin main`.
5. Un notebook par partie, nommé `0X_nom.ipynb`, exécutable de haut en bas.
6. Chaque membre doit comprendre le pipeline complet et pouvoir présenter le projet.

## Ordre de travail

Partie 1 → 2 → 3 → 4 → 5. La partie 1 (dataset) est mergée en premier pour que tout le monde parte des mêmes données.
