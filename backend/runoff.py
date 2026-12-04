
# ==========================================
# AQUAGRID AI
# Urban Stormwater Runoff Calculation Engine
# ==========================================

def calculate_weighted_coefficient(surfaces):

    """
    Calculate weighted runoff coefficient.

    surfaces = [
        {"name": "Asphalt", "area": 20000, "coefficient": 0.90}
    ]

    Area is in square metres.
    """

    total_area = sum(s["area"] for s in surfaces)

    if total_area <= 0:
        raise ValueError("Total area must be positive")

    weighted_c = sum(
        s["area"] * s["coefficient"]
        for s in surfaces
    ) / total_area

    return weighted_c


def calculate_peak_runoff(area_m2, intensity_mm_hr, coefficient):

    """
    Rational Method:

    Q = C * I * A / 360

    Q = Peak runoff (m3/s)
    C = Runoff coefficient
    I = Rainfall intensity (mm/hr)
    A = Catchment area (hectares)
    """

    if area_m2 <= 0:
        raise ValueError("Area must be positive")

    if intensity_mm_hr < 0:
        raise ValueError("Rainfall intensity cannot be negative")

    if not 0 <= coefficient <= 1:
        raise ValueError("Coefficient must be between 0 and 1")

    area_hectares = area_m2 / 10000

    Q = (
        coefficient
        * intensity_mm_hr
        * area_hectares
        / 360
    )

    return Q


def calculate_runoff_volume(area_m2, rainfall_mm, coefficient):

    """
    Estimate runoff volume.

    V = Area * Rainfall depth * C

    Output = cubic metres.
    """

    if area_m2 <= 0 or rainfall_mm < 0:
        raise ValueError("Invalid area or rainfall")

    if not 0 <= coefficient <= 1:
        raise ValueError("Invalid runoff coefficient")

    volume = (
        area_m2
        * rainfall_mm / 1000
        * coefficient
    )

    return volume
