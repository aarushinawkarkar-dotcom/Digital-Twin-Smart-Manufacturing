import streamlit as st
import pandas as pd
import numpy as np
import joblib
from pathlib import Path

# ---------------------------------------------------------
# Page configuration
# ---------------------------------------------------------
st.set_page_config(
    page_title="Digital Twin | Smart Manufacturing",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# The dashboard folder is one level below the project root.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_ROOT / "models" / "best_model.pkl"
SCALER_PATH = PROJECT_ROOT / "models" / "scaler.pkl"

FEATURE_COLUMNS = [
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]",
    "Type_H",
    "Type_L",
    "Type_M",
]


@st.cache_resource
def load_artifacts():
    """Load the trained classifier and scaler once per app session."""
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model file not found: {MODEL_PATH}")
    if not SCALER_PATH.exists():
        raise FileNotFoundError(f"Scaler file not found: {SCALER_PATH}")

    trained_model = joblib.load(MODEL_PATH)
    trained_scaler = joblib.load(SCALER_PATH)
    return trained_model, trained_scaler


try:
    model, scaler = load_artifacts()
    artifacts_ready = True
except Exception as exc:
    model, scaler = None, None
    artifacts_ready = False
    st.error("The trained model or scaler could not be loaded.")
    st.exception(exc)
    st.info(
        "Check that best_model.pkl and scaler.pkl are inside the project's "
        "'models' folder and that the repository folder structure is preserved."
    )

# ---------------------------------------------------------
# Sidebar navigation
# ---------------------------------------------------------
st.sidebar.title("🏭 Digital Twin")
st.sidebar.caption("Smart Manufacturing | Predictive Maintenance")
page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Machine Monitoring", "Failure Prediction"],
)
st.sidebar.divider()
st.sidebar.caption("Machine failure prediction prototype")

# ---------------------------------------------------------
# Header
# ---------------------------------------------------------
st.title("🏭 Digital Twin for Smart Manufacturing")
st.markdown(
    "AI-powered machine monitoring and predictive maintenance "
    "using machine operating parameters."
)

if artifacts_ready:
    st.success("Machine Learning model and scaler loaded successfully.")
else:
    st.warning("Prediction is unavailable until the model and scaler are loaded.")

st.divider()

# ---------------------------------------------------------
# Dashboard page
# ---------------------------------------------------------
if page == "Dashboard":
    st.subheader("Manufacturing Overview")
    col1, col2, col3 = st.columns(3)
    col1.metric("System Status", "Ready" if artifacts_ready else "Model unavailable")
    col2.metric("Prediction Model", "Logistic Regression")
    col3.metric("Input Features", "8")

    st.markdown("### About this Digital Twin")
    st.write(
        "This prototype represents a manufacturing machine through its operating "
        "parameters. A trained Machine Learning model analyses the entered "
        "conditions and estimates whether machine failure is likely."
    )

    st.markdown("### Monitoring workflow")
    flow_cols = st.columns(4)
    flow_cols[0].info("**1. Input**\n\nMachine operating data")
    flow_cols[1].info("**2. Preprocess**\n\nOne-hot encoding and scaling")
    flow_cols[2].info("**3. Predict**\n\nTrained ML model")
    flow_cols[3].info("**4. Result**\n\nFailure risk indication")

    st.caption(
        "Note: This is a software-based Digital Twin prototype. It uses manually "
        "entered or dataset-derived values; it is not connected to a live physical machine."
    )

# ---------------------------------------------------------
# Machine monitoring page
# ---------------------------------------------------------
elif page == "Machine Monitoring":
    st.subheader("Machine Operating Parameters")
    st.write("Enter the current operating conditions of the machine.")

    left, right = st.columns(2)
    with left:
        air_temp = st.number_input(
            "Air Temperature (K)", min_value=250.0, max_value=350.0,
            value=300.0, step=0.1
        )
        process_temp = st.number_input(
            "Process Temperature (K)", min_value=250.0, max_value=400.0,
            value=310.0, step=0.1
        )
        rpm = st.number_input(
            "Rotational Speed (rpm)", min_value=0, max_value=10000,
            value=1500, step=10
        )
    with right:
        torque = st.number_input(
            "Torque (Nm)", min_value=0.0, max_value=200.0,
            value=40.0, step=0.5
        )
        tool_wear = st.number_input(
            "Tool Wear (min)", min_value=0, max_value=1000,
            value=100, step=1
        )
        machine_type = st.selectbox("Machine Type", ["L", "M", "H"])

    if st.button("Display Machine Parameters", use_container_width=True):
        st.success("Machine parameters updated.")
        result = pd.DataFrame(
            {
                "Parameter": [
                    "Air Temperature", "Process Temperature",
                    "Rotational Speed", "Torque", "Tool Wear", "Machine Type"
                ],
                "Value": [
                    f"{air_temp:.1f} K", f"{process_temp:.1f} K",
                    f"{rpm} rpm", f"{torque:.1f} Nm",
                    f"{tool_wear} min", machine_type
                ],
            }
        )
        st.dataframe(result, hide_index=True, use_container_width=True)

# ---------------------------------------------------------
# Failure prediction page
# ---------------------------------------------------------
elif page == "Failure Prediction":
    st.subheader("Machine Failure Prediction")
    st.write(
        "Enter the machine's operating parameters and run the trained model "
        "to estimate the failure class."
    )

    left, right = st.columns(2)
    with left:
        pred_air_temp = st.number_input(
            "Air Temperature (K)", min_value=250.0, max_value=350.0,
            value=300.0, step=0.1, key="pred_air"
        )
        pred_process_temp = st.number_input(
            "Process Temperature (K)", min_value=250.0, max_value=400.0,
            value=310.0, step=0.1, key="pred_process"
        )
        pred_rpm = st.number_input(
            "Rotational Speed (rpm)", min_value=0, max_value=10000,
            value=1500, step=10, key="pred_rpm"
        )
    with right:
        pred_torque = st.number_input(
            "Torque (Nm)", min_value=0.0, max_value=200.0,
            value=40.0, step=0.5, key="pred_torque"
        )
        pred_tool_wear = st.number_input(
            "Tool Wear (min)", min_value=0, max_value=1000,
            value=100, step=1, key="pred_wear"
        )
        pred_machine_type = st.selectbox(
            "Machine Type", ["L", "M", "H"], key="pred_type"
        )

    st.caption(
        "The machine type is converted into the same three one-hot encoded "
        "columns used during model training."
    )

    if st.button("Predict Machine Failure", type="primary", use_container_width=True):
        if not artifacts_ready:
            st.error("Prediction cannot run because the model/scaler failed to load.")
        else:
            type_h = 1 if pred_machine_type == "H" else 0
            type_l = 1 if pred_machine_type == "L" else 0
            type_m = 1 if pred_machine_type == "M" else 0

            input_df = pd.DataFrame(
                [[
                    pred_air_temp,
                    pred_process_temp,
                    pred_rpm,
                    pred_torque,
                    pred_tool_wear,
                    type_h,
                    type_l,
                    type_m,
                ]],
                columns=FEATURE_COLUMNS,
            )

            try:
                scaled_input = scaler.transform(input_df)
                prediction = int(model.predict(scaled_input)[0])

                st.divider()
                st.subheader("Prediction Result")

                if hasattr(model, "predict_proba"):
                    probabilities = model.predict_proba(scaled_input)[0]
                    classes = list(model.classes_)
                    if 1 in classes:
                        failure_probability = float(probabilities[classes.index(1)])
                    else:
                        failure_probability = 0.0
                    st.metric(
                        "Estimated Failure Probability",
                        f"{failure_probability * 100:.2f}%"
                    )

                if prediction == 1:
                    st.error(
                        "⚠️ Potential machine failure predicted. "
                        "Inspect the machine and consider maintenance."
                    )
                else:
                    st.success(
                        "✅ No machine failure predicted for the entered parameters."
                    )

                st.markdown("**Input values used for prediction**")
                st.dataframe(input_df, hide_index=True, use_container_width=True)

                st.caption(
                    "This result is a model prediction, not a guarantee or a "
                    "replacement for physical inspection and maintenance procedures."
                )
            except Exception as exc:
                st.error("Prediction failed. Check the input features and saved artifacts.")
                st.exception(exc)

