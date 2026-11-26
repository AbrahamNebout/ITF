import joblib
import pandas as pd
import streamlit as st


# ============================================================
# CONFIGURATION
# ============================================================

st.set_page_config(

    page_title="Bank Churn AI",

    page_icon="🏦",

    layout="wide"
)


# ============================================================
# LOAD MODEL
# ============================================================

@st.cache_resource
def load_model():

    return joblib.load(
        "models/best_model.joblib"
    )


model = load_model()


# ============================================================
# HEADER
# ============================================================

st.title(
    "🏦 Bank & Mobile Money Churn Prediction"
)

st.markdown(
    """
    ### Intelligence artificielle pour la prédiction du churn client

    Cette application analyse le comportement bancaire et Mobile Money
    afin d'estimer la probabilité qu'un client quitte ou cesse d'utiliser
    nos services.
    """
)


st.divider()


# ============================================================
# CLIENTS
# ============================================================

st.subheader(
    "👤 Informations clients"
)


customers = []


for i in range(10):

    with st.expander(
        f"Client {i + 1}",
        expanded=(i == 0)
    ):

        col1, col2, col3 = st.columns(3)


        with col1:

            age = st.number_input(
                "Age",
                min_value=18,
                max_value=80,
                value=35,
                key=f"age_{i}"
            )


            monthly_income = st.number_input(
                "Revenu mensuel (FCFA)",
                min_value=0,
                value=500_000,
                step=50_000,
                key=f"income_{i}"
            )


            bank_balance = st.number_input(
                "Solde bancaire",
                min_value=0.0,
                value=300_000.0,
                step=50_000.0,
                key=f"bank_{i}"
            )


            mobile_money_balance = st.number_input(
                "Solde Mobile Money",
                min_value=0.0,
                value=50_000.0,
                step=10_000.0,
                key=f"mobile_{i}"
            )


        with col2:

            total_transactions_30d = st.number_input(
                "Transactions 30 jours",
                min_value=0,
                value=15,
                key=f"tx30_{i}"
            )


            total_transactions_90d = st.number_input(
                "Transactions 90 jours",
                min_value=0,
                value=45,
                key=f"tx90_{i}"
            )


            days_since_last_transaction = st.number_input(
                "Jours depuis dernière transaction",
                min_value=0,
                max_value=365,
                value=5,
                key=f"lasttx_{i}"
            )


            last_transaction_amount = st.number_input(
                "Montant dernière transaction",
                min_value=0.0,
                value=25_000.0,
                step=5_000.0,
                key=f"lastamount_{i}"
            )


        with col3:

            complaints_12m = st.number_input(
                "Plaintes 12 mois",
                min_value=0,
                value=0,
                key=f"complaints_{i}"
            )


            unresolved_complaints = st.number_input(
                "Plaintes non résolues",
                min_value=0,
                value=0,
                key=f"unresolved_{i}"
            )


            mobile_app_logins_30d = st.number_input(
                "Connexions Mobile App / 30j",
                min_value=0,
                value=15,
                key=f"app_{i}"
            )


            transaction_frequency_change = st.slider(
                "Evolution fréquence transactions",
                min_value=-1.0,
                max_value=1.0,
                value=0.0,
                step=0.05,
                key=f"freq_{i}"
            )


        # Valeurs fixes / calculées
        client = {

            "gender": "Male",

            "age": age,

            "marital_status": "Married",

            "number_of_children": 1,

            "education_level": "Bachelor",

            "employment_status": "Employed",

            "occupation": "Private_Employee",

            "country": "Cote_d_Ivoire",

            "city": "Abidjan",

            "customer_tenure_days": 1500,

            "customer_tenure_months": 49,

            "monthly_income": monthly_income,

            "annual_income":
                monthly_income * 12,

            "customer_segment": "Mass_Affluent",

            "risk_profile": "Medium",

            "has_bank_account": 1,

            "has_mobile_money": 1,

            "number_of_products": 2,

            "account_type": "Current",

            "account_status": "Active",

            "bank_balance": bank_balance,

            "average_bank_balance_3m":
                bank_balance,

            "average_bank_balance_6m":
                bank_balance,

            "minimum_bank_balance_3m":
                bank_balance * 0.7,

            "maximum_bank_balance_3m":
                bank_balance * 1.3,

            "has_credit_card": 1,

            "credit_limit": 1_000_000,

            "has_loan": 0,

            "loan_amount": 0,

            "loan_remaining_amount": 0,

            "monthly_loan_payment": 0,

            "mobile_money_balance":
                mobile_money_balance,

            "mobile_money_status": "Active",

            "mobile_money_limit": 1_000_000,

            "total_transactions_30d":
                total_transactions_30d,

            "total_transactions_60d":
                total_transactions_30d * 2,

            "total_transactions_90d":
                total_transactions_90d,

            "bank_transactions_30d":
                int(total_transactions_30d * 0.55),

            "mobile_transactions_30d":
                int(total_transactions_30d * 0.45),

            "cash_in_count_30d": 3,

            "cash_out_count_30d": 2,

            "transfer_count_30d": 4,

            "merchant_payment_count_30d": 5,

            "bill_payment_count_30d": 2,

            "average_transaction_amount":
                25_000,

            "total_transaction_amount_30d":
                total_transactions_30d * 25_000,

            "total_transaction_amount_90d":
                total_transactions_90d * 25_000,

            "cash_in_amount_30d": 75_000,

            "cash_out_amount_30d": 50_000,

            "transfer_amount_30d": 100_000,

            "merchant_payment_amount_30d":
                125_000,

            "days_since_last_transaction":
                days_since_last_transaction,

            "last_transaction_type":
                "Transfer",

            "last_transaction_amount":
                last_transaction_amount,

            "transaction_frequency_change":
                transaction_frequency_change,

            "transaction_volume_change":
                transaction_frequency_change,

            "balance_change_30d":
                transaction_frequency_change,

            "balance_change_90d":
                transaction_frequency_change,

            "mobile_app_active": 1,

            "internet_banking_active": 1,

            "mobile_app_logins_30d":
                mobile_app_logins_30d,

            "internet_banking_logins_30d": 8,

            "last_login_days": 3,

            "biometric_enabled": 1,

            "two_factor_auth_enabled": 1,

            "customer_service_calls_90d": 1,

            "complaints_12m":
                complaints_12m,

            "unresolved_complaints":
                unresolved_complaints,

            "branch_visits_90d": 1,

            "failed_transaction_count": 0,

            "declined_transaction_count": 0,

            "reversed_transaction_count": 0,

            "failed_login_count": 0,

            "fraud_alert_count": 0,

            "marketing_campaign_count": 2,

            "marketing_response_rate": 0.5,

            "offers_received": 2,

            "offers_accepted": 1,

            "activity_score": 50,

            "engagement_score": 50
        }


        customers.append(
            client
        )


# ============================================================
# PREDICTION
# ============================================================

st.divider()


if st.button(
    "🔮 PRÉDIRE LE CHURN",
    type="primary",
    use_container_width=True
):

    input_df = pd.DataFrame(
        customers
    )


    probabilities = (
        model.predict_proba(
            input_df
        )[:, 1]
    )


    predictions = (
        probabilities >= 0.50
    )


    st.subheader(
        "📊 Résultats"
    )


    for i, probability in enumerate(
        probabilities
    ):

        col1, col2, col3 = st.columns(3)


        with col1:

            st.metric(
                f"Client {i + 1}",
                f"{probability:.1%}"
            )


        with col2:

            if probability >= 0.70:

                st.error(
                    "🔴 RISQUE ÉLEVÉ"
                )

            elif probability >= 0.50:

                st.warning(
                    "🟠 À RISQUE"
                )

            else:

                st.success(
                    "🟢 CLIENT STABLE"
                )


        with col3:

            st.progress(
                float(probability)
            )