IEC_CURVES = {
    "IEC Standard Inverse": (0.14, 0.02),
    "IEC Very Inverse": (13.5, 1.0),
    "IEC Extremely Inverse": (80.0, 2.0),
    "IEC Long-Time Inverse": (120.0, 1.0),
}

def iec_curve_time(current_primary_a: float, pickup_primary_a: float,
                   curve_name: str, tms: float):
    """Return theoretical IEC inverse operating time in seconds; None below pickup."""
    if pickup_primary_a <= 0:
        raise ValueError("Pickup current must be greater than zero.")
    if tms <= 0:
        raise ValueError("TMS must be greater than zero.")
    if curve_name not in IEC_CURVES:
        raise ValueError("Unsupported IEC curve.")
    if current_primary_a <= pickup_primary_a:
        return None
    k, alpha = IEC_CURVES[curve_name]
    return tms * k / ((current_primary_a / pickup_primary_a) ** alpha - 1.0)

def ct_secondary_current(primary_current_a: float, ct_primary_a: float,
                         ct_secondary_a: float) -> float:
    if ct_primary_a <= 0 or ct_secondary_a <= 0 or primary_current_a < 0:
        raise ValueError("CT ratings must be positive and current cannot be negative.")
    return primary_current_a * ct_secondary_a / ct_primary_a
