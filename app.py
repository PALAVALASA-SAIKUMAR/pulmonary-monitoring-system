import streamlit as st
import pandas as pd
import os
from alert_system import process_dataset

st.set_page_config(page_title="Pulmonary Monitoring System", layout="wide")
st.sidebar.title("🫁 Pulmonary Monitoring System")
page = st.sidebar.radio("Navigation", ["Dashboard", "Alert History"])

DATA_FOLDER = "data"
if page == "Dashboard":
    st.title("🫁 Pulmonary Monitoring System")
    dataset_files = [f for f in os.listdir(DATA_FOLDER) if f.endswith(".csv")]
    if not dataset_files:
        st.warning("No datasets found inside data folder.")
        st.stop()
    selected_dataset = st.selectbox(
        "Select Dataset",
        dataset_files)
    
    file_path = os.path.join(DATA_FOLDER, selected_dataset)
    df = pd.read_csv(file_path)
    col1, col2, col3, col4 = st.columns(4)
    population = len(df)
    patients = df["case_id"].nunique()
    high_risk = len(df[df["risk_tier"] == "High"])
    if os.path.exists("alert_log.csv"):
        alert_log = pd.read_csv("alert_log.csv")
        alerts_sent = len(alert_log[alert_log["dataset"] == selected_dataset])
    else:
        alerts_sent = 0
    col1.metric("Population", population)
    col2.metric("Patients", patients)
    col3.metric("High Risk", high_risk)
    col4.metric("Alerts Sent", alerts_sent)
    st.markdown("---")
    st.subheader("Dataset Preview")
    required_columns = [
        "case_id",
        "name",
        "age",
        "sex",
        "risk_tier",
        "risk_score",
        "urgency",
        "escalation_required",
        "email"]

    available_columns = [col for col in required_columns if col in df.columns]
    st.dataframe(df[available_columns])
    st.markdown("---")
    if st.button("Start Automated Monitoring"):
        with st.spinner("Monitoring all datasets..."):
            for file in dataset_files:
                full_path = os.path.join(DATA_FOLDER, file)
                process_dataset(full_path)
        st.success("Monitoring Completed Successfully!")

elif page == "Alert History":
    st.title("Alert History")
    if os.path.exists("alert_log.csv"):
        alert_df = pd.read_csv("alert_log.csv")
        st.metric("Total Alerts Sent", len(alert_df))
        st.markdown("---")
        datasets = alert_df["dataset"].unique()
        selected_filter = st.selectbox(
            "Filter by Dataset",
            ["All"] + list(datasets))
        if selected_filter != "All":
            filtered_df = alert_df[alert_df["dataset"] == selected_filter]
        else:
            filtered_df = alert_df
        st.dataframe(filtered_df)
    else:
        st.warning("No alerts have been sent yet.")