import os
import numpy as np
import pandas as pd


# ============================================================
# CONFIGURATION
# ============================================================

N_CUSTOMERS = 1_000_000
SEED = 42

rng = np.random.default_rng(SEED)

TODAY = pd.Timestamp("2026-08-28")
START_DATE = pd.Timestamp("2015-01-01")

OUTPUT = "data/raw/bank_customer_churn.csv"


# ============================================================
# UTILITAIRES
# ============================================================

def clip(x, minimum, maximum):
    return np.clip(x, minimum, maximum)


# ============================================================
# CLIENT
# ============================================================

customer_id = np.array([
    f"CUST-{i:08d}"
    for i in range(1, N_CUSTOMERS + 1)
])


gender = rng.choice(
    ["Male", "Female"],
    N_CUSTOMERS,
    p=[0.52, 0.48]
)


age = rng.integers(
    18,
    80,
    N_CUSTOMERS
)


marital_status = rng.choice(
    [
        "Single",
        "Married",
        "Divorced",
        "Widowed"
    ],
    N_CUSTOMERS,
    p=[0.42, 0.45, 0.08, 0.05]
)


number_of_children = rng.choice(
    [0, 1, 2, 3, 4, 5],
    N_CUSTOMERS,
    p=[0.30, 0.20, 0.22, 0.15, 0.08, 0.05]
)


education_level = rng.choice(
    [
        "Primary",
        "Secondary",
        "Bachelor",
        "Master",
        "PhD"
    ],
    N_CUSTOMERS,
    p=[0.12, 0.35, 0.32, 0.17, 0.04]
)


employment_status = rng.choice(
    [
        "Employed",
        "Self_Employed",
        "Unemployed",
        "Student",
        "Retired"
    ],
    N_CUSTOMERS,
    p=[0.48, 0.22, 0.10, 0.10, 0.10]
)


occupation = rng.choice(
    [
        "Private_Employee",
        "Public_Employee",
        "Business_Owner",
        "Trader",
        "Teacher",
        "Engineer",
        "Doctor",
        "Farmer",
        "Student",
        "Other"
    ],
    N_CUSTOMERS
)


# ============================================================
# GEO
# ============================================================

country = rng.choice(
    [
        "Cote_d_Ivoire",
        "Senegal",
        "Ghana",
        "Nigeria",
        "Cameroon"
    ],
    N_CUSTOMERS,
    p=[0.40, 0.15, 0.15, 0.15, 0.15]
)


city = rng.choice(
    [
        "Abidjan",
        "Bouake",
        "Yamoussoukro",
        "Dakar",
        "Accra",
        "Lagos",
        "Douala"
    ],
    N_CUSTOMERS
)


# ============================================================
# DATE D'ENTREE
# ============================================================

days_range = (TODAY - START_DATE).days

customer_since = (
    START_DATE
    + pd.to_timedelta(
        rng.integers(
            0,
            days_range,
            N_CUSTOMERS
        ),
        unit="D"
    )
)


customer_tenure_days = (
    TODAY - customer_since
).days


customer_tenure_months = (
    customer_tenure_days / 30.44
).astype(int)


# ============================================================
# REVENU
# ============================================================

monthly_income = np.round(
    rng.lognormal(
        mean=13.1,
        sigma=0.65,
        size=N_CUSTOMERS
    ),
    0
)


monthly_income = clip(
    monthly_income,
    50_000,
    15_000_000
)


annual_income = monthly_income * 12


# ============================================================
# SEGMENT
# ============================================================

customer_segment = np.select(
    [
        monthly_income < 300_000,
        monthly_income < 800_000,
        monthly_income < 2_000_000
    ],
    [
        "Mass_Market",
        "Mass_Affluent",
        "Affluent"
    ],
    default="Premium"
)


risk_profile = np.select(
    [
        monthly_income > 2_000_000,
        monthly_income > 500_000
    ],
    [
        "Low",
        "Medium"
    ],
    default="High"
)


# ============================================================
# PRODUITS
# ============================================================

has_bank_account = rng.random(N_CUSTOMERS) < 0.85
has_mobile_money = rng.random(N_CUSTOMERS) < 0.80


# Au moins un produit

none = (
    (~has_bank_account)
    &
    (~has_mobile_money)
)

has_bank_account[none] = True


number_of_products = (
    has_bank_account.astype(int)
    +
    has_mobile_money.astype(int)
)


account_type = np.where(
    has_bank_account,
    rng.choice(
        [
            "Current",
            "Savings",
            "Premium"
        ],
        N_CUSTOMERS,
        p=[0.60, 0.32, 0.08]
    ),
    "None"
)


account_status = np.where(
    has_bank_account,
    rng.choice(
        [
            "Active",
            "Dormant"
        ],
        N_CUSTOMERS,
        p=[0.93, 0.07]
    ),
    "None"
)


# ============================================================
# BANQUE
# ============================================================

bank_balance = np.where(
    has_bank_account,

    rng.lognormal(
        mean=13.4,
        sigma=1.0,
        size=N_CUSTOMERS
    ),

    0
)


bank_balance = np.round(
    clip(
        bank_balance,
        0,
        100_000_000
    ),
    2
)


average_bank_balance_3m = np.round(
    bank_balance
    * rng.uniform(
        0.70,
        1.30,
        N_CUSTOMERS
    ),
    2
)


average_bank_balance_6m = np.round(
    bank_balance
    * rng.uniform(
        0.60,
        1.40,
        N_CUSTOMERS
    ),
    2
)


minimum_bank_balance_3m = np.round(
    bank_balance
    * rng.uniform(
        0.30,
        0.90,
        N_CUSTOMERS
    ),
    2
)


maximum_bank_balance_3m = np.round(
    bank_balance
    * rng.uniform(
        1.10,
        2.00,
        N_CUSTOMERS
    ),
    2
)


has_credit_card = (
    has_bank_account
    &
    (rng.random(N_CUSTOMERS) < 0.35)
)


credit_limit = np.where(
    has_credit_card,
    np.round(
        rng.lognormal(
            13.2,
            0.6,
            N_CUSTOMERS
        ),
        2
    ),
    0
)


has_loan = (
    has_bank_account
    &
    (rng.random(N_CUSTOMERS) < 0.28)
)


loan_amount = np.where(
    has_loan,
    np.round(
        rng.lognormal(
            14.0,
            0.8,
            N_CUSTOMERS
        ),
        2
    ),
    0
)


loan_remaining_amount = np.where(
    has_loan,
    np.round(
        loan_amount
        * rng.uniform(
            0.1,
            0.95,
            N_CUSTOMERS
        ),
        2
    ),
    0
)


monthly_loan_payment = np.where(
    has_loan,
    np.round(
        loan_amount
        * rng.uniform(
            0.01,
            0.05,
            N_CUSTOMERS
        ),
        2
    ),
    0
)


# ============================================================
# MOBILE MONEY
# ============================================================

mobile_money_balance = np.where(
    has_mobile_money,

    rng.lognormal(
        mean=10.5,
        sigma=1.0,
        size=N_CUSTOMERS
    ),

    0
)


mobile_money_balance = np.round(
    clip(
        mobile_money_balance,
        0,
        10_000_000
    ),
    2
)


mobile_money_status = np.where(
    has_mobile_money,
    rng.choice(
        [
            "Active",
            "Dormant"
        ],
        N_CUSTOMERS,
        p=[0.92, 0.08]
    ),
    "None"
)


mobile_money_limit = np.where(
    has_mobile_money,
    rng.choice(
        [
            500_000,
            1_000_000,
            2_000_000,
            5_000_000
        ],
        N_CUSTOMERS
    ),
    0
)


# ============================================================
# TRANSACTIONS
# ============================================================

base_activity = rng.gamma(
    shape=2.5,
    scale=6,
    size=N_CUSTOMERS
)


total_transactions_30d = rng.poisson(
    base_activity
)


total_transactions_60d = (
    total_transactions_30d
    +
    rng.poisson(base_activity)
)


total_transactions_90d = (
    total_transactions_60d
    +
    rng.poisson(base_activity)
)


bank_transactions_30d = np.where(
    has_bank_account,
    rng.binomial(
        total_transactions_30d,
        0.55
    ),
    0
)


mobile_transactions_30d = (
    total_transactions_30d
    -
    bank_transactions_30d
)


# ============================================================
# TYPES DE TRANSACTIONS
# ============================================================

cash_in_count_30d = rng.poisson(
    2.5,
    N_CUSTOMERS
)


cash_out_count_30d = rng.poisson(
    2.0,
    N_CUSTOMERS
)


transfer_count_30d = rng.poisson(
    3.0,
    N_CUSTOMERS
)


merchant_payment_count_30d = rng.poisson(
    4.0,
    N_CUSTOMERS
)


bill_payment_count_30d = rng.poisson(
    1.5,
    N_CUSTOMERS
)


# ============================================================
# MONTANTS
# ============================================================

average_transaction_amount = np.round(
    rng.lognormal(
        mean=10.2,
        sigma=0.8,
        size=N_CUSTOMERS
    ),
    2
)


total_transaction_amount_30d = np.round(
    total_transactions_30d
    *
    average_transaction_amount
    *
    rng.uniform(
        0.7,
        1.3,
        N_CUSTOMERS
    ),
    2
)


total_transaction_amount_90d = np.round(
    total_transaction_amount_30d
    *
    rng.uniform(
        2.2,
        4.0,
        N_CUSTOMERS
    ),
    2
)


cash_in_amount_30d = np.round(
    cash_in_count_30d
    *
    rng.lognormal(
        10.5,
        0.8,
        N_CUSTOMERS
    ),
    2
)


cash_out_amount_30d = np.round(
    cash_out_count_30d
    *
    rng.lognormal(
        10.3,
        0.8,
        N_CUSTOMERS
    ),
    2
)


transfer_amount_30d = np.round(
    transfer_count_30d
    *
    rng.lognormal(
        10.7,
        0.8,
        N_CUSTOMERS
    ),
    2
)


merchant_payment_amount_30d = np.round(
    merchant_payment_count_30d
    *
    rng.lognormal(
        9.8,
        0.7,
        N_CUSTOMERS
    ),
    2
)


# ============================================================
# DERNIERE ACTIVITE
# ============================================================

days_since_last_transaction = np.minimum(
    rng.exponential(
        scale=20,
        size=N_CUSTOMERS
    ).astype(int),
    365
)


last_transaction_date = (
    TODAY
    -
    pd.to_timedelta(
        days_since_last_transaction,
        unit="D"
    )
)


last_transaction_type = rng.choice(
    [
        "Cash_In",
        "Cash_Out",
        "Transfer",
        "Merchant_Payment",
        "Bill_Payment",
        "Bank_Transfer"
    ],
    N_CUSTOMERS
)


last_transaction_amount = np.round(
    rng.lognormal(
        10,
        1,
        N_CUSTOMERS
    ),
    2
)


# ============================================================
# EVOLUTION ACTIVITE
# ============================================================

transaction_frequency_change = np.round(
    rng.normal(
        0,
        0.40,
        N_CUSTOMERS
    ),
    3
)


transaction_volume_change = np.round(
    rng.normal(
        0,
        0.35,
        N_CUSTOMERS
    ),
    3
)


balance_change_30d = np.round(
    rng.normal(
        0,
        0.25,
        N_CUSTOMERS
    ),
    3
)


balance_change_90d = np.round(
    rng.normal(
        0,
        0.35,
        N_CUSTOMERS
    ),
    3
)


# ============================================================
# DIGITAL
# ============================================================

mobile_app_active = (
    rng.random(N_CUSTOMERS) < 0.70
)


internet_banking_active = (
    rng.random(N_CUSTOMERS) < 0.55
)


mobile_app_logins_30d = np.where(
    mobile_app_active,
    rng.poisson(
        15,
        N_CUSTOMERS
    ),
    0
)


internet_banking_logins_30d = np.where(
    internet_banking_active,
    rng.poisson(
        8,
        N_CUSTOMERS
    ),
    0
)


last_login_days = np.where(
    mobile_app_active
    |
    internet_banking_active,

    rng.integers(
        0,
        180,
        N_CUSTOMERS
    ),

    365
)


biometric_enabled = (
    mobile_app_active
    &
    (rng.random(N_CUSTOMERS) < 0.60)
)


two_factor_auth_enabled = (
    rng.random(N_CUSTOMERS) < 0.55
)


# ============================================================
# SERVICE CLIENT
# ============================================================

customer_service_calls_90d = rng.poisson(
    1.5,
    N_CUSTOMERS
)


complaints_12m = rng.poisson(
    0.7,
    N_CUSTOMERS
)


unresolved_complaints = np.where(
    complaints_12m > 0,

    rng.binomial(
        complaints_12m,
        0.30
    ),

    0
)


branch_visits_90d = rng.poisson(
    1.5,
    N_CUSTOMERS
)


# ============================================================
# SECURITE
# ============================================================

failed_transaction_count = rng.poisson(
    0.8,
    N_CUSTOMERS
)


declined_transaction_count = rng.poisson(
    0.5,
    N_CUSTOMERS
)


reversed_transaction_count = rng.poisson(
    0.2,
    N_CUSTOMERS
)


failed_login_count = rng.poisson(
    0.4,
    N_CUSTOMERS
)


fraud_alert_count = rng.poisson(
    0.08,
    N_CUSTOMERS
)


# ============================================================
# MARKETING
# ============================================================

marketing_campaign_count = rng.poisson(
    2,
    N_CUSTOMERS
)


marketing_response_rate = np.round(
    rng.beta(
        2,
        5,
        N_CUSTOMERS
    ),
    3
)


offers_received = rng.poisson(
    3,
    N_CUSTOMERS
)


offers_accepted = np.minimum(
    offers_received,
    rng.poisson(
        1,
        N_CUSTOMERS
    )
)


# ============================================================
# ENGAGEMENT
# ============================================================

activity_score = np.clip(

    (
        total_transactions_30d * 1.5
        +
        mobile_app_logins_30d * 0.8
        +
        internet_banking_logins_30d * 0.5
        +
        np.log1p(bank_balance) * 2
    ),

    0,
    100
)


engagement_score = np.clip(

    (
        total_transactions_30d * 1.2
        +
        mobile_app_logins_30d
        +
        internet_banking_logins_30d
        -
        days_since_last_transaction * 0.5
    ),

    0,
    100
)


# ============================================================
# CHURN SCORE
# ============================================================

churn_score = (

    # Inactivité
    + 0.75 * days_since_last_transaction

    # Baisse activité
    - 45 * transaction_frequency_change

    # Baisse volume
    - 35 * transaction_volume_change

    # Baisse solde
    - 30 * balance_change_30d

    # Faible engagement
    - 0.30 * engagement_score

    # Plaintes
    + 15 * complaints_12m

    + 25 * unresolved_complaints

    # Appels service client
    + 2 * customer_service_calls_90d

    # Problèmes transactions
    + 3 * failed_transaction_count

    + 2 * declined_transaction_count

    # Digital
    - 2 * mobile_app_logins_30d

    - 1.5 * internet_banking_logins_30d

    # Ancienneté
    - 0.003 * customer_tenure_days

    # Bruit
    + rng.normal(
        0,
        12,
        N_CUSTOMERS
    )
)


# ============================================================
# EXACTEMENT ~30% CHURN
# ============================================================

threshold = np.quantile(
    churn_score,
    0.70
)


churn = (
    churn_score >= threshold
).astype(int)


# ============================================================
# DATAFRAME
# ============================================================

df = pd.DataFrame({

    "customer_id": customer_id,

    "gender": gender,
    "age": age,
    "marital_status": marital_status,
    "number_of_children": number_of_children,
    "education_level": education_level,
    "employment_status": employment_status,
    "occupation": occupation,

    "country": country,
    "city": city,

    "customer_since": customer_since,
    "customer_tenure_days": customer_tenure_days,
    "customer_tenure_months": customer_tenure_months,

    "monthly_income": monthly_income,
    "annual_income": annual_income,

    "customer_segment": customer_segment,
    "risk_profile": risk_profile,

    "has_bank_account": has_bank_account.astype(int),
    "has_mobile_money": has_mobile_money.astype(int),
    "number_of_products": number_of_products,

    "account_type": account_type,
    "account_status": account_status,

    "bank_balance": bank_balance,
    "average_bank_balance_3m": average_bank_balance_3m,
    "average_bank_balance_6m": average_bank_balance_6m,
    "minimum_bank_balance_3m": minimum_bank_balance_3m,
    "maximum_bank_balance_3m": maximum_bank_balance_3m,

    "has_credit_card": has_credit_card.astype(int),
    "credit_limit": credit_limit,

    "has_loan": has_loan.astype(int),
    "loan_amount": loan_amount,
    "loan_remaining_amount": loan_remaining_amount,
    "monthly_loan_payment": monthly_loan_payment,

    "mobile_money_balance": mobile_money_balance,
    "mobile_money_status": mobile_money_status,
    "mobile_money_limit": mobile_money_limit,

    "total_transactions_30d": total_transactions_30d,
    "total_transactions_60d": total_transactions_60d,
    "total_transactions_90d": total_transactions_90d,

    "bank_transactions_30d": bank_transactions_30d,
    "mobile_transactions_30d": mobile_transactions_30d,

    "cash_in_count_30d": cash_in_count_30d,
    "cash_out_count_30d": cash_out_count_30d,
    "transfer_count_30d": transfer_count_30d,
    "merchant_payment_count_30d": merchant_payment_count_30d,
    "bill_payment_count_30d": bill_payment_count_30d,

    "average_transaction_amount": average_transaction_amount,
    "total_transaction_amount_30d": total_transaction_amount_30d,
    "total_transaction_amount_90d": total_transaction_amount_90d,

    "cash_in_amount_30d": cash_in_amount_30d,
    "cash_out_amount_30d": cash_out_amount_30d,
    "transfer_amount_30d": transfer_amount_30d,
    "merchant_payment_amount_30d": merchant_payment_amount_30d,

    "days_since_last_transaction": days_since_last_transaction,
    "last_transaction_date": last_transaction_date,
    "last_transaction_type": last_transaction_type,
    "last_transaction_amount": last_transaction_amount,

    "transaction_frequency_change": transaction_frequency_change,
    "transaction_volume_change": transaction_volume_change,

    "balance_change_30d": balance_change_30d,
    "balance_change_90d": balance_change_90d,

    "mobile_app_active": mobile_app_active.astype(int),
    "internet_banking_active": internet_banking_active.astype(int),

    "mobile_app_logins_30d": mobile_app_logins_30d,
    "internet_banking_logins_30d": internet_banking_logins_30d,

    "last_login_days": last_login_days,

    "biometric_enabled": biometric_enabled.astype(int),
    "two_factor_auth_enabled":
        two_factor_auth_enabled.astype(int),

    "customer_service_calls_90d":
        customer_service_calls_90d,

    "complaints_12m": complaints_12m,
    "unresolved_complaints":
        unresolved_complaints,

    "branch_visits_90d":
        branch_visits_90d,

    "failed_transaction_count":
        failed_transaction_count,

    "declined_transaction_count":
        declined_transaction_count,

    "reversed_transaction_count":
        reversed_transaction_count,

    "failed_login_count":
        failed_login_count,

    "fraud_alert_count":
        fraud_alert_count,

    "marketing_campaign_count":
        marketing_campaign_count,

    "marketing_response_rate":
        marketing_response_rate,

    "offers_received":
        offers_received,

    "offers_accepted":
        offers_accepted,

    "activity_score":
        activity_score,

    "engagement_score":
        engagement_score,

    "churn": churn
})


# ============================================================
# SAUVEGARDE
# ============================================================

os.makedirs(
    "data/raw",
    exist_ok=True
)


df.to_csv(
    OUTPUT,
    index=False
)


print("\n" + "=" * 70)
print("DATASET GENERE")
print("=" * 70)

print(
    f"Lignes     : {len(df):,}"
)

print(
    f"Colonnes   : {len(df.columns)}"
)

print(
    f"Churn      : {df['churn'].mean():.2%}"
)

print(
    f"Non churn  : {(1 - df['churn'].mean()):.2%}"
)

print(
    f"Taille CSV : "
    f"{os.path.getsize(OUTPUT) / (1024**2):.2f} MB"
)

print("=" * 70)

print("\nAperçu :")
print(df.head())

print("\nDistribution churn :")
print(df["churn"].value_counts())