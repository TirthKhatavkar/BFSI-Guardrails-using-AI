import re

PAN_PATTERN = re.compile(r"[A-Z]{5}[0-9]{4}[A-Z]")


def validate_pan_structure(value: str) -> bool:
    """Validate PAN's 10-character structural format, not real-world ownership."""
    return bool(PAN_PATTERN.fullmatch(value))
