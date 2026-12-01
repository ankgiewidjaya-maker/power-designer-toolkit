import math

def three_phase_current_from_kva(apparent_power_kva: float, voltage_kv: float) -> float:
    if apparent_power_kva < 0:
        raise ValueError("Apparent power must be zero or greater.")
    if voltage_kv <= 0:
        raise ValueError("Voltage must be greater than zero.")
    return apparent_power_kva / (math.sqrt(3) * voltage_kv)

def three_phase_kva_from_current(current_a: float, voltage_kv: float) -> float:
    if current_a < 0:
        raise ValueError("Current must be zero or greater.")
    if voltage_kv <= 0:
        raise ValueError("Voltage must be greater than zero.")
    return math.sqrt(3) * voltage_kv * current_a

def real_power_kw(apparent_power_kva: float, power_factor: float) -> float:
    if apparent_power_kva < 0:
        raise ValueError("Apparent power must be zero or greater.")
    if not 0 <= power_factor <= 1:
        raise ValueError("Power factor must be between 0 and 1.")
    return apparent_power_kva * power_factor
