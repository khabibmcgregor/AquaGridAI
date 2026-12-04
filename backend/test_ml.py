
from ml_predictor import predict_flood_risk

result = predict_flood_risk(
    rainfall_mm_hr=100,
    area_m2=1200,
    runoff_coefficient=0.90,
    infiltration_mm_hr=5,
    slope_percent=1.5,
    drainage_distance_m=55
)

print("\nAQUAGRID AI FLOOD PREDICTION")
print("----------------------------")

for key, value in result.items():
    print(key, ":", value)
