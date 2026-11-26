import joblib
import pandas as pd


MODEL_PATH = "models/best_model.joblib"


model = joblib.load(
    MODEL_PATH
)


def predict_churn(client_data):

    """
    Prédit le risque de churn
    d'un ou plusieurs clients.
    """

    if isinstance(
        client_data,
        dict
    ):

        client_data = pd.DataFrame(
            [client_data]
        )


    probabilities = (
        model.predict_proba(
            client_data
        )[:, 1]
    )


    predictions = (
        probabilities >= 0.50
    ).astype(int)


    result = client_data.copy()

    result["churn_probability"] = (
        probabilities
    )

    result["churn_prediction"] = (
        predictions
    )


    result["risk_level"] = pd.cut(

        probabilities,

        bins=[
            0,
            0.30,
            0.60,
            1.0
        ],

        labels=[
            "Stable",
            "A risque",
            "Risque élevé"
        ],

        include_lowest=True
    )


    return result