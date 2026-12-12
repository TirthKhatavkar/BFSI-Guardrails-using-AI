"""Deterministic checksum primitives used by the detector."""


def luhn(value: str) -> bool:
    """Return whether a digit-only candidate passes the Luhn checksum."""
    if not value or not value.isascii() or not value.isdigit():
        return False
    total = 0
    for index, char in enumerate(reversed(value)):
        digit = int(char)
        if index % 2 == 1:
            digit *= 2
            if digit > 9:
                digit -= 9
        total += digit
    return total % 10 == 0


_D = (
    (0, 1, 2, 3, 4, 5, 6, 7, 8, 9),
    (1, 2, 3, 4, 0, 6, 7, 8, 9, 5),
    (2, 3, 4, 0, 1, 7, 8, 9, 5, 6),
    (3, 4, 0, 1, 2, 8, 9, 5, 6, 7),
    (4, 0, 1, 2, 3, 9, 5, 6, 7, 8),
    (5, 9, 8, 7, 6, 0, 4, 3, 2, 1),
    (6, 5, 9, 8, 7, 1, 0, 4, 3, 2),
    (7, 6, 5, 9, 8, 2, 1, 0, 4, 3),
    (8, 7, 6, 5, 9, 3, 2, 1, 0, 4),
    (9, 8, 7, 6, 5, 4, 3, 2, 1, 0),
)
_P = (
    (0, 1, 2, 3, 4, 5, 6, 7, 8, 9),
    (1, 5, 7, 6, 2, 8, 3, 0, 9, 4),
    (5, 8, 0, 3, 7, 9, 6, 1, 4, 2),
    (8, 9, 1, 6, 0, 4, 3, 5, 2, 7),
    (9, 4, 5, 3, 1, 2, 6, 8, 7, 0),
    (4, 2, 8, 6, 5, 7, 3, 9, 0, 1),
    (2, 7, 9, 3, 8, 0, 6, 4, 1, 5),
    (7, 0, 4, 6, 9, 1, 3, 2, 5, 8),
)
_INV = (0, 4, 3, 2, 1, 5, 6, 7, 8, 9)


def verhoeff(value: str) -> bool:
    """Return whether a digit-only candidate passes the Verhoeff checksum."""
    if not value or not value.isascii() or not value.isdigit():
        return False
    checksum = 0
    for index, char in enumerate(reversed(value)):
        checksum = _D[checksum][_P[index % 8][int(char)]]
    return checksum == 0


def verhoeff_check_digit(payload: str) -> str:
    """Append the Verhoeff check digit to a non-empty digit string."""
    if not payload or not payload.isascii() or not payload.isdigit():
        raise ValueError("payload must contain ASCII digits")
    checksum = 0
    for index, char in enumerate(reversed(payload)):
        checksum = _D[checksum][_P[(index + 1) % 8][int(char)]]
    return str(_INV[checksum])
