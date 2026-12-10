"""Simple tests. Run with:  pytest test_waste_management.py -v"""

from waste_management import check_row, classify_waste, fill_percent


def test_metal():
    assert classify_waste(1, 10, "metal") == "METAL"


def test_wet_can_is_still_metal():
    # a drink can with liquid on it must not go to organic
    assert classify_waste(1, 80, "metal") == "METAL"


def test_organic():
    assert classify_waste(0, 75, "organic") == "ORGANIC"


def test_plastic():
    assert classify_waste(0, 10, "plastic") == "PLASTIC"


def test_paper():
    assert classify_waste(0, 10, "paper") == "PAPER"


def test_fill_percent():
    assert fill_percent(12, 100) == 88


def test_good_row():
    row = {"bin_id": "BIN-01", "is_metal": "0", "moisture": "80", "material": "organic", "distance_cm": "10"}
    reading, error = check_row(row)
    assert error is None
    assert reading["bin_id"] == "BIN-01"


def test_bad_rows_are_rejected():
    assert check_row({"bin_id": "", "is_metal": "0", "moisture": "1", "distance_cm": "1"})[1] == "Missing bin_id"
    assert check_row({"bin_id": "B", "is_metal": "0", "moisture": "abc", "distance_cm": "1"})[1] == "Sensor value is not a number"
    assert check_row({"bin_id": "B", "is_metal": "0", "moisture": "1", "distance_cm": "-5"})[1] == "Distance out of range"
