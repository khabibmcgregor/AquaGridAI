
# =====================================================
# AQUAGRID AI
# Integrated Urban Stormwater Engineering API
# =====================================================

import json
from pathlib import Path
from spatial_optimizer import analyze_campus

from ml_predictor import predict_flood_risk

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from runoff import (
    calculate_weighted_coefficient,
    calculate_peak_runoff,
    calculate_runoff_volume
)

from recharge import (
    calculate_capture,
    calculate_recharge
)

from optimizer import optimize_infrastructure


app = FastAPI(
    title="AquaGrid AI",
    description="Urban Flood and Sustainable Drainage Planner",
    version="1.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -----------------------------
# INPUT MODELS
# -----------------------------

class Surface(BaseModel):
    name: str
    area: float = Field(gt=0)
    coefficient: float = Field(ge=0, le=1)


class SimulationInput(BaseModel):
    intensity: float = Field(ge=0)
    duration: float = Field(gt=0)
    surfaces: list[Surface]

    capture_fraction: float = Field(ge=0, le=1)
    storage_capacity: float = Field(ge=0)
    recharge_efficiency: float = Field(ge=0, le=1)

class FloodRiskInput(BaseModel):
    rainfall_mm_hr: float = Field(ge=0)
    area_m2: float = Field(gt=0)
    runoff_coefficient: float = Field(ge=0, le=1)
    infiltration_mm_hr: float = Field(ge=0)
    slope_percent: float = Field(ge=0)
    drainage_distance_m: float = Field(ge=0)


class OptimizationInput(BaseModel):
    runoff_volume: float = Field(ge=0)
    rainfall_mm: float = Field(ge=0)
    available_land_m2: float = Field(ge=0)
    budget: float = Field(ge=0)

    existing_coefficient: float = Field(
        default=0.90, ge=0, le=1
    )

    permeable_coefficient: float = Field(
        default=0.30, ge=0, le=1
    )

class FloodRiskInput(BaseModel):
    rainfall_mm_hr: float = Field(ge=0)
    area_m2: float = Field(gt=0)
    runoff_coefficient: float = Field(ge=0, le=1)
    infiltration_mm_hr: float = Field(ge=0)
    slope_percent: float = Field(ge=0)
    drainage_distance_m: float = Field(ge=0)

class CampusAnalysisInput(BaseModel):
    rainfall_mm: float = Field(gt=0)


# -----------------------------
# HOME ENDPOINT
# -----------------------------

@app.get("/")
def home():

    return {
        "project": "AquaGrid AI",
        "status": "Running",
        "modules": [
            "Runoff",
            "Recharge",
            "Optimization"
        ]
    }


# -----------------------------
# RUNOFF + RECHARGE
# -----------------------------

@app.post("/simulate")
def simulate(data: SimulationInput):

    try:

        surfaces = [
            surface.model_dump()
            for surface in data.surfaces
        ]

        total_area = sum(
            surface["area"]
            for surface in surfaces
        )

        coefficient = calculate_weighted_coefficient(
            surfaces
        )

        peak_runoff = calculate_peak_runoff(
            total_area,
            data.intensity,
            coefficient
        )

        rainfall_depth = (
            data.intensity * data.duration / 60
        )

        runoff_volume = calculate_runoff_volume(
            total_area,
            rainfall_depth,
            coefficient
        )

        capture = calculate_capture(
            runoff_volume,
            data.capture_fraction,
            data.storage_capacity
        )

        recharge = calculate_recharge(
            capture["captured_volume"],
            data.recharge_efficiency
        )

        return {

            "catchment_area_m2": total_area,

            "weighted_coefficient": round(
                coefficient, 4
            ),

            "peak_runoff_m3_s": round(
                peak_runoff, 5
            ),

            "runoff_volume_m3": round(
                runoff_volume, 3
            ),

            "captured_volume_m3": round(
                capture["captured_volume"], 3
            ),

            "overflow_volume_m3": round(
                capture["overflow_volume"], 3
            ),

            "potential_recharge_m3": round(
                recharge, 3
            )

        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# -----------------------------
# INFRASTRUCTURE OPTIMIZATION
# -----------------------------

@app.post("/optimize")
def optimize(data: OptimizationInput):

    try:

        result = optimize_infrastructure(

            runoff_volume=data.runoff_volume,

            rainfall_mm=data.rainfall_mm,

            available_land_m2=data.available_land_m2,

            budget=data.budget,

            existing_coefficient=data.existing_coefficient,

            permeable_coefficient=data.permeable_coefficient

        )

        return {
            "project": "AquaGrid AI",
            "optimization_results": result
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

@app.post("/analyze-campus")
def analyze_campus_api(data: CampusAnalysisInput):

    try:
        # Load campus demonstration data
        file_path = Path(__file__).with_name("campus_data.json")

        with open(file_path, "r") as file:
            campus = json.load(file)

        zones = campus["zones"]

        # Run spatial analysis
        results = analyze_campus(
            zones,
            data.rainfall_mm
        )

        return {
            "project": "AquaGrid AI",
            "site": campus["site"],
            "rainfall_mm": data.rainfall_mm,
            "analysis": results
        }

    except FileNotFoundError:
        raise HTTPException(
            status_code=500,
            detail="Campus data file not found"
        )

    except (ValueError, KeyError) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

@app.get("/campus-map")
def campus_map():

    try:
        base_path = Path(__file__).parent

        with open(base_path / "campus_data.json", "r") as file:
            campus = json.load(file)

        with open(base_path / "campus_map.json", "r") as file:
            map_layout = json.load(file)

        rainfall_mm = 50

        analysis = analyze_campus(
            campus["zones"],
            rainfall_mm
        )

        analysis_by_id = {
            zone["zone_id"]: zone
            for zone in analysis["zone_analysis"]
        }

        map_zones = []

        for position in map_layout["zones"]:

            zone_id = position["zone_id"]
            result = analysis_by_id[zone_id]

            runoff = result["runoff_potential_m3"]

            if runoff >= 30:
                risk = "High"
            elif runoff >= 15:
                risk = "Moderate"
            else:
                risk = "Low"

            map_zones.append({
                "zone_id": zone_id,
                "x": position["x"],
                "y": position["y"],
                "runoff_m3": runoff,
                "risk": risk,
                "pavement_score": result["pavement_score"],
                "bioswale_score": result["bioswale_score"],
                "status": result["status"]
            })

        return {
            "project": "AquaGrid AI",
            "map_type": map_layout["map_type"],
            "rainfall_mm": rainfall_mm,
            "zones": map_zones
        }

    except (FileNotFoundError, KeyError, ValueError) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

@app.post("/predict-risk")
def predict_risk_api(data: FloodRiskInput):

    try:
        result = predict_flood_risk(
            rainfall_mm_hr=data.rainfall_mm_hr,
            area_m2=data.area_m2,
            runoff_coefficient=data.runoff_coefficient,
            infiltration_mm_hr=data.infiltration_mm_hr,
            slope_percent=data.slope_percent,
            drainage_distance_m=data.drainage_distance_m
        )

        return {
            "project": "AquaGrid AI",
            "prediction": result
        }

    except (ValueError, KeyError) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )