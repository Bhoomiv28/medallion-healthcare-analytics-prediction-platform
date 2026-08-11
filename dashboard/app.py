
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Healthcare Analytics Platform",
    page_icon="🏥",
    layout="wide"
)

# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

KPI_FILE = BASE_DIR / "data/gold/clinical_kpis/clinical_kpis.csv"
RISK_FILE = BASE_DIR / "data/gold/patient_risk/ml_predictions.csv"
ALERT_FILE = BASE_DIR / "data/gold/alerts/clinical_alerts.csv"
FEATURE_FILE = BASE_DIR / "models/feature_importance.csv"

# ============================================================
# LOAD DATA
# ============================================================

@st.cache_data
def load_data():

    kpis = pd.read_csv(KPI_FILE)

    risk_df = pd.read_csv(RISK_FILE)

    alerts = pd.read_csv(ALERT_FILE)

    feature_importance = pd.read_csv(FEATURE_FILE)

    return kpis, risk_df, alerts, feature_importance


kpis, risk_df, alerts, feature_importance = load_data()

# ============================================================
# KPI HELPER
# ============================================================

def get_kpi(name):

    row = kpis[kpis["metric"] == name]

    if len(row) == 0:
        return 0

    return row["value"].iloc[0]


total_records = int(get_kpi("total_records"))
deterioration = int(get_kpi("deterioration_records"))

high_risk = int((risk_df["risk_level"] == "HIGH").sum())
medium_risk = int((risk_df["risk_level"] == "MEDIUM").sum())
low_risk = int((risk_df["risk_level"] == "LOW").sum())

high_risk_pct = (high_risk / total_records) * 100
deterioration_pct = (deterioration / total_records) * 100

# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.title("🏥 Healthcare AI")

page = st.sidebar.radio(
    "Navigation",
    [
        "📊 Overview",
        "🔴 Risk Monitoring",
        "🚨 Clinical Alerts",
        "❤️ Vital Analytics",
        "🤖 ML Predictions"
    ]
)

st.sidebar.divider()

st.sidebar.info(
    "Medallion-based healthcare analytics "
    "and prediction demonstration."
)

# ============================================================
# HEADER
# ============================================================

st.title("🏥 Healthcare Analytics Platform")

st.caption(
    "Medallion-Based Healthcare Analytics & Prediction Platform"
)

st.divider()

# ============================================================
# KPI CARDS
# ============================================================

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric(
    "📋 Total Records",
    f"{total_records:,}"
)

c2.metric(
    "🔴 High Risk",
    f"{high_risk:,}",
    f"{high_risk_pct:.2f}%"
)

c3.metric(
    "🟠 Medium Risk",
    f"{medium_risk:,}"
)

c4.metric(
    "🟢 Low Risk",
    f"{low_risk:,}"
)

c5.metric(
    "⚠️ Deterioration",
    f"{deterioration:,}",
    f"{deterioration_pct:.2f}%"
)

st.divider()

# ============================================================
# OVERVIEW
# ============================================================

if page == "📊 Overview":

    st.header("📊 Clinical Analytics Overview")

    col1, col2 = st.columns(2)

    # Risk distribution
    with col1:

        risk_counts = (
            risk_df["risk_level"]
            .value_counts()
            .reindex(["LOW", "MEDIUM", "HIGH"])
            .fillna(0)
            .reset_index()
        )

        risk_counts.columns = ["Risk Level", "Count"]

        fig = px.bar(
            risk_counts,
            x="Risk Level",
            y="Count",
            text="Count",
            title="Patient Risk Distribution"
        )

        fig.update_traces(
            texttemplate="%{text:,}",
            textposition="outside"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # Prediction distribution
    with col2:

        prediction_counts = (
            risk_df["prediction"]
            .value_counts()
            .reset_index()
        )

        prediction_counts.columns = [
            "Prediction",
            "Count"
        ]

        prediction_counts["Prediction"] = (
            prediction_counts["Prediction"]
            .map({
                0: "No Deterioration",
                1: "Deterioration"
            })
        )

        fig = px.pie(
            prediction_counts,
            names="Prediction",
            values="Count",
            hole=0.4,
            title="ML Prediction Distribution"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.subheader("📈 Clinical KPIs")

    kpi_display = kpis.copy()

    kpi_display["value"] = kpi_display["value"].round(2)

    st.dataframe(
        kpi_display,
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# RISK MONITORING
# ============================================================

elif page == "🔴 Risk Monitoring":

    st.header("🔴 Patient Risk Monitoring")

    # Filters
    col1, col2 = st.columns(2)

    with col1:

        selected_risk = st.multiselect(
            "Risk Level",
            ["LOW", "MEDIUM", "HIGH"],
            default=["HIGH"]
        )

    with col2:

        min_probability = st.slider(
            "Minimum Risk Probability",
            0.0,
            1.0,
            0.0,
            0.05
        )

    filtered = risk_df[
        (risk_df["risk_level"].isin(selected_risk))
        &
        (risk_df["risk_probability"] >= min_probability)
    ]

    st.metric(
        "Matching Records",
        f"{len(filtered):,}"
    )

    st.divider()

    display_columns = [
        "heart_rate",
        "respiratory_rate",
        "spo2_pct",
        "temperature_c",
        "systolic_bp",
        "diastolic_bp",
        "sepsis_risk_score",
        "risk_probability",
        "risk_level",
        "prediction"
    ]

    available_columns = [
        c for c in display_columns
        if c in filtered.columns
    ]

    st.dataframe(
        filtered[available_columns]
        .sort_values(
            "risk_probability",
            ascending=False
        )
        .head(200),
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Risk Probability Distribution")

    fig = px.histogram(
        risk_df,
        x="risk_probability",
        nbins=50,
        color="risk_level",
        title="ML Risk Probability"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ============================================================
# CLINICAL ALERTS
# ============================================================

elif page == "🚨 Clinical Alerts":

    st.header("🚨 Clinical Alerts")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Alerts",
        f"{len(alerts):,}"
    )

    alert_high = int(
        (alerts["risk_level"] == "HIGH").sum()
    )

    alert_medium = int(
        (alerts["risk_level"] == "MEDIUM").sum()
    )

    col2.metric(
        "🔴 High Alerts",
        f"{alert_high:,}"
    )

    col3.metric(
        "🟠 Medium Alerts",
        f"{alert_medium:,}"
    )

    st.divider()

    alert_counts = (
        alerts["risk_level"]
        .value_counts()
        .reindex(["LOW", "MEDIUM", "HIGH"])
        .fillna(0)
        .reset_index()
    )

    alert_counts.columns = [
        "Risk Level",
        "Count"
    ]

    fig = px.bar(
        alert_counts,
        x="Risk Level",
        y="Count",
        text="Count",
        title="Clinical Alert Severity"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("🚨 Alert Records")

    alert_filter = st.multiselect(
        "Filter Alerts",
        ["LOW", "MEDIUM", "HIGH"],
        default=["MEDIUM", "HIGH"]
    )

    filtered_alerts = alerts[
        alerts["risk_level"].isin(alert_filter)
    ]

    st.dataframe(
        filtered_alerts.head(300),
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# VITAL ANALYTICS
# ============================================================

elif page == "❤️ Vital Analytics":

    st.header("❤️ Vital Signs Analytics")

    col1, col2 = st.columns(2)

    with col1:

        fig = px.histogram(
            risk_df,
            x="heart_rate",
            nbins=50,
            title="Heart Rate Distribution"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with col2:

        fig = px.histogram(
            risk_df,
            x="spo2_pct",
            nbins=50,
            title="SpO₂ Distribution"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    col1, col2 = st.columns(2)

    with col1:

        fig = px.histogram(
            risk_df,
            x="respiratory_rate",
            nbins=50,
            title="Respiratory Rate Distribution"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with col2:

        fig = px.histogram(
            risk_df,
            x="temperature_c",
            nbins=50,
            title="Temperature Distribution"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.subheader("🫁 SpO₂ vs Risk Probability")

    sample = risk_df.sample(
        min(10000, len(risk_df)),
        random_state=42
    )

    fig = px.scatter(
        sample,
        x="spo2_pct",
        y="risk_probability",
        color="risk_level",
        opacity=0.6,
        title="SpO₂ and Predicted Risk"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ============================================================
# ML PREDICTIONS
# ============================================================

elif page == "🤖 ML Predictions":

    st.header("🤖 Machine Learning Predictions")

    st.info(
        "Random Forest classifier trained to predict "
        "patient deterioration within the next 12 hours."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Model",
        "Random Forest"
    )

    col2.metric(
        "Accuracy",
        "90.75%"
    )

    col3.metric(
        "Training Records",
        "334,292"
    )

    st.divider()

    st.subheader("🔍 Feature Importance")

    feature_plot = feature_importance.sort_values(
        "importance",
        ascending=True
    )

    fig = px.bar(
        feature_plot,
        x="importance",
        y="feature",
        orientation="h",
        title="Random Forest Feature Importance"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("📊 Model Performance")

    performance = pd.DataFrame({
        "Metric": [
            "Accuracy",
            "Test Records",
            "High-risk Recall",
            "High-risk Precision"
        ],
        "Value": [
            "90.75%",
            "83,574",
            "81%",
            "35%"
        ]
    })

    st.dataframe(
        performance,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("🧠 Important Predictive Signals")

    top_features = feature_importance.head(8)

    st.dataframe(
        top_features,
        use_container_width=True,
        hide_index=True
    )

# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "⚠️ This platform is an analytics and prediction demonstration "
    "and is not a clinical diagnostic system."
)
