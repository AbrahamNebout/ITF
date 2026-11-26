import os
import time
import joblib

import numpy as np
import pandas as pd

from sklearn.model_selection import (
    train_test_split,
    RandomizedSearchCV
)

from sklearn.compose import ColumnTransformer

from sklearn.preprocessing import OneHotEncoder

from sklearn.impute import SimpleImputer

from sklearn.pipeline import Pipeline

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    classification_report
)

from sklearn.ensemble import RandomForestClassifier

from xgboost import XGBClassifier

from lightgbm import LGBMClassifier


# ============================================================
# CONFIG
# ============================================================

DATA_PATH = "data/raw/bank_customer_churn.csv"

MODEL_DIR = "models"

REPORT_DIR = "reports"

RANDOM_STATE = 42


os.makedirs(
    MODEL_DIR,
    exist_ok=True
)

os.makedirs(
    REPORT_DIR,
    exist_ok=True
)


# ============================================================
# LOAD DATA
# ============================================================

print("\nChargement des données...")

df = pd.read_csv(
    DATA_PATH
)

print(
    f"Dataset : {df.shape}"
)


# ============================================================
# DROP VARIABLES NON UTILISEES
# ============================================================

DROP_COLUMNS = [

    "customer_id",

    "customer_since",

    "last_transaction_date",

    # Cible
    "churn"
]


X = df.drop(
    columns=DROP_COLUMNS
)

y = df["churn"]


# ============================================================
# IDENTIFICATION TYPES
# ============================================================

categorical_features = (
    X
    .select_dtypes(
        include=["object"]
    )
    .columns
    .tolist()
)


numeric_features = (
    X
    .select_dtypes(
        exclude=["object"]
    )
    .columns
    .tolist()
)


print(
    f"Variables numériques : "
    f"{len(numeric_features)}"
)

print(
    f"Variables catégorielles : "
    f"{len(categorical_features)}"
)


# ============================================================
# TRAIN / TEST
# ============================================================

X_train, X_test, y_train, y_test = train_test_split(

    X,
    y,

    test_size=0.20,

    random_state=RANDOM_STATE,

    stratify=y
)


print(
    f"Train : {X_train.shape}"
)

print(
    f"Test  : {X_test.shape}"
)


# ============================================================
# PREPROCESSING
# ============================================================

numeric_pipeline = Pipeline([

    (
        "imputer",
        SimpleImputer(
            strategy="median"
        )
    )
])


categorical_pipeline = Pipeline([

    (
        "imputer",
        SimpleImputer(
            strategy="most_frequent"
        )
    ),

    (
        "encoder",
        OneHotEncoder(
            handle_unknown="ignore",
            sparse_output=True
        )
    )
])


preprocessor = ColumnTransformer([

    (
        "numeric",
        numeric_pipeline,
        numeric_features
    ),

    (
        "categorical",
        categorical_pipeline,
        categorical_features
    )
])


# ============================================================
# MODELES
# ============================================================

models = {

    "Random Forest":

        RandomForestClassifier(

            n_estimators=300,

            max_depth=15,

            min_samples_leaf=5,

            n_jobs=-1,

            random_state=RANDOM_STATE
        ),


    "XGBoost":

        XGBClassifier(

            n_estimators=400,

            max_depth=8,

            learning_rate=0.08,

            subsample=0.8,

            colsample_bytree=0.8,

            eval_metric="logloss",

            tree_method="hist",

            n_jobs=-1,

            random_state=RANDOM_STATE
        ),


    "LightGBM":

        LGBMClassifier(

            n_estimators=400,

            learning_rate=0.05,

            num_leaves=31,

            max_depth=-1,

            subsample=0.8,

            colsample_bytree=0.8,

            n_jobs=-1,

            random_state=RANDOM_STATE,

            verbose=-1
        )
}


# ============================================================
# ENTRAINEMENT
# ============================================================

results = []

trained_models = {}


for model_name, model in models.items():

    print("\n")
    print("=" * 70)
    print(f"ENTRAINEMENT : {model_name}")
    print("=" * 70)

    start = time.time()


    pipeline = Pipeline([

        (
            "preprocessor",
            preprocessor
        ),

        (
            "model",
            model
        )
    ])


    pipeline.fit(
        X_train,
        y_train
    )


    elapsed = time.time() - start


    # --------------------------------------------------------
    # PREDICTIONS
    # --------------------------------------------------------

    predictions = pipeline.predict(
        X_test
    )


    probabilities = pipeline.predict_proba(
        X_test
    )[:, 1]


    # --------------------------------------------------------
    # METRICS
    # --------------------------------------------------------

    accuracy = accuracy_score(
        y_test,
        predictions
    )

    precision = precision_score(
        y_test,
        predictions
    )

    recall = recall_score(
        y_test,
        predictions
    )

    f1 = f1_score(
        y_test,
        predictions
    )

    auc = roc_auc_score(
        y_test,
        probabilities
    )


    print(
        f"Accuracy  : {accuracy:.4f}"
    )

    print(
        f"Precision : {precision:.4f}"
    )

    print(
        f"Recall    : {recall:.4f}"
    )

    print(
        f"F1        : {f1:.4f}"
    )

    print(
        f"ROC-AUC   : {auc:.4f}"
    )

    print(
        f"Temps     : {elapsed:.2f}s"
    )


    results.append({

        "model": model_name,

        "accuracy": accuracy,

        "precision": precision,

        "recall": recall,

        "f1": f1,

        "roc_auc": auc,

        "training_time_seconds":
            elapsed
    })


    trained_models[
        model_name
    ] = pipeline


# ============================================================
# COMPARAISON
# ============================================================

results_df = pd.DataFrame(
    results
)


results_df = results_df.sort_values(
    "roc_auc",
    ascending=False
)


print("\n")
print("=" * 70)
print("COMPARAISON DES MODELES")
print("=" * 70)

print(
    results_df.to_string(
        index=False
    )
)


results_df.to_csv(
    f"{REPORT_DIR}/model_comparison.csv",
    index=False
)


# ============================================================
# MEILLEUR MODELE
# ============================================================

best_model_name = (
    results_df
    .iloc[0]["model"]
)


best_model = trained_models[
    best_model_name
]


print("\n")
print(
    f"🏆 MEILLEUR MODELE : "
    f"{best_model_name}"
)


# ============================================================
# SAUVEGARDE
# ============================================================

for name, model in trained_models.items():

    filename = (
        name
        .lower()
        .replace(" ", "_")
        + ".joblib"
    )

    joblib.dump(
        model,
        f"{MODEL_DIR}/{filename}"
    )


joblib.dump(
    best_model,
    f"{MODEL_DIR}/best_model.joblib"
)


joblib.dump(
    {
        "numeric_features":
            numeric_features,

        "categorical_features":
            categorical_features
    },
    f"{MODEL_DIR}/feature_columns.joblib"
)


print("\nModèles sauvegardés.")

print(
    f"Meilleur modèle : "
    f"{MODEL_DIR}/best_model.joblib"
)


# ============================================================
# RAPPORT
# ============================================================

predictions = best_model.predict(
    X_test
)


print("\n")
print(
    classification_report(
        y_test,
        predictions,
        target_names=[
            "Stable",
            "Churn"
        ]
    )
)