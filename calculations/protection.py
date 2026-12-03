import math

IEC_CURVES = {
    'IEC Standard Inverse': (0.14, 0.02),
    'IEC Very Inverse': (13.5, 1.0),
    'IEC Extremely Inverse': (80.0, 2.0),
    'IEC Long Time Inverse': (120.0, 1.0),
}

def three_phase_current_kva(kva, kv):
    if kva < 0 or kv <= 0: raise ValueError('kVA must be >= 0 and kV must be > 0')
    return kva/(math.sqrt(3)*kv)

def rated_dc_current(kw, kv):
    if kw < 0 or kv <= 0: raise ValueError('kW must be >= 0 and kV must be > 0')
    return kw/kv

def iec_inverse_time(current, pickup, tms, curve='IEC Standard Inverse'):
    if pickup <= 0 or tms < 0: raise ValueError('Pickup must be > 0 and TMS >= 0')
    if current <= pickup: return None
    if curve not in IEC_CURVES: raise ValueError('Unsupported IEC curve')
    k, alpha = IEC_CURVES[curve]
    return tms*k/((current/pickup)**alpha-1)

def pickup_secondary(primary_pickup, ct_primary, ct_secondary):
    if ct_primary <= 0 or ct_secondary <= 0: raise ValueError('CT ratios must be > 0')
    return primary_pickup*ct_secondary/ct_primary

def dc_voltage_thresholds(nominal_v, uv_percent, ov_v):
    if nominal_v <= 0 or not 0 < uv_percent <= 100 or ov_v < 0: raise ValueError('Invalid DC voltage inputs')
    return nominal_v*uv_percent/100, ov_v

def fault_level_ratio(fault_a, pickup_a):
    if pickup_a <= 0: raise ValueError('Pickup must be > 0')
    return fault_a/pickup_a
