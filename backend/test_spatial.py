
import json

from spatial_optimizer import analyze_campus

with open("campus_data.json", "r") as file:
    campus = json.load(file)

zones = campus["zones"]

# Demonstration rainfall event
rainfall_mm = 50

results = analyze_campus(zones, rainfall_mm)

print("\n========== AQUAGRID AI ==========")
print("SPATIAL OPTIMIZATION RESULTS")
print("Rainfall:", rainfall_mm, "mm")

print("\n--- PERMEABLE PAVEMENT RANKING ---")

for index, zone in enumerate(
    results["pavement_ranking"], start=1
):
    print(
        index,
        zone["zone_id"],
        zone["zone_name"],
        "| Score:", zone["pavement_score"],
        "| Runoff:", zone["runoff_potential_m3"], "m3"
    )

print("\n--- BIOSWALE RANKING ---")

for index, zone in enumerate(
    results["bioswale_ranking"], start=1
):
    print(
        index,
        zone["zone_id"],
        zone["zone_name"],
        "| Score:", zone["bioswale_score"],
        "| Runoff:", zone["runoff_potential_m3"], "m3"
    )

print("\nAnalysis completed successfully!")
