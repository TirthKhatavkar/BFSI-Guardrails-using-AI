from guard.detectors.checksums import luhn, verhoeff, verhoeff_check_digit


def test_luhn_known_valid():
    assert luhn("79927398713")


def test_luhn_known_invalid():
    assert not luhn("79927398714")


def test_luhn_rejects_non_digits():
    assert not luhn("7992739871x")


def test_verhoeff_known_valid():
    assert verhoeff("236")


def test_verhoeff_known_invalid():
    assert not verhoeff("237")


def test_verhoeff_check_digit_round_trip():
    payload = "12345678901"
    assert verhoeff(payload + verhoeff_check_digit(payload))
