import math

def calculate_voltage_drop(system: str, voltage_v: float, current_a: float,
                           length_m: float, resistance_ohm_km: float,
                           reactance_ohm_km: float = 0.0, power_factor: float = 1.0):
    """Preliminary voltage-drop estimate. Length is one-way; R/X are ohm/km."""
    if system not in {"3-phase AC", "1-phase AC", "DC"}:
        raise ValueError("Unsupported system type.")
    if voltage_v <= 0 or length_m < 0 or current_a < 0:
        raise ValueError("Voltage must be positive; length and current cannot be negative.")
    if resistance_ohm_km < 0 or reactance_ohm_km < 0:
        raise ValueError("Cable resistance and reactance cannot be negative.")
    if not 0 <= power_factor <= 1:
        raise ValueError("Power factor must be between 0 and 1.")
    if system != "DC" and power_factor <= 0:
        raise ValueError("AC power factor must be greater than zero.")

    length_km = length_m / 1000.0
    r_one_way = resistance_ohm_km * length_km
    loop_resistance = 2.0 * r_one_way
    sin_phi = math.sqrt(max(0.0, 1.0 - power_factor**2))

    if system == "3-phase AC":
        drop_v = math.sqrt(3.0) * current_a * length_km * (
            resistance_ohm_km * power_factor + reactance_ohm_km * sin_phi
        )
        cable_loss_w = 3.0 * current_a**2 * r_one_way
    elif system == "1-phase AC":
        drop_v = 2.0 * current_a * length_km * (
            resistance_ohm_km * power_factor + reactance_ohm_km * sin_phi
        )
        cable_loss_w = 2.0 * current_a**2 * r_one_way
    else:
        drop_v = current_a * loop_resistance
        cable_loss_w = current_a**2 * loop_resistance

    drop_percent = drop_v / voltage_v * 100.0
    load_voltage_v = voltage_v - drop_v
    return {
        "voltage_drop_v": drop_v,
        "voltage_drop_percent": drop_percent,
        "load_voltage_v": load_voltage_v,
        "loop_resistance_ohm": loop_resistance,
        "cable_loss_w": cable_loss_w,
    }

def conductor_resistance(material: str, area_mm2: float, temperature_c: float):
    """Approximate bulk conductor resistance using resistivity at 20°C."""
    if area_mm2 <= 0:
        raise ValueError("Conductor area must be greater than zero.")
    if temperature_c < 0 or temperature_c > 200:
        raise ValueError("Temperature must be between 0°C and 200°C.")
    constants = {
        "Copper": (0.017241, 0.00393),
        "Aluminium": (0.028264, 0.00403),
    }
    if material not in constants:
        raise ValueError("Unsupported conductor material.")
    rho20, alpha = constants[material]
    r20 = rho20 * 1000.0 / area_mm2
    return r20, r20 * (1.0 + alpha * (temperature_c - 20.0))
