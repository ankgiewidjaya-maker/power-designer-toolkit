import math
import pytest
from calculations.electrical import three_phase_current_from_kva, three_phase_kva_from_current, real_power_kw

def test_three_phase_current():
    assert three_phase_current_from_kva(2000, 20) == pytest.approx(57.735, rel=1e-4)

def test_three_phase_kva_round_trip():
    current = three_phase_current_from_kva(2000, 20)
    assert three_phase_kva_from_current(current, 20) == pytest.approx(2000)

def test_real_power():
    assert real_power_kw(500, 0.9) == pytest.approx(450)

def test_invalid_voltage():
    with pytest.raises(ValueError):
        three_phase_current_from_kva(100, 0)
