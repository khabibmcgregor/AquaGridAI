
def calculate_runoff_potential(zone, rainfall_mm):
    rainfall_m = rainfall_mm / 1000

    return (
        zone["area_m2"]
        * rainfall_m
        * zone["runoff_coefficient"]
    )


def calculate_pavement_score(zone):
    infiltration = min(
        zone["infiltration_mm_hr"] / 40, 1
    )

    slope_score = max(
        0, 1 - zone["slope_percent"] / 5
    )

    runoff_score = min(
        zone["runoff_coefficient"] / 0.90, 1
    )

    score = (
        35 * runoff_score
        + 35 * infiltration
        + 30 * slope_score
    )

    return round(score, 2)


def calculate_bioswale_score(zone):
    runoff_score = min(
        zone["runoff_coefficient"] / 0.90, 1
    )

    slope_score = max(
        0, 1 - zone["slope_percent"] / 5
    )

    drainage_score = max(
        0, 1 - zone["drainage_distance_m"] / 100
    )

    area_score = min(
        zone["area_m2"] / 1500, 1
    )

    score = (
        35 * runoff_score
        + 25 * slope_score
        + 20 * drainage_score
        + 20 * area_score
    )

    return round(score, 2)


def analyze_campus(zones, rainfall_mm):

    results = []

    for zone in zones:

        runoff = calculate_runoff_potential(
            zone, rainfall_mm
        )

        if not zone["available_for_intervention"]:
            results.append({
                "zone_id": zone["id"],
                "zone_name": zone["name"],
                "runoff_potential_m3": round(runoff, 2),
                "status": "Unavailable for intervention",
                "pavement_score": None,
                "bioswale_score": None
            })
            continue

        pavement_score = calculate_pavement_score(zone)
        bioswale_score = calculate_bioswale_score(zone)

        if zone["surface"] in ["asphalt", "concrete", "mixed"]:
            pavement_candidate = pavement_score
        else:
            pavement_candidate = None

        results.append({
            "zone_id": zone["id"],
            "zone_name": zone["name"],
            "runoff_potential_m3": round(runoff, 2),
            "status": "Available",
            "pavement_score": pavement_candidate,
            "bioswale_score": bioswale_score
        })

    pavement_ranking = sorted(
        [
            r for r in results
            if r["pavement_score"] is not None
        ],
        key=lambda x: x["pavement_score"],
        reverse=True
    )

    bioswale_ranking = sorted(
        [
            r for r in results
            if r["status"] == "Available"
        ],
        key=lambda x: x["bioswale_score"],
        reverse=True
    )

    return {
        "rainfall_mm": rainfall_mm,
        "total_zones": len(zones),
        "pavement_ranking": pavement_ranking,
        "bioswale_ranking": bioswale_ranking,
        "zone_analysis": results
    }
