
# ==========================================
# AQUAGRID AI
# Stormwater Capture and Recharge Engine
# ==========================================

def calculate_capture(
    runoff_volume,
    capture_fraction,
    storage_capacity
):
    """
    Estimate stormwater captured by infrastructure.

    runoff_volume: Total runoff (m3)
    capture_fraction: Fraction of runoff directed to infrastructure
    storage_capacity: Available storage (m3)
    """

    if runoff_volume < 0 or storage_capacity < 0:
        raise ValueError("Volume and capacity cannot be negative")

    if not 0 <= capture_fraction <= 1:
        raise ValueError("Capture fraction must be between 0 and 1")

    potential_capture = runoff_volume * capture_fraction

    captured_volume = min(
        potential_capture,
        storage_capacity
    )

    overflow_volume = runoff_volume - captured_volume

    return {
        "captured_volume": captured_volume,
        "overflow_volume": overflow_volume
    }


def calculate_recharge(
    captured_volume,
    recharge_efficiency
):
    """
    Estimate potential groundwater recharge.

    Efficiency represents the assumed fraction of
    captured water that infiltrates into the ground.
    """

    if captured_volume < 0:
        raise ValueError("Captured volume cannot be negative")

    if not 0 <= recharge_efficiency <= 1:
        raise ValueError("Efficiency must be between 0 and 1")

    recharge_volume = (
        captured_volume * recharge_efficiency
    )

    return recharge_volume


def calculate_remaining_storage(
    storage_capacity,
    captured_volume
):
    """Calculate unused storage capacity."""

    if storage_capacity < 0 or captured_volume < 0:
        raise ValueError("Volumes cannot be negative")

    remaining = max(
        0,
        storage_capacity - captured_volume
    )

    return remaining
