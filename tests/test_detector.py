from guard.detectors import detect
from guard.detectors.pan import validate_pan_structure


def test_detector_day1_stub_returns_empty_list():
    assert detect("I want to check my PAN details") == []


def test_pan_structure_valid():
    assert validate_pan_structure("ABCDE1234F")


def test_pan_structure_invalid():
    assert not validate_pan_structure("ABC123")
