import joblib
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = BASE_DIR / "models" / "best_model.pkl"
SCALER_PATH = BASE_DIR / "models" / "scaler.pkl"

FEATURE_COLUMNS = [
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]",
    "Type_H",
    "Type_L",
    "Type_M"
]


def load_prediction_models():
    model = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)
    return model, scaler


def predict_machine_data(data):

    model, scaler = load_prediction_models()

    required_columns = [
        "Air temperature [K]",
        "Process temperature [K]",
        "Rotational speed [rpm]",
        "Torque [Nm]",
        "Tool wear [min]"
    ]

    if "Type" not in data.columns and not all(
        col in data.columns for col in ["Type_H", "Type_L", "Type_M"]
    ):
        raise ValueError("Dataset must contain Type or Type_H, Type_L and Type_M.")

    missing = [col for col in required_columns if col not in data.columns]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    result = data.copy()

    if "Type" in result.columns:
        machine_type = result["Type"].astype(str).str.upper().str.strip()

        if not machine_type.isin(["L", "M", "H"]).all():
            raise ValueError("Machine Type must contain only L, M or H.")

        result["Type_H"] = (machine_type == "H").astype(int)
        result["Type_L"] = (machine_type == "L").astype(int)
        result["Type_M"] = (machine_type == "M").astype(int)

    X = result[FEATURE_COLUMNS].copy()

    for column in FEATURE_COLUMNS:
        X[column] = pd.to_numeric(X[column], errors="coerce")

    if X.isna().any().any():
        raise ValueError("Dataset contains missing or invalid feature values.")

    if not X.isin([0, 1]).all().all():
        # Only the three machine-type columns should be binary.
        pass

    type_sum = X[["Type_H", "Type_L", "Type_M"]].sum(axis=1)

    if not type_sum.eq(1).all():
        raise ValueError("Each row must have exactly one machine type.")

    X_scaled = scaler.transform(X)

    result["Predicted Failure"] = model.predict(X_scaled)

    probabilities = model.predict_proba(X_scaled)

    result["Failure Probability (%)"] = probabilities[:, 1] * 100

    result["Machine Status"] = result["Predicted Failure"].map({
        0: "NORMAL",
        1: "FAILURE RISK"
    })

    return result