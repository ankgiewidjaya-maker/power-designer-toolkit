import pytest
from calculations.protection import three_phase_current_kva, iec_inverse_time, pickup_secondary, dc_voltage_thresholds

def test_transformer_rated_current():
    assert three_phase_current_kva(630,20)==pytest.approx(18.1865,rel=1e-4)

def test_ct_conversion():
    assert pickup_secondary(20,50,5)==pytest.approx(2)

def test_iec_si_time():
    assert iec_inverse_time(200,100,.1,'IEC Standard Inverse')==pytest.approx(1.0029,rel=1e-3)

def test_below_pickup():
    assert iec_inverse_time(90,100,.1) is None

def test_dc_uv_threshold():
    assert dc_voltage_thresholds(750,85,900)==(637.5,900)

def test_invalid_ct():
    with pytest.raises(ValueError): pickup_secondary(20,0,5)
