import pytest
from calculations.voltage_drop import calculate_voltage_drop, conductor_resistance

def test_dc_two_wire_drop():
    result = calculate_voltage_drop("DC", 24, 10, 100, 1.0)
    assert result["voltage_drop_v"] == pytest.approx(2.0)
    assert result["cable_loss_w"] == pytest.approx(20.0)

def test_three_phase_voltage_drop_positive():
    result = calculate_voltage_drop("3-phase AC", 400, 40, 100, 0.5, 0.08, 0.9)
    assert result["voltage_drop_v"] > 0
    assert result["load_voltage_v"] < 400

def test_copper_resistance_increases_with_temperature():
    r20, r70 = conductor_resistance("Copper", 6, 70)
    assert r70 > r20

def test_invalid_area():
    with pytest.raises(ValueError):
        conductor_resistance("Copper", 0, 70)
