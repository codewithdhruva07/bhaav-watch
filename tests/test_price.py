
from backend.price_engine import (
    calculate_unit_price,
    calculate_price_difference,
    calculate_percentage_difference,
    classify_price,
)


def test_unit_price():
    assert calculate_unit_price(2, 100) == 50


def test_price_difference():
    assert calculate_price_difference(40, 30) == 10


def test_percentage_difference():
    assert calculate_percentage_difference(40, 30) == 33.33


def test_price_verdict():
    assert classify_price(40, 30) == "Above reference price"
