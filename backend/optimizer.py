
# ==================================================
# AQUAGRID AI
# Stormwater Infrastructure Optimization Engine
# ==================================================

from scipy.optimize import linprog


def optimize_infrastructure(
    runoff_volume,
    rainfall_mm,
    available_land_m2,
    budget,
    existing_coefficient=0.90,
    permeable_coefficient=0.30,
    pavement_cost=1200,
    bioswale_cost=2000,
    recharge_pit_cost=35000,
    recharge_pit_capacity=20,
    bioswale_capture_m3_per_m2=0.10,
    max_pits=20
):
    """
    Select an infrastructure combination that maximizes
    estimated stormwater managed within budget and land limits.

    Areas: m2
    Costs: INR
    Volumes: m3

    The model is conceptual and uses user-supplied
    intervention performance assumptions.
    """

    # -------------------------------
    # 1. Validate inputs
    # -------------------------------

    if runoff_volume < 0 or rainfall_mm < 0:
        raise ValueError("Runoff and rainfall cannot be negative")

    if available_land_m2 < 0 or budget < 0:
        raise ValueError("Land and budget cannot be negative")

    if not 0 <= permeable_coefficient <= 1:
        raise ValueError("Invalid permeable pavement coefficient")

    if not 0 <= existing_coefficient <= 1:
        raise ValueError("Invalid existing coefficient")

    if existing_coefficient < permeable_coefficient:
        raise ValueError(
            "Permeable pavement coefficient must not exceed "
            "the existing surface coefficient"
        )

    if recharge_pit_capacity < 0 or max_pits < 0:
        raise ValueError("Invalid recharge pit parameters")

    if bioswale_capture_m3_per_m2 < 0:
        raise ValueError("Invalid bioswale capture assumption")

    # -------------------------------
    # 2. Calculate intervention benefits
    # -------------------------------

    rainfall_m = rainfall_mm / 1000

    pavement_benefit = (
        rainfall_m
        * (existing_coefficient - permeable_coefficient)
    )

    bioswale_benefit = bioswale_capture_m3_per_m2

    # -------------------------------
    # 3. Search integer recharge pit counts
    # -------------------------------

    best_solution = None
    best_managed_volume = -1

    for pit_count in range(max_pits + 1):

        pit_cost = pit_count * recharge_pit_cost

        remaining_budget = budget - pit_cost

        if remaining_budget < 0:
            continue

        pit_storage = min(
            pit_count * recharge_pit_capacity,
            runoff_volume
        )

        remaining_runoff = max(
            0,
            runoff_volume - pit_storage
        )

        # -------------------------------
        # 4. Optimize pavement and bioswale areas
        # -------------------------------

        # Maximize:
        # pavement_benefit * pavement_area
        # + bioswale_benefit * bioswale_area
        #
        # scipy.linprog minimizes, so coefficients are negative.

        objective = [
            -pavement_benefit,
            -bioswale_benefit
        ]

        constraints = [
            [1, 1],  # Available land
            [pavement_cost, bioswale_cost],  # Budget
            [pavement_benefit, bioswale_benefit]  # Runoff limit
        ]

        limits = [
            available_land_m2,
            remaining_budget,
            remaining_runoff
        ]

        result = linprog(
            c=objective,
            A_ub=constraints,
            b_ub=limits,
            bounds=[
                (0, None),
                (0, None)
            ],
            method="highs"
        )

        if not result.success:
            continue

        pavement_area = result.x[0]
        bioswale_area = result.x[1]

        managed_by_pavement = (
            pavement_area * pavement_benefit
        )

        managed_by_bioswale = (
            bioswale_area * bioswale_benefit
        )

        total_managed = min(
            runoff_volume,
            pit_storage
            + managed_by_pavement
            + managed_by_bioswale
        )

        total_cost = (
            pavement_area * pavement_cost
            + bioswale_area * bioswale_cost
            + pit_cost
        )

        if total_managed > best_managed_volume:

            best_managed_volume = total_managed

            best_solution = {
                "permeable_pavement_area_m2":
                    round(pavement_area, 2),

                "bioswale_area_m2":
                    round(bioswale_area, 2),

                "recharge_pits":
                    pit_count,

                "pit_storage_m3":
                    round(pit_storage, 2),

                "managed_by_pavement_m3":
                    round(managed_by_pavement, 2),

                "managed_by_bioswale_m3":
                    round(managed_by_bioswale, 2),

                "total_managed_m3":
                    round(total_managed, 2),

                "remaining_runoff_m3":
                    round(max(0, runoff_volume - total_managed), 2),

                "total_cost_inr":
                    round(total_cost, 2),

                "remaining_budget_inr":
                    round(budget - total_cost, 2)
            }

    if best_solution is None:
        raise ValueError("No feasible optimization solution found")

    return best_solution
