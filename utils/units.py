def kw_to_kva(real_power_kw: float, power_factor: float) -> float:
    if not 0 < power_factor <= 1:
        raise ValueError("Power factor must be greater than zero and no more than one.")
    if real_power_kw < 0:
        raise ValueError("Power must be zero or greater.")
    return real_power_kw / power_factor

def kva_to_mva(apparent_power_kva: float) -> float:
    if apparent_power_kva < 0:
        raise ValueError("Apparent power must be zero or greater.")
    return apparent_power_kva / 1000.0
