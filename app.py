import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import joblib
from pathlib import Path

# Page Configuration
st.set_page_config(
    page_title="Digital Twin - Smart Manufacturing",
    page_icon="🏭",
    layout="wide"
)

# Dashboard Heading
st.title("🏭 Digital Twin for Smart Manufacturing")

st.markdown(
    "### AI-Powered Machine Monitoring and Predictive Maintenance"
)

st.write(
    "Monitor machine operating conditions and predict "
    "potential machine failures using Machine Learning."
)

st.divider()

# Sidebar
st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select Module",
    ["Dashboard", "Machine Monitoring", "Failure Prediction"]
)

# Main Dashboard
if page == "Dashboard":

    st.subheader("Manufacturing Dashboard")

    col1, col2, col3 = st.columns(3)

    col1.metric("System", "Online")
    col2.metric("ML Model", "Logistic Regression")
    col3.metric("Monitoring", "Active")

    st.info(
        "Welcome to the Digital Twin Smart Manufacturing System."
    )

# Machine Monitoring
elif page == "Machine Monitoring":

    st.subheader("Machine Operating Parameters")

    col1, col2 = st.columns(2)

    with col1:
        air_temp = st.number_input(
            "Air Temperature (K)", value=300.0
        )

        process_temp = st.number_input(
            "Process Temperature (K)", value=310.0
        )

        rpm = st.number_input(
            "Rotational Speed (rpm)", value=1500
        )

    with col2:
        torque = st.number_input(
            "Torque (Nm)", value=40.0
        )

        tool_wear = st.number_input(
            "Tool Wear (min)", value=100
        )

        machine_type = st.selectbox(
            "Machine Type", ["L", "M", "H"]
        )

    if st.button("Display Machine Parameters"):

        st.success("Machine Parameters Updated!")

        st.write("Air Temperature:", air_temp, "K")
        st.write("Process Temperature:", process_temp, "K")
        st.write("Rotational Speed:", rpm, "rpm")
        st.write("Torque:", torque, "Nm")
        st.write("Tool Wear:", tool_wear, "min")
        st.write("Machine Type:", machine_type)

# Failure Prediction
elif page == "Failure Prediction":

    st.subheader("Machine Failure Prediction")

    st.info(
        "Machine prediction functionality will be connected "
        "to the trained Machine Learning model in the next step."
    )