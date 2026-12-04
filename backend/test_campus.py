
import json

with open("campus_data.json", "r") as file:
    campus = json.load(file)

zones = campus["zones"]

total_area = sum(zone["area_m2"] for zone in zones)

print("PROJECT:", campus["project"])
print("SITE:", campus["site"])
print("NUMBER OF ZONES:", len(zones))
print("TOTAL AREA:", total_area, "m2")

print("\nZONE DETAILS:")

for zone in zones:
    print(
        zone["id"],
        zone["name"],
        "| Area:", zone["area_m2"],
        "| Surface:", zone["surface"],
        "| Infiltration:", zone["infiltration_mm_hr"]
    )
