"""Text normalisation helpers; preserve a mapping to original offsets in Week 1."""


def normalise_digits(text: str) -> str:
    """Convert Unicode decimal digits to ASCII without changing other characters."""
    output: list[str] = []
    for char in text:
        try:
            output.append(str(__import__("unicodedata").decimal(char)))
        except (TypeError, ValueError):
            output.append(char)
    return "".join(output)
