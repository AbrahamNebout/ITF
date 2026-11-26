"""
etl/build_gold.py
Construit le star schema et les tables de KPIs à partir de silver.
"""
from sqlalchemy import create_engine, text
import os

engine = create_engine(os.environ["POSTGRES_DSN"])

DDL_DIM_DATE = """
CREATE TABLE IF NOT EXISTS gold.dim_date AS
SELECT
    d::date AS date_id,
    EXTRACT(YEAR FROM d)::int AS year,
    EXTRACT(MONTH FROM d)::int AS month,
    EXTRACT(DAY FROM d)::int AS day,
    TO_CHAR(d, 'Month') AS month_name,
    EXTRACT(ISODOW FROM d)::int AS day_of_week
FROM generate_series('2024-01-01'::date, '2027-12-31'::date, '1 day') AS d;
"""

FACT_BANK_TXN = """
DROP TABLE IF EXISTS gold.fact_bank_transactions;
CREATE TABLE gold.fact_bank_transactions AS
SELECT
    transaction_id, account_id, branch_id, country_code,
    transaction_type, amount, currency, channel,
    transaction_status, fee_amount, timestamp::date AS date_id
FROM silver.bank_transactions;
"""

KPI_DAILY_ACTIVITY = """
DROP TABLE IF EXISTS gold.kpi_daily_activity;
CREATE TABLE gold.kpi_daily_activity AS
SELECT
    date_id, country_code,
    COUNT(*) AS nb_transactions,
    SUM(amount) AS volume_total,
    SUM(fee_amount) AS revenu_frais,
    SUM(CASE WHEN transaction_status = 'FAILED' THEN 1 ELSE 0 END)::float
        / COUNT(*) AS taux_echec
FROM gold.fact_bank_transactions
GROUP BY date_id, country_code;
"""

KPI_LOAN_RISK = """
DROP TABLE IF EXISTS gold.kpi_loan_risk;
CREATE TABLE gold.kpi_loan_risk AS
SELECT
    country_code, loan_type,
    COUNT(*) AS nb_prets,
    SUM(amount_due) AS encours_total,
    SUM(amount_due - amount_paid) AS encours_restant,
    SUM(CASE WHEN repayment_status = 'DEFAULT' THEN 1 ELSE 0 END)::float
        / COUNT(*) AS taux_defaut,
    SUM(CASE WHEN repayment_status = 'LATE' THEN 1 ELSE 0 END)::float
        / COUNT(*) AS taux_retard
FROM silver.loan_repayments
GROUP BY country_code, loan_type;
"""


# --- Assurance ---

FACT_INSURANCE_OPS = """
DROP TABLE IF EXISTS gold.fact_insurance_operations;
CREATE TABLE gold.fact_insurance_operations AS
SELECT
    operation_id, customer_id, account_id, country_code,
    operation_type, product_line, amount, currency,
    claim_status, processing_days, timestamp::date AS date_id
FROM silver.insurance_operations;
"""

KPI_INSURANCE_DAILY = """
DROP TABLE IF EXISTS gold.kpi_insurance_daily;
CREATE TABLE gold.kpi_insurance_daily AS
SELECT
    date_id, country_code,
    COUNT(*) AS nb_operations,
    SUM(amount) AS volume_total,
    SUM(CASE WHEN operation_type = 'PREMIUM_PAYMENT' THEN amount ELSE 0 END) AS revenu_primes,
    SUM(CASE WHEN operation_type = 'CLAIM_PAYMENT' THEN amount ELSE 0 END) AS montant_sinistres_payes,
    SUM(CASE WHEN operation_type IN ('CLAIM_SUBMISSION', 'CLAIM_PAYMENT') THEN 1 ELSE 0 END) AS nb_sinistres
FROM gold.fact_insurance_operations
GROUP BY date_id, country_code;
"""

KPI_CLAIMS_PROCESSING = """
DROP TABLE IF EXISTS gold.kpi_claims_processing;
CREATE TABLE gold.kpi_claims_processing AS
SELECT
    country_code, product_line,
    COUNT(*) AS nb_sinistres,
    AVG(processing_days) AS delai_moyen_jours,
    SUM(CASE WHEN claim_status = 'APPROVED' THEN 1 ELSE 0 END)::float / COUNT(*) AS taux_approbation,
    SUM(CASE WHEN claim_status = 'REJECTED' THEN 1 ELSE 0 END)::float / COUNT(*) AS taux_rejet,
    SUM(CASE WHEN claim_status = 'PENDING' THEN 1 ELSE 0 END)::float / COUNT(*) AS taux_en_attente
FROM gold.fact_insurance_operations
WHERE operation_type IN ('CLAIM_SUBMISSION', 'CLAIM_PAYMENT')
GROUP BY country_code, product_line;
"""


# --- Mobile Money ---

FACT_MOBILE_MONEY = """
DROP TABLE IF EXISTS gold.fact_mobile_money;
CREATE TABLE gold.fact_mobile_money AS
SELECT
    payment_id, sender_id, receiver_id, sender_country, receiver_country,
    amount, currency, payment_type, operator, status, fee_amount,
    timestamp::date AS date_id
FROM silver.mobile_money;
"""

KPI_MM_DAILY = """
DROP TABLE IF EXISTS gold.kpi_mm_daily;
CREATE TABLE gold.kpi_mm_daily AS
SELECT
    date_id, sender_country AS country_code,
    COUNT(*) AS nb_paiements,
    SUM(amount) AS volume_total,
    SUM(fee_amount) AS revenu_frais,
    SUM(CASE WHEN status = 'FAILED' THEN 1 ELSE 0 END)::float / COUNT(*) AS taux_echec
FROM gold.fact_mobile_money
GROUP BY date_id, sender_country;
"""

KPI_CROSS_BORDER_CORRIDORS = """
DROP TABLE IF EXISTS gold.kpi_cross_border_corridors;
CREATE TABLE gold.kpi_cross_border_corridors AS
SELECT
    sender_country, receiver_country,
    COUNT(*) AS nb_transferts,
    SUM(amount) AS volume_total,
    SUM(fee_amount) AS revenu_frais
FROM gold.fact_mobile_money
WHERE payment_type = 'CROSS_BORDER_TRANSFER'
GROUP BY sender_country, receiver_country;
"""


# --- Prêts (il manquait la table de faits) ---

FACT_LOAN_REPAYMENTS = """
DROP TABLE IF EXISTS gold.fact_loan_repayments;
CREATE TABLE gold.fact_loan_repayments AS
SELECT
    repayment_id, loan_account_id, customer_id, country_code,
    loan_type, amount_due, amount_paid, currency,
    repayment_status, days_overdue,
    due_date::date AS date_id
FROM silver.loan_repayments;
"""


def run():
    with engine.begin() as conn:
        conn.execute(text("CREATE SCHEMA IF NOT EXISTS gold;"))
        for ddl in [
            DDL_DIM_DATE,
            FACT_BANK_TXN, KPI_DAILY_ACTIVITY,
            FACT_LOAN_REPAYMENTS, KPI_LOAN_RISK,
            FACT_INSURANCE_OPS, KPI_INSURANCE_DAILY, KPI_CLAIMS_PROCESSING,
            FACT_MOBILE_MONEY, KPI_MM_DAILY, KPI_CROSS_BORDER_CORRIDORS,
        ]:
            conn.execute(text(ddl))
    print("✅ Schéma gold construit")

if __name__ == "__main__":
    run()