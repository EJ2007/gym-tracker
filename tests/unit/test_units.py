# test_unit.py
# Testing unit conversion functions in units.py

import pytest
import units

def test_pounds_to_kg():
    assert units.pounds_to_kg(2.20462) == pytest.approx(1.0, abs=1e-5)


def test_kg_to_pounds():
    assert units.kg_to_pounds(1.0) == pytest.approx(2.20462, abs=1e-5)


def test_zero_kg_to_pounds():
    assert units.kg_to_pounds(0) == pytest.approx(0)



def test_to_kg_converts_pounds():
    assert units.to_kg(2.20462, "lb") == pytest.approx(1.0, abs=1e-5)


def test_to_kg_keeps_kg_unchanged():
    assert units.to_kg(1.0, "kg") == pytest.approx(1.0)


def test_from_kg1():
    assert units.from_kg(1.0, "kg") == pytest.approx(1.0, abs=1e-5)


def test_from_kg2():
    assert units.from_kg(1.0, "lb") == pytest.approx(2.20462, abs=1e-5)


def test_zero_pounds_to_kg():
    assert units.pounds_to_kg(0) == 0


@pytest.mark.parametrize("kg, pounds", [(10, 22.0462), (2.5, 5.51155)])
def test_convert_weights_in_both_directions(kg, pounds):
    assert units.kg_to_pounds(kg) == pytest.approx(pounds)
    assert units.pounds_to_kg(pounds) == pytest.approx(kg)


def test_from_kg_keeps_decimal_kg_unchanged():
    assert units.from_kg(12.75, "kg") == 12.75


def test_pounds_round_trip_through_kg():
    # Rounding to two decimals during storage would lose part of the original weight.
    stored_kg = units.to_kg(132.5, "lb")
    assert units.from_kg(stored_kg, "lb") == pytest.approx(132.5)


@pytest.mark.parametrize("unit, step", [("kg", 1.0), ("lb", 2.5)])
def test_weight_step(unit, step):
    assert units.weight_step(unit) == step


@pytest.mark.parametrize("unit, label", [("kg", "Weight (kg)"), ("lb", "Weight (lb)")])
def test_weight_label(unit, label):
    assert units.weight_label(unit) == label

