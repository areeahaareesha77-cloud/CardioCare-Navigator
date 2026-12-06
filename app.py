import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from database.db_manager import (
    init_db,
    register_user,
    authenticate_user,
    save_assessment,
    get_user_assessments,
)
from utils.risk_simulator import (
    generate_sample_uci_dataset,
    calculate_simulated_risk,
)

# Page Configuration
st.set_page_config(
    page_title="CardioCare Navigator | Heart Disease Risk Prediction",
    page_icon="🫀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize SQLite Database
init_db()

# Custom Styling
st.markdown(
    """
    <style>
    .main-header {
        font-size: 2.1rem;
        font-weight: 700;
        color: #B91C1C;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.05rem;
        color: #4B5563;
        margin-bottom: 1.5rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Session State Initialization
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "user" not in st.session_state:
    st.session_state.user = None
if "last_prediction" not in st.session_state:
    st.session_state.last_prediction = None


def render_auth_page():
    """Render separate Login and Sign Up tabs with SQLite database authentication."""
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown('<div class="main-header">🫀 CardioCare Navigator</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="sub-header">Heart Disease Risk Prediction & Clinical Screening Dashboard</div>',
            unsafe_allow_html=True,
        )

        tab_login, tab_signup = st.tabs(["🔐 Login", "📝 Sign Up"])

        with tab_login:
            st.subheader("Sign in to your account")
            with st.form("login_form"):
                login_email = st.text_input("Email Address", placeholder="areesha@example.com")
                login_password = st.text_input("Password", type="password", placeholder="Enter your password")
                login_submit = st.form_submit_button("Login", use_container_width=True, type="primary")

                if login_submit:
                    success, result = authenticate_user(login_email, login_password)
                    if success:
                        st.session_state.authenticated = True
                        st.session_state.user = result
                        st.success(f"Welcome back, {result['name']}!")
                        st.rerun()
                    else:
                        st.error(result)

        with tab_signup:
            st.subheader("Create a new account")
            with st.form("signup_form"):
                reg_name = st.text_input("Full Name", placeholder="Areesha Ashfaq")
                reg_email = st.text_input("Email Address", placeholder="areesha@example.com")
                reg_password = st.text_input("Password (min 6 characters)", type="password")
                reg_confirm = st.text_input("Confirm Password", type="password")
                signup_submit = st.form_submit_button("Create Account", use_container_width=True)

                if signup_submit:
                    if reg_password != reg_confirm:
                        st.error("Passwords do not match.")
                    else:
                        success, message = register_user(reg_name, reg_email, reg_password)
                        if success:
                            st.success(message)
                        else:
                            st.error(message)

        st.info("🔒 User passwords are securely hashed using SHA-256 before being stored in SQLite.")


def render_dashboard():
    """Render the authenticated multi-page Streamlit dashboard."""
    user = st.session_state.user

    # Sidebar Navigation
    with st.sidebar:
        st.title("🫀 CardioCare")
        st.caption(f"Logged in as: **{user['name']}**")
        st.caption(f"Email: {user['email']}")
        st.divider()

        page = st.radio(
            "Navigation",
            [
                "🏠 Home Dashboard",
                "🩺 Risk Prediction",
                "📊 Sample Visualizations",
                "🗂️ Dataset Overview",
                "📜 Assessment History",
            ],
        )

        st.divider()
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.authenticated = False
            st.session_state.user = None
            st.session_state.last_prediction = None
            st.rerun()

    df_uci = generate_sample_uci_dataset()

    # PAGE 1: HOME DASHBOARD
    if page == "🏠 Home Dashboard":
        st.markdown('<div class="main-header">CardioCare Navigator Dashboard</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="sub-header">AI-Assisted Cardiovascular Screening & Risk Stratification Prototype</div>',
            unsafe_allow_html=True,
        )

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Problem Type", "Classification", "Binary / Multi-Risk")
        m2.metric("Target Dataset", "UCI Heart Disease", "Clinical Records")
        m3.metric("Sample Cohort", f"{len(df_uci)} Patients", "Prototype Subset")
        m4.metric("Model Status", "Simulated Engine", "Phase 1 Prototype")

        st.divider()
        col_left, col_right = st.columns([1.4, 1])

        with col_left:
            st.subheader("Project Overview & Clinical Objective")
            st.write(
                """
                **CardioCare Navigator** is an interactive clinical decision-support dashboard built to flag
                individuals at elevated risk of cardiovascular disease for early medical screening.
                By evaluating key indicators—including **blood pressure, serum cholesterol, chest pain classification,
                fasting blood sugar, and peak heart rate**—the platform streamlines patient risk assessment.
                """
            )
            st.markdown(
                """
                **Current Assignment 2 Scope:**
                - ✅ Secure SQLite User Authentication (Sign Up, Login, SHA-256 Password Hashing)
                - ✅ Interactive Patient Clinical Indicator Input Form
                - ✅ Simulated Cardiovascular Risk Scoring & Recommendation Engine
                - ✅ Exploratory Dataset Overview & Interactive Visualizations
                """
            )

        with col_right:
            st.subheader("Project Workflow")
            st.info(
                """
                1. **Sign Up & Login** via SQLite Authentication
                2. **Enter Patient Information** in Risk Prediction
                3. **Generate Simulated Risk Result** & Clinical Advice
                4. **Inspect Visualizations & UCI Dataset**
                5. **Future Phase:** Train & deploy ML Classifiers (Random Forest, Logistic Regression, XGBoost)
                """
            )

    # PAGE 2: RISK PREDICTION
    elif page == "🩺 Risk Prediction":
        st.header("🩺 Patient Cardiovascular Risk Assessment")
        st.write("Enter clinical parameters below to generate a simulated heart disease risk screening.")

        with st.form("patient_prediction_form"):
            c1, c2, c3 = st.columns(3)

            with c1:
                age = st.number_input("Age (years)", min_value=18, max_value=110, value=52, step=1)
                gender = st.selectbox("Gender", ["Male", "Female"])
                chest_pain = st.selectbox(
                    "Chest Pain Type",
                    ["Typical Angina", "Atypical Angina", "Non-Anginal Pain", "Asymptomatic"],
                )

            with c2:
                resting_bp = st.number_input(
                    "Resting Blood Pressure (mm Hg)", min_value=80, max_value=240, value=135, step=1
                )
                cholesterol = st.number_input(
                    "Serum Cholesterol (mg/dl)", min_value=100, max_value=600, value=230, step=1
                )

            with c3:
                fasting_bs_label = st.selectbox(
                    "Fasting Blood Sugar > 120 mg/dl",
                    ["No (<= 120 mg/dl)", "Yes (> 120 mg/dl)"],
                )
                max_hr = st.number_input(
                    "Maximum Heart Rate Achieved (bpm)", min_value=60, max_value=220, value=142, step=1
                )

            predict_btn = st.form_submit_button("Generate Risk Prediction", type="primary", use_container_width=True)

        if predict_btn:
            fasting_bs = 1 if "Yes" in fasting_bs_label else 0
            result = calculate_simulated_risk(
                age=age,
                gender=gender,
                chest_pain=chest_pain,
                resting_bp=resting_bp,
                cholesterol=cholesterol,
                fasting_bs=fasting_bs,
                max_hr=max_hr,
            )

            patient_record = {
                "age": age,
                "gender": gender,
                "chest_pain": chest_pain,
                "resting_bp": resting_bp,
                "cholesterol": cholesterol,
                "fasting_bs": fasting_bs,
                "max_hr": max_hr,
            }
            save_assessment(user["user_id"], patient_record, result["risk_score"], result["risk_category"])
            st.session_state.last_prediction = result

        if st.session_state.last_prediction:
            res = st.session_state.last_prediction
            st.divider()
            st.subheader("Screening Result (Simulated Prototype Output)")

            res_col1, res_col2 = st.columns([1, 1.5])
            with res_col1:
                bar_color = "#DC2626" if res["risk_score"] >= 65 else "#F59E0B" if res["risk_score"] >= 35 else "#10B981"
                fig_gauge = go.Figure(
                    go.Indicator(
                        mode="gauge+number",
                        value=res["risk_score"],
                        number={"suffix": "%"},
                        title={"text": "Simulated Risk Score"},
                        gauge={
                            "axis": {"range": [0, 100]},
                            "bar": {"color": bar_color},
                            "steps": [
                                {"range": [0, 35], "color": "#D1FAE5"},
                                {"range": [35, 65], "color": "#FEF3C7"},
                                {"range": [65, 100], "color": "#FEE2E2"},
                            ],
                        },
                    )
                )
                fig_gauge.update_layout(height=280, margin=dict(l=20, r=20, t=40, b=20))
                st.plotly_chart(fig_gauge, use_container_width=True)

            with res_col2:
                if res["risk_category"] == "High Risk":
                    st.error(f"**Classification:** {res['outcome']}")
                elif res["risk_category"] == "Moderate Risk":
                    st.warning(f"**Classification:** {res['outcome']}")
                else:
                    st.success(f"**Classification:** {res['outcome']}")

                st.write(f"**Risk Category:** {res['risk_category']}")
                st.write(f"**Clinical Recommendation:** {res['recommendation']}")
                st.caption("Note: Output is generated by a simulated scoring model for Assignment 2 demonstration.")

    # PAGE 3: SAMPLE VISUALIZATIONS
    elif page == "📊 Sample Visualizations":
        st.header("📊 Cardiovascular Health Data Visualizations")
        st.write("Interactive charts exploring clinical indicators from the sample UCI Heart Disease cohort.")

        v1, v2 = st.columns(2)
        with v1:
            fig_age = px.histogram(
                df_uci,
                x="Age",
                color=df_uci["Heart_Disease_Target"].map({0: "No Disease", 1: "Heart Disease"}),
                barmode="overlay",
                title="Age Distribution by Heart Disease Outcome",
                labels={"color": "Diagnosis"},
                color_discrete_sequence=["#2563EB", "#DC2626"],
            )
            st.plotly_chart(fig_age, use_container_width=True)

        with v2:
            cp_grouped = df_uci.groupby(["Chest_Pain_Type", "Heart_Disease_Target"]).size().reset_index(name="Count")
            cp_grouped["Diagnosis"] = cp_grouped["Heart_Disease_Target"].map({0: "No Disease", 1: "Heart Disease"})
            fig_cp = px.bar(
                cp_grouped,
                x="Chest_Pain_Type",
                y="Count",
                color="Diagnosis",
                barmode="group",
                title="Chest Pain Type vs. Heart Disease Presence",
                color_discrete_sequence=["#10B981", "#EF4444"],
            )
            st.plotly_chart(fig_cp, use_container_width=True)

        fig_scatter = px.scatter(
            df_uci,
            x="Resting_BP_mmHg",
            y="Cholesterol_mg_dl",
            color=df_uci["Heart_Disease_Target"].map({0: "No Disease", 1: "Heart Disease"}),
            size="Age",
            hover_data=["Gender", "Max_Heart_Rate"],
            title="Cholesterol vs. Resting Blood Pressure (Sized by Age)",
            labels={"color": "Diagnosis"},
            color_discrete_sequence=["#3B82F6", "#DC2626"],
        )
        st.plotly_chart(fig_scatter, use_container_width=True)

    # PAGE 4: DATASET OVERVIEW
    elif page == "🗂️ Dataset Overview":
        st.header("🗂️ UCI Heart Disease Dataset Overview")
        st.markdown(
            """
            - **Dataset Name:** Heart Disease Dataset
            - **Source:** UCI Machine Learning Repository
            - **Task Type:** Supervised Binary & Risk-Tier Classification
            """
        )

        st.subheader("Sample Clinical Records Preview")
        st.dataframe(df_uci.head(15), use_container_width=True)

        st.subheader("Summary Statistics")
        st.dataframe(df_uci.describe().round(2), use_container_width=True)

    # PAGE 5: ASSESSMENT HISTORY
    elif page == "📜 Assessment History":
        st.header("📜 Saved Patient Risk Assessments")
        records = get_user_assessments(user["user_id"])
        if records:
            hist_df = pd.DataFrame(
                records,
                columns=[
                    "Age",
                    "Gender",
                    "Chest Pain",
                    "Resting BP",
                    "Cholesterol",
                    "Fasting BS",
                    "Max HR",
                    "Risk Score (%)",
                    "Risk Category",
                    "Timestamp",
                ],
            )
            st.dataframe(hist_df, use_container_width=True)
        else:
            st.info("No risk assessments logged yet. Go to **Risk Prediction** to run your first screening.")


if __name__ == "__main__":
    if st.session_state.authenticated:
        render_dashboard()
    else:
        render_auth_page()
