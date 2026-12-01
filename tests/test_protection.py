import pytest
from calculations.protection import iec_curve_time, ct_secondary_current

def test_iec_standard_inverse_time():
    # M = 10; t = TMS * 0.14 / (10^0.02 - 1)
    assert iec_curve_time(1000, 100, "IEC Standard Inverse", 0.1) == pytest.approx(0.297, rel=0.01)

def test_below_pickup_returns_none():
    assert iec_curve_time(90, 100, "IEC Standard Inverse", 0.1) is None

def test_ct_conversion():
    assert ct_secondary_current(200, 400, 5) == pytest.approx(2.5)
