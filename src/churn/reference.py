"""Génère ``models/reference_means.csv`` : moyenne des variables transformées du train.

Ce fichier d'agrégats permet d'expliquer un score sans embarquer les données brutes.
Usage : ``python -m churn.reference`` (à relancer si le modèle ou le prétraitement change).
"""
from . import data, scoring


def main() -> None:
    model = scoring.load_model()
    train, _ = data.split_train_test()
    means = model.named_steps["prep"].transform(data.model_inputs(train)).mean()
    means.rename("moyenne").to_frame().to_csv(scoring.REFERENCE_FILE, float_format="%.10g")
    print(f"{len(means)} moyennes écrites dans {scoring.REFERENCE_FILE}")


if __name__ == "__main__":
    main()
