from typing import Literal, TypedDict

FindingType = Literal["aadhaar", "pan", "card", "credential"]


class Finding(TypedDict):
    type: FindingType
    start: int
    end: int
    checksum_ok: bool | None
    cue: str | None
    confidence: float
