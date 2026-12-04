
import numpy as np
import pandas as pd
import joblib

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report


# Reproducible synthetic training data
np.random.seed(42)

number_of_samples = 2000

rainfall = np.random.uniform(10, 150, number_of_samples)
area = np.random.uniform(500, 5000, number_of_samples)
runoff_coefficient = np.random.uniform(0.20, 0.95, number_of_samples)
infiltration = np.random.uniform(2, 60, number_of_samples)
slope = np.random.uniform(0.2, 5, number_of_samples)
drainage_distance = np.random.uniform(5, 150, number_of_samples)


# Engineering-inspired synthetic risk index
runoff_volume = (
    area * rainfall / 1000 * runoff_coefficient
)

risk_index = (
    0.40 * (runoff_volume / 100)
    + 0.20 * (1 - infiltration / 60)
    + 0.15 * (drainage_distance / 150)
    + 0.15 * (slope / 5)
    + 0.10 * (rainfall / 150)
)


# Create three synthetic risk classes
risk_class = np.where(
    risk_index < 0.45,
    "Low",
    np.where(risk_index < 1.10, "Moderate", "High")
)


# Prepare model dataset
data = pd.DataFrame({
    "rainfall_mm_hr": rainfall,
    "area_m2": area,
    "runoff_coefficient": runoff_coefficient,
    "infiltration_mm_hr": infiltration,
    "slope_percent": slope,
    "drainage_distance_m": drainage_distance,
    "risk": risk_class
})

features = [
    "rainfall_mm_hr",
    "area_m2",
    "runoff_coefficient",
    "infiltration_mm_hr",
    "slope_percent",
    "drainage_distance_m"
]

X = data[features]
y = data["risk"]


# Split data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)


# Train Random Forest
model = RandomForestClassifier(
    n_estimators=150,
    max_depth=10,
    random_state=42,
    class_weight="balanced"
)

model.fit(X_train, y_train)


# Evaluate model
predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

print("AQUAGRID AI - ML MODEL")
print("----------------------")
print("Training samples:", len(X_train))
print("Testing samples:", len(X_test))
print("Model accuracy:", round(accuracy * 100, 2), "%")

print("\nClassification report:")
print(classification_report(y_test, predictions))


# Save model and feature information
joblib.dump(
    {
        "model": model,
        "features": features
    },
    "flood_risk_model.joblib"
)

print("Model saved successfully!")
