import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(
    page_title="Credit Card Risk Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
.main {background-color: #0e1117;}
[data-testid="stMetric"] {
    background-color: #161b22;
    border: 1px solid #30363d;
    padding: 14px;
    border-radius: 12px;
}
div[data-testid="stSidebar"] {background-color: #111827;}
</style>
""", unsafe_allow_html=True)

REQUIRED_COLUMNS = [
    "Customer_ID", "Age", "Occupation", "Annual_Income", "Credit_Score",
    "Missed_Payments", "Late_Payment_Count", "Number_of_Defaults",
    "Debt_To_Income_Ratio", "Credit_Utilization", "Fraud_Flag"
]

def find_default_file():
    candidates = [
        Path("data/Credir_Card_Bank.xlsx"),
        Path("Credir_Card_Bank.xlsx"),
        Path("Credit_Card_Bank.xlsx")
    ]
    return next((p for p in candidates if p.exists()), None)

@st.cache_data
def load_data(uploaded_file=None, file_path=None):
    if uploaded_file is not None:
        name = uploaded_file.name.lower()
        if name.endswith(".csv"):
            return pd.read_csv(uploaded_file)
        return pd.read_excel(uploaded_file)

    if file_path:
        if str(file_path).lower().endswith(".csv"):
            return pd.read_csv(file_path)
        return pd.read_excel(file_path)

    return pd.DataFrame()

def add_features(df):
    df = df.copy()

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(
            "Missing required columns: " + ", ".join(missing)
        )

    df["Default_Flag"] = np.where(
        df["Number_of_Defaults"] > 0, "Default", "No Default"
    )

    df["Missed_Payment_Flag"] = np.where(
        df["Missed_Payments"] > 0, "Missed Payment", "No Missed Payment"
    )

    df["Late_Payment_Flag"] = np.where(
        df["Late_Payment_Count"] > 0, "Late Payment", "No Late Payment"
    )

    df["Risk_Score"] = (
        (df["Number_of_Defaults"] > 0).astype(int) * 40 +
        (df["Missed_Payments"] >= 4).astype(int) * 20 +
        (df["Late_Payment_Count"] >= 6).astype(int) * 15 +
        (df["Credit_Score"] < 650).astype(int) * 15 +
        (df["Debt_To_Income_Ratio"] >= 0.50).astype(int) * 5 +
        (df["Credit_Utilization"] >= 80).astype(int) * 5
    )

    df["Risk_Category"] = pd.cut(
        df["Risk_Score"],
        bins=[-1, 19, 39, 59, 100],
        labels=["Low Risk", "Moderate Risk", "High Risk", "Very High Risk"]
    )

    df["Age_Group"] = pd.cut(
        df["Age"],
        bins=[-np.inf, 24, 34, 44, 54, np.inf],
        labels=["18-24", "25-34", "35-44", "45-54", "55+"]
    )

    return df

def format_indian_currency(value):
    return f"₹{value:,.0f}"

def main():
    st.title("📊 Credit Card Bank Risk Analytics Dashboard")
    st.caption(
        "Customer risk segmentation, default analysis, payment behaviour and high-risk customer monitoring"
    )

    with st.sidebar:
        st.header("📁 Data Source")
        uploaded = st.file_uploader(
            "Upload Credit Card Dataset",
            type=["xlsx", "xls", "csv"],
            help="Upload the dataset used in your Jupyter Notebook."
        )

        default_file = find_default_file()
        if uploaded is None and default_file is None:
            st.info("Upload your Excel/CSV dataset to start the dashboard.")

    try:
        raw_df = load_data(
            uploaded_file=uploaded,
            file_path=str(default_file) if uploaded is None and default_file else None
        )
        if raw_df.empty:
            st.stop()
        df = add_features(raw_df)
    except Exception as e:
        st.error(f"Unable to load the dataset: {e}")
        st.info("Required columns: " + ", ".join(REQUIRED_COLUMNS))
        st.stop()

    # Sidebar filters
    with st.sidebar:
        st.divider()
        st.header("🔎 Filters")

        risk_options = list(df["Risk_Category"].dropna().unique())
        selected_risk = st.multiselect(
            "Risk Category", risk_options, default=risk_options
        )

        occupation_options = sorted(df["Occupation"].dropna().astype(str).unique())
        selected_occupation = st.multiselect(
            "Occupation", occupation_options, default=occupation_options
        )

        age_options = list(df["Age_Group"].dropna().astype(str).unique())
        selected_age = st.multiselect(
            "Age Group", age_options, default=age_options
        )

        fraud_options = ["All"] + sorted(df["Fraud_Flag"].dropna().astype(str).unique())
        selected_fraud = st.selectbox("Fraud Flag", fraud_options)

    filtered = df[
        df["Risk_Category"].astype(str).isin([str(x) for x in selected_risk]) &
        df["Occupation"].astype(str).isin(selected_occupation) &
        df["Age_Group"].astype(str).isin(selected_age)
    ].copy()

    if selected_fraud != "All":
        filtered = filtered[filtered["Fraud_Flag"].astype(str) == selected_fraud]

    if filtered.empty:
        st.warning("No records match the selected filters.")
        st.stop()

    # KPI section
    total_customers = len(filtered)
    default_count = int((filtered["Number_of_Defaults"] > 0).sum())
    default_rate = (filtered["Number_of_Defaults"] > 0).mean() * 100
    high_risk_count = int(
        filtered["Risk_Category"].isin(["High Risk", "Very High Risk"]).sum()
    )
    avg_credit_score = filtered["Credit_Score"].mean()
    avg_utilization = filtered["Credit_Utilization"].mean()

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Total Customers", f"{total_customers:,}")
    c2.metric("Default Rate", f"{default_rate:.2f}%")
    c3.metric("High-Risk Customers", f"{high_risk_count:,}")
    c4.metric("Avg Credit Score", f"{avg_credit_score:.0f}")
    c5.metric("Avg Utilization", f"{avg_utilization:.1f}%")
    c6.metric("Fraud Flags", f"{(filtered['Fraud_Flag'].astype(str) == 'Yes').sum():,}")

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🏠 Overview",
        "⚠️ Risk Analysis",
        "👥 Customer Segments",
        "🚨 High-Risk Customers",
        "📋 Data Explorer"
    ])

    with tab1:
        left, right = st.columns(2)

        risk_counts = (
            filtered["Risk_Category"].astype(str)
            .value_counts()
            .reindex(["Low Risk", "Moderate Risk", "High Risk", "Very High Risk"])
            .dropna()
            .reset_index()
        )
        risk_counts.columns = ["Risk_Category", "Customers"]

        with left:
            fig = px.pie(
                risk_counts, names="Risk_Category", values="Customers",
                title="Risk Category Distribution", hole=0.55
            )
            st.plotly_chart(fig, use_container_width=True)

        with right:
            default_by_age = filtered.groupby("Age_Group", observed=False).agg(
                Default_Rate=("Number_of_Defaults", lambda x: (x > 0).mean() * 100)
            ).reset_index()

            fig = px.bar(
                default_by_age, x="Age_Group", y="Default_Rate",
                title="Default Rate by Age Group",
                labels={"Default_Rate": "Default Rate (%)", "Age_Group": "Age Group"}
            )
            st.plotly_chart(fig, use_container_width=True)

        col1, col2 = st.columns(2)

        with col1:
            fig = px.histogram(
                filtered, x="Credit_Score", nbins=20,
                title="Credit Score Distribution"
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            fig = px.scatter(
                filtered,
                x="Credit_Score",
                y="Debt_To_Income_Ratio",
                color="Risk_Category",
                title="Credit Score vs Debt-to-Income Ratio",
                hover_data=["Customer_ID", "Occupation", "Risk_Score"]
            )
            st.plotly_chart(fig, use_container_width=True)

    with tab2:
        col1, col2 = st.columns(2)

        with col1:
            payment_default = filtered.groupby("Missed_Payments").agg(
                Avg_Defaults=("Number_of_Defaults", "mean"),
                Avg_Credit_Score=("Credit_Score", "mean")
            ).reset_index()

            fig = px.line(
                payment_default, x="Missed_Payments", y="Avg_Defaults",
                markers=True,
                title="Missed Payments vs Average Defaults"
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            late_default = filtered.groupby("Late_Payment_Count").agg(
                Avg_Defaults=("Number_of_Defaults", "mean"),
                Avg_Missed_Payments=("Missed_Payments", "mean")
            ).reset_index()

            fig = px.bar(
                late_default, x="Late_Payment_Count", y="Avg_Defaults",
                title="Late Payments vs Average Defaults"
            )
            st.plotly_chart(fig, use_container_width=True)

        col1, col2 = st.columns(2)

        with col1:
            fig = px.scatter(
                filtered,
                x="Credit_Utilization",
                y="Missed_Payments",
                color="Risk_Category",
                size="Number_of_Defaults",
                title="Credit Utilization vs Missed Payments",
                hover_data=["Customer_ID", "Credit_Score", "Risk_Score"]
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            corr_cols = [
                "Missed_Payments", "Late_Payment_Count",
                "Number_of_Defaults", "Credit_Score",
                "Debt_To_Income_Ratio", "Credit_Utilization", "Risk_Score"
            ]
            corr = filtered[corr_cols].corr().round(2)

            fig = px.imshow(
                corr, text_auto=True, aspect="auto",
                title="Risk Metrics Correlation Matrix"
            )
            st.plotly_chart(fig, use_container_width=True)

        st.info(
            "Risk Score is an analytical segmentation score from the original notebook. "
            "It is not a bank underwriting or lending decision score."
        )

    with tab3:
        occupation_risk = filtered.groupby("Occupation").agg(
            Customers=("Customer_ID", "count"),
            Avg_Credit_Score=("Credit_Score", "mean"),
            Avg_Missed_Payments=("Missed_Payments", "mean"),
            Avg_Late_Payments=("Late_Payment_Count", "mean"),
            Default_Rate=("Number_of_Defaults", lambda x: (x > 0).mean() * 100),
            Avg_DTI=("Debt_To_Income_Ratio", "mean"),
            Avg_Credit_Utilization=("Credit_Utilization", "mean"),
            High_Risk_Customers=("Risk_Category", lambda x: x.isin(["High Risk", "Very High Risk"]).sum())
        ).reset_index().sort_values("Default_Rate", ascending=False)

        fig = px.bar(
            occupation_risk,
            x="Occupation", y="Default_Rate",
            hover_data=["Customers", "Avg_Credit_Score", "High_Risk_Customers"],
            title="Default Rate Across Occupations"
        )
        st.plotly_chart(fig, use_container_width=True)

        col1, col2 = st.columns(2)

        with col1:
            fig = px.box(
                filtered, x="Risk_Category", y="Credit_Score",
                title="Credit Score by Risk Category"
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            fraud_risk = (
                filtered.groupby(["Fraud_Flag", "Risk_Category"], observed=False)
                .size().reset_index(name="Customers")
            )
            fig = px.bar(
                fraud_risk, x="Fraud_Flag", y="Customers",
                color="Risk_Category", barmode="group",
                title="Fraud Flag vs Risk Category"
            )
            st.plotly_chart(fig, use_container_width=True)

        st.subheader("Occupation Risk Summary")
        st.dataframe(occupation_risk.round(2), use_container_width=True)

    with tab4:
        high_risk = filtered[
            filtered["Risk_Category"].isin(["High Risk", "Very High Risk"])
        ].sort_values(
            by=["Risk_Score", "Number_of_Defaults", "Missed_Payments", "Late_Payment_Count"],
            ascending=False
        )

        st.subheader(f"High-Risk Customers ({len(high_risk):,})")

        display_cols = [
            "Customer_ID", "Age", "Gender", "Employment_Type", "Occupation",
            "Annual_Income", "Credit_Score", "Missed_Payments",
            "Late_Payment_Count", "Number_of_Defaults",
            "Debt_To_Income_Ratio", "Credit_Utilization",
            "Fraud_Flag", "Risk_Score", "Risk_Category"
        ]
        available_cols = [c for c in display_cols if c in high_risk.columns]

        st.dataframe(
            high_risk[available_cols],
            use_container_width=True,
            height=500
        )

        csv = high_risk[available_cols].to_csv(index=False).encode("utf-8")
        st.download_button(
            "⬇️ Download High-Risk Customers CSV",
            data=csv,
            file_name="high_risk_customers.csv",
            mime="text/csv"
        )

    with tab5:
        st.subheader("Dataset Preview")
        st.dataframe(filtered, use_container_width=True, height=500)

        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Data Quality")
            quality = pd.DataFrame({
                "Column": filtered.columns,
                "Missing Values": filtered.isnull().sum().values,
                "Data Type": filtered.dtypes.astype(str).values
            })
            st.dataframe(quality, use_container_width=True)

        with col2:
            st.subheader("Summary Statistics")
            st.dataframe(
                filtered.describe(include="all").T,
                use_container_width=True
            )

    st.divider()
    st.caption(
        "Built from Team_C_Risk_Analytics.ipynb | Credit Card Bank Risk Analytics"
    )

if __name__ == "__main__":
    main()
