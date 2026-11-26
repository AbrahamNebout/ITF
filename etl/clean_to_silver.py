"""
etl/clean_to_silver.py
Lit les fichiers raw depuis MinIO, nettoie, et charge dans le schéma silver.
"""
import io
import boto3
import pandas as pd
from sqlalchemy import create_engine, text
import os

BUCKET = "raw-landing"

def get_minio_client():
    return boto3.client(
        "s3",
        endpoint_url=f"http://{os.environ['MINIO_ENDPOINT']}",
        aws_access_key_id=os.environ["MINIO_ACCESS_KEY"],
        aws_secret_access_key=os.environ["MINIO_SECRET_KEY"],
    )

def get_engine():
    return create_engine(os.environ["POSTGRES_DSN"])



def iter_keys(client, prefix=""):
    paginator = client.get_paginator("list_objects_v2")
    for page in paginator.paginate(Bucket=BUCKET, Prefix=prefix):
        for obj in page.get("Contents", []):
            yield obj["Key"]


def load_referential(client, name: str) -> pd.DataFrame:
    prefix = f"shared/referentials/{name}"
    frames = []
    for key in iter_keys(client, prefix):
        body = client.get_object(Bucket=BUCKET, Key=key)["Body"].read()
        frames.append(pd.read_csv(io.BytesIO(body)))
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def load_data_type(client, data_type: str) -> pd.DataFrame:
    frames = []
    for key in iter_keys(client):
        parts = key.split("/")
        if len(parts) >= 2 and parts[1] == data_type:
            body = client.get_object(Bucket=BUCKET, Key=key)["Body"].read()
            frames.append(pd.read_csv(io.BytesIO(body)))
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def clean_bank_transactions(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    df = df.drop_duplicates(subset="transaction_id")
    df = df[df["amount"] > 0]
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df = df.dropna(subset=["timestamp", "account_id"])
    df["transaction_status"] = df["transaction_status"].str.upper().str.strip()
    return df


def clean_loan_repayments(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    df = df.drop_duplicates(subset="repayment_id")
    df["due_date"] = pd.to_datetime(df["due_date"], errors="coerce")
    df["payment_date"] = pd.to_datetime(df["payment_date"], errors="coerce")
    df["amount_paid"] = df["amount_paid"].clip(lower=0)
    df["days_overdue"] = df["days_overdue"].clip(lower=0)
    return df


def clean_insurance_operations(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    df = df.drop_duplicates(subset="operation_id")
    df = df[df["amount"] > 0]
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df = df.dropna(subset=["timestamp", "customer_id"])

    # claim_status / processing_days ne sont pertinents QUE pour les opérations
    # de type sinistre (cf. logique du générateur) — on force la cohérence ici
    # au cas où le raw contiendrait des incohérences.
    claim_ops = {"CLAIM_SUBMISSION", "CLAIM_PAYMENT"}
    df.loc[~df["operation_type"].isin(claim_ops), ["claim_status", "processing_days"]] = None

    # processing_days aberrant (négatif ou > 365j) -> traité comme manquant
    df["processing_days"] = pd.to_numeric(df["processing_days"], errors="coerce")
    df.loc[(df["processing_days"] < 0) | (df["processing_days"] > 365), "processing_days"] = None

    df["claim_status"] = df["claim_status"].str.upper().str.strip()
    return df


def clean_mobile_money(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    df = df.drop_duplicates(subset="payment_id")
    df = df[df["amount"] > 0]
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df = df.dropna(subset=["timestamp", "sender_id", "receiver_id"])

    # un transfert vers soi-même est une anomalie de données -> on rejette
    df = df[df["sender_id"] != df["receiver_id"]]

    # cohérence : un CROSS_BORDER_TRANSFER doit avoir sender_country != receiver_country
    is_cross_border = df["payment_type"] == "CROSS_BORDER_TRANSFER"
    inconsistent = is_cross_border & (df["sender_country"] == df["receiver_country"])
    df = df[~inconsistent]

    df["status"] = df["status"].str.upper().str.strip()
    df["fee_amount"] = df["fee_amount"].clip(lower=0)
    return df


def run():
    client = get_minio_client()
    engine = get_engine()

    with engine.begin() as conn:
        conn.execute(text("CREATE SCHEMA IF NOT EXISTS silver;"))

    # --- Référentiels ---
    for name in ["customers", "accounts", "branches", "products"]:
        df = load_referential(client, name)
        if df.empty:
            print(f"⚠️ silver.{name} : aucun fichier trouvé, étape ignorée")
            continue
        df.to_sql(name, engine, schema="silver", if_exists="replace", index=False)
        print(f"✅ silver.{name} : {len(df)} lignes")

    # --- Transactionnel ---
    txn = clean_bank_transactions(load_data_type(client, "bank_transactions"))
    if not txn.empty:
        txn.to_sql("bank_transactions", engine, schema="silver", if_exists="replace", index=False)
        print(f"✅ silver.bank_transactions : {len(txn)} lignes")

    loans = clean_loan_repayments(load_data_type(client, "loan_repayments"))
    if not loans.empty:
        loans.to_sql("loan_repayments", engine, schema="silver", if_exists="replace", index=False)
        print(f"✅ silver.loan_repayments : {len(loans)} lignes")

    insurance = clean_insurance_operations(load_data_type(client, "insurance_operations"))
    if not insurance.empty:
        insurance.to_sql("insurance_operations", engine, schema="silver", if_exists="replace", index=False)
        print(f"✅ silver.insurance_operations : {len(insurance)} lignes")

    mm = clean_mobile_money(load_data_type(client, "mobile_money"))
    if not mm.empty:
        mm.to_sql("mobile_money", engine, schema="silver", if_exists="replace", index=False)
        print(f"✅ silver.mobile_money : {len(mm)} lignes")

    print("✅ Chargement silver terminé")


if __name__ == "__main__":
    run()