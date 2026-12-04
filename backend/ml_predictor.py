
import joblib
import pandas as pd
from pathlib import Path

MODEL_PATH = Path(__file__).with_name(
    "flood_risk_model.joblib"
)

saved_data = joblib.load(MODEL_PATH)

model = saved_data["model"]
features = saved_data["features"]


def predict_flood_risk(
    rainfall_mm_hr,
    area_m2,
    runoff_coefficient,
    infiltration_mm_hr,
    slope_percent,
    drainage_distance_m
):

    input_data = pd.DataFrame([{
        "rainfall_mm_hr": rainfall_mm_hr,
        "area_m2": area_m2,
        "runoff_coefficient": runoff_coefficient,
        "infiltration_mm_hr": infiltration_mm_hr,
        "slope_percent": slope_percent,
        "drainage_distance_m": drainage_distance_m
    }], columns=features)

    prediction = model.predict(input_data)[0]

    probabilities = model.predict_proba(input_data)[0]

    confidence = {
        label: round(float(probability) * 100, 2)
        for label, probability in zip(
            model.classes_, probabilities
        )
    }

    return {
        "predicted_risk": prediction,
        "class_probabilities_percent": confidence,
        "model_type": "Random Forest",
        "data_basis": "Synthetic training data"
    }
